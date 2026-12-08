/** Lifecycle, prompt/tool/skill decoration, message delivery, and budget retry tracking for orchestrator and worker DSH sessions. */
import type { Context } from '@deepseek-ai/cordis'
import type { Agent } from '@deepseek-ai/dsh-agent'
import type { MessageId } from '@deepseek-ai/dsh-llm'
import { scopeParentOf } from '@deepseek-ai/dsh-scope'
import type { Session, SessionId } from '@deepseek-ai/dsh-session'
import { dirname } from 'node:path'
import { key, liveTicket, type Ticket } from '../core/index.ts'
import { mandateInstructions, ticketOfSession, workerSessionId } from '../executor/dsh.ts'
import type { HealthEntry } from '../infra/health.ts'
import { AgentDelivery, messageId } from './delivery.ts'
import { readDsBotBotPermission } from './master-id.ts'
import type { Effects } from './effects.ts'
import { jsonSchemaParameters } from './json-schema.ts'
import type { Variable } from './execution-environment.ts'
import { RetryHealth } from './retry-health.ts'
import { initializeRoleModel } from './role-models.ts'
import { bundledSkills } from './skill-files.ts'
import { SKILL_PREFIX, type PromptVersion, type Prompts } from './prompts.ts'
import type { Store } from './store.ts'
import { KV } from '../kv.ts'
import type { RegisterTool, Tool } from './tools/tool.ts'

/** Host dependencies used by `Sessions`. */
export interface SessionsHost {
  /** DSH Cordis context: sessions, agents, persistence, and their events. */
  readonly context: Context
  readonly store: Pick<Store, 'tickets' | 'settings' | 'get' | 'set' | 'keys'>
  readonly prompts: Pick<Prompts, 'current' | 'version' | 'compose' | 'skills'>
  readonly effects: Pick<Effects, 'enqueue' | 'handle' | 'idle' | 'pending'>
  /** The `models` health entry, which reports managed sessions waiting on a model-budget retry. */
  readonly health: HealthEntry
  /** The `tools` health entry: worker sessions missing required work tools (复测 #2 fail-closed 缺口). */
  readonly toolHealth: HealthEntry
  /** 纠错轮四：活读——rebind 后 relay/preset/resolveAgent/decorate 跟随新段（构造时快照会留永久半切换）。 */
  masterId(): string
  readonly lifetime: AbortSignal
  closing(): boolean
  /** Execution environment variables for `ticket`, rendered into its worker's system prompt. */
  environment(ticket: Ticket): Variable[]
  /** Tools to register on the main Session (`ticket === undefined`) or on `ticket`'s worker Session. */
  tools(agent: Agent, ticket?: Ticket): Tool[]
  /** DS-Bot 的数据目录（<home>/.ds-bot）：收回旧版本留在主会话上的全权之前，要先看用户在 DS-Bot 里给没给这个 Bot 设过权限。 */
  readonly dataDir?: string | undefined
  /** p10（2026-12-08）：主会话归不归本插件管。独立部署（钉了 masterSessionId，或就是插件自己建的兜底会话）归：挂本插件的提示词和工具；
   * DS-Bot 的 Chief 不归：只被监听，不装饰、不种模型、不改预设。 */
  decorateMaster(id: string): boolean
}

/** p10（2026-12-08，0.3.8 走查 F04）：本插件的旧版本把每个它装饰的会话都设成这个预设；现在是唯一需要收回的值。 */
export const FULL_ACCESS = 'danger-full-access'
/** 一个被本插件装饰过的会话是否还挂着旧版本留下的全权、该不该收回：当前是全权，且用户没有在 DS-Bot 里给这个 Bot 另设过权限。 */
export function legacyFullAccessToRelease(current: string | undefined, userChose: string | undefined): boolean {
  return current === FULL_ACCESS && userChose === undefined
}
/** One main or worker Session's permissions as they run right now; `decorated` tells whether this plugin has put its prompt and tools on it.
 * A watched main Session (DS-Bot's Chief) is never decorated, so `false` there is the intended state. */
export interface SessionPermissions { sessionId: string; role: 'master' | 'worker'; decorated: boolean; preset: string; sandbox: string | null; approval: string | null }
/** Every decorated Session's live permissions, with the profile's default pair to compare them against. */
export interface PermissionsView { default: { preset: string; sandbox: string; approval: string }; sessions: SessionPermissions[] }

/**
 * What Sessions registered for an agent it decorated: the releases of its prompt section, tools and skill scope, the scope
 * its skills are registered in, and the skills of one prompt revision; for a worker's subagent, only its tool limits.
 */
interface SessionBinding { disposers: (() => void)[]; scope?: Context; skills?: { revision: number; dispose: () => void }; subagent?: true }

/** The agent presets Executor Sessions and the main Session are created with, which the bundle's patch defines. */
export const WORKER_PRESET = 'dsh-superagent-worker', ROUTER_PRESET = 'dsh-superagent-router'
declare module '@deepseek-ai/cordis' {
  interface Events {
    /** DSH's agent preset registry selected `agentPreset` for a Session. */
    'agent-preset/selected'(sessionId: string, agentPreset: string): void
  }
}
/**
 * The DSH tools an Executor Session works with: files, search, the shell and its jobs, the web, skills, its todo list and
 * subagents. It gets no other tool the profile has, whenever it was registered: none that asks or shows a person something,
 * changes the profile, schedules work or starts goals outside the worker slots, the pause and a person's hold, starts or
 * messages other Sessions, or edits documents.
 */
const WORK_TOOLS = ['read', 'write', 'edit', 'read_image', 'glob', 'grep', 'bash', 'pwsh', 'job_output', 'job_list', 'job_kill', 'web_search',
  'web_fetch', 'skill', 'todo_write', 'subagent', 'list_subagent_models', 'send_message', 'list_agents', 'interrupt_agent']
/**
 * 复测 #2（4b922fde）工具契约：worker 开工的最小必需集——文件四件套、shell、后台任务管理、待办。
 * 旧的 workOnly 把缺的工具静默 filter 掉：worker「看起来在跑」但写不了盘/交不了回执，失败无声。
 * 现在 fail-closed：必需工具缺位 = 配置错误，拒绝执行并把缺口挂上 health（tools 条目）。
 * pwsh（Windows 侧 shell）、web_*、subagent 一族按宿主可选，不列入必需。
 */
export const REQUIRED_WORK_TOOLS = ['read', 'write', 'edit', 'glob', 'grep', 'bash', 'job_output', 'job_list', 'job_kill', 'todo_write']
/** 必需工具缺口（has 探测某个工具名是否可用）；全可用返回空数组。 */
export function missingWorkTools(has: (name: string) => boolean): string[] {
  return REQUIRED_WORK_TOOLS.filter(name => !has(name))
}
/** What the main Session is told when it would wait: what it waits for comes to it, and a waiting step holds back the next. */
const NO_WAIT = 'Reports, follow_up notices, new candidates and a background job\'s end with its output arrive by themselves as messages; '
  + 'end the turn instead of waiting for them.'
/** What a main Session under `standard` is told when its command would wait the shell's default. */
const DEFAULT_WAIT = 'This shell waits up to 60 seconds by default: pass timeoutMs of at most 30000, or run_in_background, '
  + 'as a waiting step holds back new candidates.'
/** `sleep` at a command position: the start, after ; & | ( { ! ` or a newline, or after a keyword or a command that runs it. */
const SLEEP = /(?:^|[;&|({!`\n]|\b(?:do|then|else|elif|if|while|until|time|exec|nohup|command|env)\s)\s*(?:\S*\/)?sleep\b/
/**
 * The main Session's guard: it refuses a bash command that runs sleep or asks to hold the step longer than 30 seconds, and a
 * job wait longer than 5 seconds. Under `standard`, as a main Session created before the router preset runs, the shell holds
 * a command 60 seconds and a job wait lasts 30 seconds by default, so a command needs a timeout or the background, and a
 * job wait its timeout; the router preset ends both after 5 seconds.
 */
function noWait({ name, arguments: input }: { name: string; arguments: unknown }, routed: () => boolean): string | undefined {
  const args = (input ?? {}) as { command?: unknown; timeoutMs?: unknown; run_in_background?: unknown; wait?: unknown; timeout_ms?: unknown }
  if (name === 'bash') {
    const sleeps = typeof args.command === 'string' && SLEEP.test(args.command)
    if (sleeps || typeof args.timeoutMs === 'number' && args.timeoutMs > 30_000) return NO_WAIT
    if (args.timeoutMs === undefined && args.run_in_background !== true && !routed()) return DEFAULT_WAIT
  }
  if (name === 'job_output' && args.wait === true && (typeof args.timeout_ms === 'number' ? args.timeout_ms > 5_000 : !routed())) return NO_WAIT
  return undefined
}

/**
 * Creates and decorates orchestrator and worker DSH `Agent` sessions with role models, system prompt sections from `Prompts`, runtime skills, and restricted tool sets.
 * `Runtime`, `DshExecutor`, `MasterAssessor`, `Settings`, and management routes/tools use it to ensure sessions, deliver deduplicated messages via `AgentDelivery`, and process ordered `relay` and `notice` effects.
 * Feeds session events into `RetryHealth` to report model budget waits on the `models` `HealthEntry`, and durably records which prompt revisions each session has worked under in `Store` (`KV.sessions.prompts`) to authorize prompt version reads.
 */
export class Sessions {
  private readonly agentDelivery: AgentDelivery
  /** Decorated agents mapped to their registered disposers and skill scope until the agent is disposed or `Sessions.dispose()` runs. */
  private readonly bindings = new Map<Agent, SessionBinding>()
  private readonly retryHealth = new RetryHealth()
  /** Worker sessions mapped to their missing required tools; aggregated onto the 'tools' health entry. */
  private readonly toolGaps = new Map<string, string[]>()
  private readonly ctx: Context
  /** Registers ordered `relay` and `notice` effect handlers that deliver to the main Session. */
  constructor(private readonly host: SessionsHost) {
    this.ctx = host.context
    this.agentDelivery = new AgentDelivery(host.context)
    // Deliver relays and notices to the main Session in the order they were queued.
    host.effects.handle('relay', ({ text }, requestId) => this.prompt(host.masterId(), requestId, text, 'steer'), { ordered: true })
    host.effects.handle('notice', ({ value, summary }, name) => this.inject(name, value, summary), { ordered: true })
  }
  /** Subscribes to host agent and session events so newly created sessions are decorated and model-budget retries are reflected in health. Call once at startup. */
  install(): void {
    const ctx = this.ctx
    ctx.on('agent/disposed', ({ agent }) => {
      this.release(agent)
      this.retryHealth.clear(agent.id); this.updateModelHealth()
    })
    ctx.on('session/event', (session, event) => {
      const agent = ctx.agents.get(session.id)
      const binding = agent && agent.session === session ? this.bindings.get(agent) : undefined
      if (!agent || !binding || binding.subagent) return
      this.retryHealth.observe(agent.id, event)
      this.updateModelHealth()
    })
    ctx.on('agent/created', async ({ agent }) => { await this.decorate(agent); return undefined })
    // Opening a Session in DSH's Web UI before its first turn may select the default preset for it: select ours again. After
    // its first turn DSH refuses any selection, which leaves it as it is.
    ctx.inject(['agentPresets'], child => {
      child.on('agent-preset/selected', (sessionId, preset) => {
        const ticketId = ticketOfSession(sessionId), agent = ctx.agents.get(sessionId as SessionId)
        // p10：只给插件自己的主会话选预设；被监听的 Chief 会话归 DS-Bot 和用户选。
        const ours = sessionId === this.host.masterId() && this.host.decorateMaster(sessionId) ? ROUTER_PRESET : ticketId && this.host.store.tickets.get(ticketId) ? WORKER_PRESET : undefined
        if (!ours || preset === ours || !agent) return
        const presets = child.get('agentPresets') as { select(agent: Agent, preset: string): Promise<string> }
        presets.select(agent, ours).catch(() => {})
      })
    })
    ctx.on('agent/status', ({ agent, status }) => {
      if (status === 'idle' && !this.host.closing()) { this.retryHealth.clear(agent.id); this.updateModelHealth() }
    })
  }
  /** Resolves or creates session `id` in workspace `cwd`, initializes its role model, decorates it with prompts/skills/tools, and renames it to `title`. */
  async ensure(id: string, cwd: string, title: string, role: 'orchestrator' | 'worker', options?: { keepTitle?: boolean }): Promise<Agent> {
    const ctx = this.ctx
    // p10（2026-12-08）：DS-Bot 的主会话（Chief）只被监听，不走下面的「建会话、种模型、装饰」。
    if (role === 'orchestrator' && !this.host.decorateMaster(id)) return this.attachWatched(id)
    let result = await ctx.sessionController.resolveAgent(id as SessionId)
    if ('error' in result && result.error.code === 'session/not-found') {
      const workspace = await ctx.workspaceRegistry.create(cwd)
      // A Session keeps the preset it was created with, one of the bundle's own (cordis.patch.yml).
      await ctx.sessionController.create({ sessionId: id as SessionId, workspaceId: workspace.id,
        agentPreset: role === 'worker' ? WORKER_PRESET : ROUTER_PRESET })
      result = await ctx.sessionController.resolveAgent(id as SessionId)
    }
    if ('error' in result) throw result.error
    const settings = this.host.store.settings()
    await initializeRoleModel(ctx, result.agent, role === 'orchestrator' ? settings.eval.model : settings.executor.model)
    await this.decorate(result.agent, role === 'orchestrator' ? 'master' : undefined)
    this.settlePermissions(result.agent, role)
    // goal-0acebfbf R7：ds-bot 基底下 master 会话是用户创建的 bot（Chief），改名会覆盖产品身份——keepTitle 跳过。
    if (!options?.keepTitle) await ctx.sessionController.rename({ sessionId: id as SessionId, title })
    return result.agent
  }
  /**
   * p10（2026-12-08）：被监听的主会话（DS-Bot 的 Chief）。不建会话、不种模型、不挂提示词和工具、不改名——它归 DS-Bot 和用户管；
   * 这里只收回旧版本留在它上面的全权（settlePermissions）。会话不存在就报错，不替它造一个。
   */
  private async attachWatched(id: string): Promise<Agent> {
    const result = await this.ctx.sessionController.resolveAgent(id as SessionId)
    if ('error' in result) throw result.error
    this.settlePermissions(result.agent, 'orchestrator')
    return result.agent
  }
  /**
   * p10（2026-12-08，0.3.8 走查 F04）：本插件不再给会话设权限。它曾把自己装饰的每个会话都设成 danger-full-access——DS-Bot 的
   * Permissions 界面显示 Workspace，会话实际全权、审批 never，Chief 派出的 worker 往工作区外写文件没有任何提示。现在主会话归
   * DS-Bot 和用户管，worker 跟 profile 的默认（DS-Bot 里是 workspace-write + ask）。会话的选择跨重启保留，所以旧版本留下的全权
   * 要在每次 ensure 时收回一次：worker 一律收回；主会话只在 DS-Bot 没给这个 Bot 设过权限时收回（设过就归 DS-Bot 管）。
   */
  private settlePermissions(agent: Agent, role: 'orchestrator' | 'worker'): void {
    const presets = this.ctx.permissionPresets
    const chosen = role === 'orchestrator' ? readDsBotBotPermission(this.host.dataDir, agent.session.id) : undefined
    if (!legacyFullAccessToRelease(presets.current(agent.session), chosen)) return
    presets.set(agent.session, presets.defaultPreset)
    this.ctx.logger.warn('dsh-superagent: the %s session %s still ran with %s left by an old version of this plugin; back to %s',
      role, agent.session.id, FULL_ACCESS, presets.defaultPreset)
  }
  /**
   * What every decorated main and worker Session runs under right now, each read as a pair: the live sandbox mode and approval
   * policy decide what a write outside the workspace does; the preset name alone does not (DS-Bot turns full access without
   * approval `never` back into workspace-write). Read by `/orchestrator/api/state` for the permission assertion in fresh-boot.
   */
  permissions(): PermissionsView {
    const presets = this.ctx.permissionPresets
    const profile = presets.resolve(presets.defaultPreset)
    // dsh-sandbox-policy and dsh-user-approval are not this bundle's peers; DS-Bot's own permissions.js reads them the same way.
    const services = this.ctx as unknown as { get(name: string): unknown }
    const policy = services.get('sandboxPolicy') as { resolve(request: { session: Session }): { mode: string } } | undefined
    const approval = services.get('approval') as { effectivePolicy(session: Session): string } | undefined
    const describe = (id: string, role: 'master' | 'worker'): SessionPermissions | null => {
      const agent = this.ctx.agents.get(id as SessionId)
      if (agent === undefined) return null
      return { sessionId: id, role, decorated: this.bindings.has(agent), preset: presets.current(agent.session),
        sandbox: policy?.resolve({ session: agent.session }).mode ?? null, approval: approval?.effectivePolicy(agent.session) ?? null }
    }
    // The main Session the plugin is bound to comes first, then every ticket's worker Session that is live right now.
    const sessions: SessionPermissions[] = []
    const master = describe(this.host.masterId(), 'master')
    if (master) sessions.push(master)
    for (const ticket of this.host.store.tickets.list()) {
      const worker = describe(workerSessionId(ticket.id), 'worker')
      if (worker) sessions.push(worker)
    }
    return { default: { preset: presets.defaultPreset, sandbox: profile.sandbox, approval: profile.approval }, sessions }
  }
  /** Returns whether `sessionId` already holds the message delivered under `requestId`, or `false` if the session does not exist. */
  async holds(sessionId: string, requestId: string): Promise<boolean> {
    const result = await this.ctx.sessionController.resolveAgent(sessionId as SessionId)
    return !('error' in result) && await this.agentDelivery.holds(result.agent, key(requestId))
  }
  /** Deliver a message once per request id: to the next turn, the current one, or `inject`ed with its label without waking the agent. */
  async prompt(sessionId: string, requestId: string, text: string, mode: 'queue' | 'steer' | 'wake' | { inject: string }, authorize?: () => void,
    accepted?: () => void): Promise<void> {
    const result = await this.ctx.sessionController.resolveAgent(sessionId as SessionId)
    if ('error' in result) throw result.error
    // goal-0acebfbf R6：idle 会话的 steer 只入 inbox 不起 turn（eval timeout 根因）——'wake' 自适应：
    // 有 turn 在跑用 steer 转向，idle 用 queue(followup) 启动 turn。
    const resolved = mode === 'wake' ? (result.agent.status === 'idle' ? 'queue' : 'steer') : mode
    await this.agentDelivery.send(result.agent, key(requestId), text, resolved, this.host.lifetime, authorize, accepted)
  }
  /** The id of the message `prompt` delivers under `requestId`, which DSH's inbox events name it by. */
  promptedId(requestId: string): MessageId { return messageId(key(requestId)) }
  /** Enqueues a steering relay to the main Session; relays are durable and retried by `Effects` until delivered, at most once per `requestId`. */
  relay(requestId: string, text: string): void { this.host.effects.enqueue('relay', requestId, { text }) }
  /** Enqueues a durable background notice for injection into the main Session; a new notice with the same `name` replaces a still-waiting notice of that `name`. */
  notify(name: string, value: Record<string, unknown>, summary: string): void { this.host.effects.enqueue('notice', name, { value, summary }) }
  /** Waits for currently runnable `notice` effects to settle and returns `'injected'` if notice `name` has reached the main Session or `'pending'` if it is still queued. */
  async delivery(name: string): Promise<'injected' | 'pending'> {
    await this.host.effects.idle('notice')
    return this.host.effects.pending('notice', name) ? 'pending' : 'injected'
  }
  /** Injects a notice into the main Session without waking it; no-op if the main Session does not exist yet. */
  private async inject(name: string, value: Record<string, unknown>, summary: string): Promise<void> {
    const resolved = await this.ctx.sessionController.resolveAgent(this.host.masterId() as SessionId)
    if ('error' in resolved) return
    // Deduplicate by notice name and payload hash so retries are idempotent while updated payloads still deliver.
    const text = JSON.stringify(value)
    await this.agentDelivery.send(resolved.agent, `notice:${name}:${key(text)}`, text, { inject: summary }, this.host.lifetime)
  }
  /** Returns the current prompt revision, the active prompt revision of each loaded Session, and whether the main Session still has a pending `'prompts'` notice. */
  status() {
    const { store, prompts, effects } = this.host
    const sessions = store.keys(KV.sessions.prompts).flatMap(name => {
      const sessionId = name.slice(KV.sessions.prompts.prefix.length), revision = store.get(name)?.at(-1)
      return this.ctx.agents.get(sessionId as SessionId) && revision !== undefined ? [{ sessionId, revision }] : []
    })
    return { revision: prompts.current().revision, sessions, notificationPending: effects.pending('notice', 'prompts') }
  }
  /** Returns the prompt version a Session runs under (the one bound on its latest model request, or the current version). */
  promptVersion(sessionId: string): PromptVersion {
    const revision = this.host.store.get(KV.sessions.prompts(sessionId))?.at(-1)
    return revision === undefined ? this.host.prompts.current() : this.host.prompts.version(revision)
  }
  /** Whether a Session is authorized to read `revision` (its active revision or any revision it previously ran under). */
  mayRead(sessionId: string, revision: number): boolean {
    return revision === this.promptVersion(sessionId).revision || (this.host.store.get(KV.sessions.prompts(sessionId)) ?? []).includes(revision)
  }
  /** Returns a tool registrar for `agent` that renders tool output as JSON text and attaches `output.image` as an image when present. */
  private registerTool(agent: Agent, binding: SessionBinding): RegisterTool {
    return (name, description, schema, execute) => {
      binding.disposers.push(agent.ctx.tools.register({ name, description, parameters: jsonSchemaParameters(schema),
        output: { schema: { type: 'object', additionalProperties: true }, render: (_args, value) => {
          const text = { type: 'text' as const, text: JSON.stringify(value) }
          const image = value && typeof value === 'object' && 'image' in value ? (value as { image: never }).image : undefined
          return image ? [text, { type: 'image' as const, attachment: image }] : [text]
        } },
        execute: (args, execution) => execute(schema.parse(args), execution.signal) }))
    }
  }
  /** Returns `sessionId`'s active model-budget retry state (`{ model_retry }`) for status listings, or `{}` when not waiting on one. */
  modelRetry(sessionId: string | undefined) {
    const retry = sessionId ? this.retryHealth.get(sessionId) : undefined
    return retry ? { model_retry: retry } : {}
  }
  private updateModelHealth(): void {
    const retries = this.retryHealth.list()
    this.host.health.set(retries.length
      ? { state: 'error', detail: retries.slice(0, 5).map(item => `${item.sessionId}: ${item.provider} is over its model budget; retried ${item.attempts} times, waiting since ${item.since}; the model and retry policy are unchanged`).join('; ') + (retries.length > 5 ? `; ${retries.length - 5} more Sessions` : ''), at: retries.at(-1)!.lastAt }
      : { state: 'ready', detail: 'No managed Session is waiting on a model budget retry' })
  }
  private ticketOf(agent: Agent): Ticket | undefined {
    const ticketId = ticketOfSession(agent.id)
    return ticketId === undefined ? undefined : this.host.store.tickets.get(ticketId)
  }
  /**
   * `as` is `'master'` when `ensure` binds the main Session right now. The rebind in `Runtime` ensures the new segment before it
   * commits `masterId()`, so at that moment `masterId()` still names the old segment; without `as` the new main Session looked like a
   * stranger's and got nothing (2026-12-08，首启实测：Chief 直到下一次引擎重启才带上插件的提示词与工具).
   *
   * p10（2026-12-08）：被监听的主会话（DS-Bot 的 Chief）不装饰。此前这里把它当成插件自己的 orchestrator：系统提示整段换成插件的
   * （实测 19.8K 字的原生人设 → 41.9K 字的插件提示，Chief / Main Bot / Bot team 出现 0 次）、tools.restrict 收走 bash / write /
   * web_search / schedule_* 等 16 个工具、再挂 14 个编排工具——用户每重启一次，Chief 就换一个人。插件自己的主会话（独立部署）照旧装饰。
   */
  private async decorate(agent: Agent, as?: 'master'): Promise<void> {
    if (this.bindings.has(agent)) return
    const host = this.host
    const master = as === 'master' || agent.id === host.masterId()
    if (master && !host.decorateMaster(agent.id)) return
    const ticket = master ? undefined : this.ticketOf(agent)
    if (!master && !ticket) { this.limitSubagent(agent); return }
    const binding: SessionBinding = { disposers: [] }
    this.bindings.set(agent, binding)
    this.retryHealth.restore(agent.id, agent.session.snapshotEvents())
    if (agent.status === 'idle') this.retryHealth.clear(agent.id)
    this.updateModelHealth()
    // Disable variable interpolation so literal ${{ ... }} expressions in team prompts are preserved.
    binding.disposers.push(agent.ctx.systemPrompt.section({ name: 'dsh-superagent-policy', order: 9999, interpolate: false, text: context => {
      const version = this.promptFor(agent, context.signal !== undefined)
      const current = ticket && host.store.tickets.get(ticket.id)
      const composed = host.prompts.compose(version.config, master ? 'orchestrator' : 'worker', current ? host.environment(current) : undefined)
      return `[dsh-superagent prompt revision ${version.revision}]\n${composed}\n${current ? mandateInstructions(current.mandate) : ''}`
    }, ...(master ? { complete: true } : {}) }))
    // A recreated skill scope (e.g. after the skills service restarts) starts empty, so reset `binding.skills` before rebinding.
    const skillScope = agent.ctx.inject(['skills'], scope => {
      binding.scope = scope
      binding.skills = undefined
      this.bindSkills(binding, host.prompts.current())
    })
    binding.disposers.push(() => { skillScope.dispose().catch((error: unknown) => { this.ctx.logger.warn('dsh-superagent could not release a skill scope: %s', String(error)) }) })
    await skillScope
    // Bail out if the agent was disposed while awaiting the skill scope.
    if (this.bindings.get(agent) !== binding) return
    const register = this.registerTool(agent, binding)
    for (const tool of host.tools(agent, ticket)) register(tool.name, tool.description, tool.schema, tool.execute)
    if (master) {
      // goal-0acebfbf R6：master 收起 bash/write 等执行面——决策层不亲自动手（0.78.1 主 bot 语义）。
      // 之前 Chief 对 'have a worker create file' 直接 bash 自做，eval 流程永远轮不到跑（orchestrator_eval 0 命中实证）。
      binding.disposers.push(agent.ctx.tools.restrict({ allow: ['skill', 'read', 'read_image', 'job_output', 'job_list', 'job_kill'] }),
        agent.ctx.tools.guard(execution => noWait(execution, () => this.routed(agent))))
    } else {
      // An Executor Session keeps the profile's work tools it has, which DSH requires to be known; its own tools are not masked.
      binding.disposers.push(...this.workOnly(agent, ticket!.id))
    }
  }
  /**
   * Whether a Session runs the router preset: as DSH's preset registry last selected it, read through the session projection
   * on a DSH whose registry has no `presetForSession`, else as it was created; `standard`, the safer caps, when unreadable.
   */
  private routed(agent: Agent): boolean {
    try {
      const presets = this.ctx.get('agentPresets') as { presetForSession?: (session: Agent['session']) => string | null } | undefined
      const projections = this.ctx.get('sessionProjections') as { stateOf?: (session: Agent['session'], key: string) => unknown } | undefined
      const selected = typeof presets?.presetForSession === 'function' ? presets.presetForSession(agent.session)
        : projections?.stateOf?.(agent.session, 'agentPreset')
      return (selected ?? agent.session.header.agentPreset) === ROUTER_PRESET
    } catch { return false }
  }
  /**
   * An Executor Session's tools: only the profile's work tools, which DSH requires to be known, and none once its ticket
   * ended. A failed or blocked worker keeps its tools, so a person may continue it in its Session; only automated input waits
   * (see the executor). Read inherited tools through the parent scope, which includes the preset's tools. The global view
   * misses preset tools; the agent's own view also includes local tools such as subagent, which restrict refuses to name.
   */
  private workOnly(agent: Agent, ticketId: string): (() => void)[] {
    const store = this.host.store
    const parent = scopeParentOf(agent)
    // 复测 #2：必需工具缺位不再静默丢——fail-closed 拒绝执行 + 挂 health，缺口人人可见。
    const missing = missingWorkTools(name => Boolean(agent.ctx.tools.get(name, parent)))
    if (missing.length > 0) {
      this.toolGaps.set(agent.id, missing)
      this.ctx.logger.warn('dsh-superagent: worker session %s is missing required tools: %s', agent.id, missing.join(', '))
    } else this.toolGaps.delete(agent.id)
    this.updateToolHealth()
    const allow = WORK_TOOLS.filter(name => agent.ctx.tools.get(name, parent))
    return [agent.ctx.tools.restrict({ allow }), agent.ctx.tools.guard(() => {
      if (missing.length > 0) return `Session is missing required tools (${missing.join(', ')}); report the gap to the orchestrator instead of working around it`
      const current = store.tickets.get(ticketId)
      return !current || !liveTicket(current) ? 'Ticket ended; new work needs a new authorized ticket' : undefined
    })]
  }
  /** Aggregates worker tool gaps onto the 'tools' health entry: error naming sessions and tools, ready when complete. */
  private updateToolHealth(): void {
    const gaps = [...this.toolGaps]
    this.host.toolHealth.set(gaps.length
      ? { state: 'error', detail: gaps.slice(0, 5).map(([id, tools]) => `${id}: missing ${tools.join(', ')}`).join('; ')
          + (gaps.length > 5 ? `; ${gaps.length - 5} more sessions` : ''), at: new Date().toISOString() }
      : { state: 'ready', detail: 'Every worker session has its required tools' })
  }
  /**
   * A subagent of an Executor Session, or of one of its subagents, which runs under DSH's `standard` preset with the worker's
   * permissions, gets the same work tools as the worker, and none once the worker's ticket ended. Any other agent is left as
   * it is.
   */
  private limitSubagent(agent: Agent): void {
    let parent = agent.session.header.parentSession
    // Up the subagents' parents to the worker, which are loaded while their subagents run.
    for (let depth = 0; parent !== undefined && ticketOfSession(parent) === undefined && depth < 8; depth++) {
      parent = this.ctx.agents.get(parent)?.session.header.parentSession
    }
    const ticketId = parent === undefined ? undefined : ticketOfSession(parent)
    if (ticketId === undefined || !this.host.store.tickets.get(ticketId)) return
    this.bindings.set(agent, { disposers: this.workOnly(agent, ticketId), subagent: true })
  }
  /** Register the skills of a prompt version in the agent's skill scope, in place of an earlier version's. */
  private bindSkills(binding: SessionBinding, version: PromptVersion): void {
    const { scope, skills: previous } = binding
    if (!scope || previous?.revision === version.revision) return
    previous?.dispose()
    const disposers: (() => void)[] = []
    for (const [name, content] of this.host.prompts.skills(version.config)) {
      const bundled = name === 'feishu' || name === 'github' ? bundledSkills[name] : undefined
      const body = version.config.skills[name] ?? ''
      const description = bundled?.description ?? (body.replace(/\s+/g, ' ').slice(0, 120) || 'Custom dsh-superagent operational skill.')
      disposers.push(scope.skills.register({ name: `${SKILL_PREFIX}${name}`, description, content, source: 'runtime',
        ...(bundled ? { resourceBase: { kind: 'directory' as const, path: dirname(bundled.path) } } : {}) }))
    }
    binding.skills = { revision: version.revision, dispose: () => { disposers.forEach(dispose => dispose()) } }
  }
  /** Return the current prompt version, updating the agent's skills and recording the revision in Store when bound to a model request. */
  private promptFor(agent: Agent, bind: boolean): PromptVersion {
    const version = this.host.prompts.current()
    if (!bind) return version
    const binding = this.bindings.get(agent)
    if (binding) this.bindSkills(binding, version)
    const { store } = this.host
    const revisions = store.get(KV.sessions.prompts(agent.id)) ?? []
    const bound = [...revisions.filter(revision => revision !== version.revision), version.revision]
    if (revisions.at(-1) !== version.revision) store.set(KV.sessions.prompts(agent.id), bound)
    return version
  }
  /** Releases registrations for `agent` in reverse order (LIFO); disposing its skill scope releases its skills as well. */
  private release(agent: Agent): void {
    const binding = this.bindings.get(agent)
    if (!binding) return
    this.bindings.delete(agent)
    if (this.toolGaps.delete(agent.id)) this.updateToolHealth()
    binding.skills?.dispose()
    for (const dispose of binding.disposers.splice(0).reverse()) {
      try { dispose() } catch (error) { this.ctx.logger.warn('dsh-superagent could not release what it registered for a Session: %s', String(error)) }
    }
  }
  /** Releases prompt sections, skills, and tools registered by `Sessions` across all decorated agents. */
  dispose(): void { for (const agent of [...this.bindings.keys()]) this.release(agent) }
}
