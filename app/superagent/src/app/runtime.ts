// 来源: repos/dsh-superagent-prototype@6337fc823ce2:src/app/runtime.ts（搬运阶梯三级：复制改造；MIT）
/** Application composition root and lifecycle manager for dsh-superagent. */
import { Service, type Context } from '@deepseek-ai/cordis'
import type { Agent } from '@deepseek-ai/dsh-agent'
import type { SessionId } from '@deepseek-ai/dsh-session'
import type {} from '@deepseek-ai/dsh-api-session-controller'
import type {} from '@deepseek-ai/dsh-session-persistence'
import type {} from '@deepseek-ai/dsh-workspace'
import type {} from '@deepseek-ai/dsh-permission-presets'
import type {} from '@deepseek-ai/dsh-system-prompt'
import type {} from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-skill'
import type {} from '@deepseek-ai/dsh-subprocess'
import { mkdirSync , watch as fsWatch } from 'node:fs'
import { join } from 'node:path'
import { acquireStateLock } from './lock.js'
import { Engine, key, reasonText, type EngineForSettings, type ReceiveResult, type Ticket, type Trigger } from '../core/index.ts'
import { readDsBotMainBotId, readDsBotBotIdentity, readDiscoveredMasterId, resolveMasterId, watchBotsMeta, resolveLiveMasterId, dsBotStateWatcher, createRebindScheduler, ensuresMaster } from './master-id.ts'
import { watchLocalMaster, type LocalMasterWatch } from '../sources/local.ts'
import { allowedSender, settingsPolicy } from '../policy.ts'
import { SourceRegistry } from '../sources/registry.ts'
import { Commands } from '../infra/commands.ts'
import type { Deployment, Machine } from '../deployment.ts'
import { environmentOf, ticketEnvironment, type Variable } from './execution-environment.ts'
import type { SetupProblem } from '../setup.ts'
import { DshExecutor, sourceTrigger, triggerMessage, workerSessionId } from '../executor/dsh.ts'
import { ticketCard } from './cards.ts'
import { MasterAssessor } from './assessment.ts'
import { KV } from '../kv.ts'
import { Store } from './store.ts'
import { evalsHealth } from './views/overview.ts'
import { TextCache } from './cache.ts'
import { Effects } from './effects.ts'
import { Prompts } from './prompts.ts'
import { registerHttp, type HttpHost } from './http.ts'
import type { LinkTarget } from './views/records.ts'
import { candidateCard, repliedTo, sourceLink, type LinkHost } from './links.ts'
import { eventNotice, followupNotice } from './notices.ts'
import { pullEndNotices } from '../sources/github-pull.ts'
import { HealthBoard } from '../infra/health.ts'
import { Outbox } from './outbox.ts'
import { Passes } from './passes.ts'
import { Setup } from './setup.ts'
import { feishuSettings } from '../sources/feishu.ts'
import { health, type Health, type SourceContext, type SourceHost } from '../sources/host.ts'
import { Sessions } from './sessions.ts'
import { PresetVisibility } from './preset-visibility.ts'
import { Settings } from './settings.ts'
import { sourceContextOf, type SourceContextDeps } from './source-context.ts'
import type { ResourceHost } from './resources.ts'
import { mainTools, type MainToolsHost } from './tools/main.ts'
import { executorTools, type ExecutorToolsHost } from './tools/executor.ts'

// Source plugins interact with dsh-superagent exclusively through the `SourceHost` service interface.
declare module '@deepseek-ai/cordis' { interface Context { orchestrator: SourceHost } }
const now = (): string => new Date().toISOString()

/**
 * Composition root of dsh-superagent that connects `Store`, `Setup`, `Engine`, `SourceRegistry`, `Effects`, `Outbox`, `Passes`, `Sessions`, `Settings`, `Prompts`, `DshExecutor`, and `MasterAssessor`.
 * Exposes the `SourceHost` service on the Cordis context for source plugins and coordinates startup, setup checks, HTTP route registration, and graceful shutdown.
 * Locks the state directory before opening SQLite so concurrent processes cannot corrupt or double-migrate state.
 */
export class Runtime extends Service implements SourceHost {
  readonly store: Store
  readonly setup: Setup
  readonly prompts: Prompts
  readonly effects: Effects
  readonly sources: SourceRegistry
  readonly commands: Commands
  readonly sessions: Sessions
  /** 走查 N04：插件自己的预设不进人的预设选择器；state 接口的 presets 读数从这里来。 */
  readonly presetVisibility: PresetVisibility
  readonly settings: Settings
  readonly executor: DshExecutor
  readonly assessor: MasterAssessor
  readonly outbox: Outbox
  readonly engine: Engine
  readonly passes: Passes
  readonly ready: Promise<void>
  private readonly board = new HealthBoard()
  private readonly runtimeHealth = this.board.claim('runtime', { state: 'starting', detail: '' })
  masterId: string  // R5：live 校验可重写（ds-bot 重建 Chief 会话场景）
  /** 没有主 bot 时插件自建的兜底会话 id；主会话是它或钉了 masterSessionId 时，这个主会话归插件管（独立部署）。 */
  private readonly ownMasterId: string
  private masterWatch: LocalMasterWatch | undefined
  private readonly sourceLinks = new TextCache(200_000)
  private readonly stopped = new AbortController()
  private readonly disposers: (() => void)[] = []
  private releaseLock?: () => Promise<void>
  private closingFlag = false
  private stopping?: Promise<void>
  private readonly sourceDeps: SourceContextDeps
  private readonly toolHost: MainToolsHost & ExecutorToolsHost
  /** Non-zero while a main-Session tool is executing an Engine command, suppressing self-triggered domain event notices. */
  private quiet = 0
  constructor(ctx: Context, readonly machine: Machine, restart: () => void) {
    super(ctx, 'orchestrator')
    const runtime = this
    const presetVisibility = this.presetVisibility = new PresetVisibility(() => this.ctx.get('agentPresets'))
    // Lock the state directory before opening the database so another process cannot migrate or write concurrently.
    mkdirSync(machine.stateDir, { recursive: true, mode: 0o700 })
    const compromised = (error: Error) => { this.runtimeHealth.set({ state: 'error', detail: error.message }); this.stopped.abort() }
    // 纠错轮二（Codex 复测 #1）：旧「无验尸拨 mtime」会偷活实例的锁——换 acquireStateLock
    // （owner 证据文件验尸：活→互斥拒；死→强制过期恢复）。语义锚定 tests/b-lock-xproc.spec.ts。
    const stateLock = acquireStateLock(machine.stateDir, ctx.logger)
    this.releaseLock = async () => { stateLock.release() }
    let opened: Store | undefined
    try {
      const report = (error: unknown) => { ctx.logger.warn('dsh-superagent: %s', String(error)) }
      const store = opened = this.store = new Store(join(machine.stateDir, 'orchestrator.sqlite'), report)
      const setup = this.setup = new Setup({ context: ctx, machine, lifetime: this.lifetime, restart })
      const deployed = () => setup.configured()
        ? environmentOf({ deployment: setup.deployment, sources: this.sources, settings: store.settings() }) : undefined
      const feishu = () => setup.configured() && !!setup.deployment.feishu
      const prompts = this.prompts = new Prompts(store, () => machine.promptMaxChars.get(), deployed, feishu)
      // B41a：discovered=UI 主 bot（m3 bots.json mainBotId，$PBOTS_DATA_DIR 或 config dataDir 下）。
      // 优先级 pin > discovered > stored > fallback。discovered 命中回写 KV，下次冷启动不用等发现。
      const discoverDataDir = machine.dataDir ?? process.env.PBOTS_DATA_DIR
      // goal-0acebfbf: DS-Bot 基底——bot/state.json mainBotIds[0] 优先（Chief），m3 bots.json 兜底。
      const discovered = readDsBotMainBotId(discoverDataDir) ?? readDiscoveredMasterId(discoverDataDir)
      const ownMasterId = this.ownMasterId = `orchestrator-${key(machine.stateDir)}`
      const masterId = this.masterId = resolveMasterId(machine.masterSessionId, discovered, store.get(KV.runtime.masterId) ?? undefined, ownMasterId)
      // B32：pin 命中不回写 KV——换绑后清空 masterSessionId 即回退到已存值（plan Task 2 语义）。
      if (!machine.masterSessionId?.trim()) store.set(KV.runtime.masterId, masterId)
      const commands = this.commands = new Commands(() => setup.deployment, setup.commandEnvironment, this.lifetime)
      const board = this.board
      const effects = this.effects = new Effects(store, board)
      const sources = this.sources = new SourceRegistry(() => store.settings(), board, kind => {
        // Sync source member lists once startup completes when a source plugin loads dynamically.
        if (kind.policy?.sync) void this.ready?.then(() => this.settings.syncable().includes(kind.kind) ? this.settings.sync(kind.kind) : undefined)
          .catch(() => { /* sync() records its failure in health. */ })
        return () => {}
      })
      const links: LinkHost = { store, links: this.sourceLinks, commands, sources, lifetime: this.lifetime }
      const link = (trigger: Trigger, signal?: AbortSignal) => sourceLink(links, trigger, signal)
      const environment = (ticket: Ticket) => this.ticketEnvironment(ticket)
      const resources: ResourceHost = { store, pages: new TextCache(4_000_000), prompts, commands, masterId: () => this.masterId, context: ctx,
        promptVersion: id => this.sessions.promptVersion(id), mayRead: (id, revision) => this.sessions.mayRead(id, revision),
        feishuPageSize: () => feishuSettings(sources).readPageSize, sourceLink: link }
      const sessions = this.sessions = new Sessions({ context: ctx, store, prompts, effects, health: board.claim('models'),
        toolHealth: board.claim('tools', { state: 'ready', detail: 'Every worker session has its required tools' }), masterId: () => this.masterId,
        lifetime: this.lifetime, dataDir: machine.dataDir, decorateMaster: id => this.ownsMaster(id),
        closing: () => this.closing(), environment,
        tools: (agent, ticket) => ticket ? executorTools(this.toolHost, ticket) : mainTools(this.toolHost, agent) })
      const policyChanged: EngineForSettings['policyChanged'] = (from, to, effects) => { this.engine.policyChanged(from, to, effects) }
      this.settings = new Settings({ store, sources, engine: { policyChanged }, health: board, context: ctx, lifetime: this.lifetime, sessions,
        sourceHost: this, setup, requestPass: () => { this.passes.request() } })
      this.executor = new DshExecutor({ context: ctx, get engine() { return runtime.engine }, store, effects, health: board.claim('worker'), machine,
        lifetime: this.lifetime, sessions, closing: () => this.closing(), paused: () => this.paused(), environment, sourceLink: link,
        repliedTo: trigger => repliedTo({ store, sources }, trigger) })
      this.assessor = new MasterAssessor({ get engine() { return runtime.engine }, commands, get deployment() { return setup.deployment }, effects,
        settings: () => store.settings(), paused: () => this.paused(), threadContext: trigger => sources.threadContext(trigger),
        deliver: (id, text) => sessions.prompt(this.masterId, id, text, 'wake'), candidateCard: candidate => candidateCard(links, candidate) })
      const outbox = this.outbox = new Outbox({ store, effects, sources, commands, paused: () => this.paused() })
      const { assessor, executor } = this
      // p10（2026-12-08）：主会话是 DS-Bot 的 Chief 时，它里面的用户消息只记账（见 policy.ts 的 watching）。
      const policy = () => settingsPolicy(store.settings(), sources, trigger => trigger.source === 'local' && !this.ownsMaster(this.masterId))
      const engine = this.engine = new Engine({ repo: store, scope: sources, policy, assessor, executor,
        outbox, prepareTicket: (ticket, outcome) => executor.prepare(ticket, outcome), emit: event => {
          // Notify the main Session only about domain events it did not initiate itself.
          const notice = this.quiet ? undefined : eventNotice(event, id => store.tickets.get(id))
          if (notice) sessions.notify(...notice)
          // A person's message that reached an open ticket is the ticket's; the main Session hears of it in the same transaction,
          // and of one for an ended ticket once it resumes, unless it routed the message there itself.
          const followed = !this.quiet && (event.type === 'trigger.received' || event.type === 'ticket.resumed' || event.type === 'trigger.followup')
          const followup = followed ? followupNotice(store, sources, event.data.triggerId) : undefined
          if (followup) sessions.relay(followup.id, followup.text)
          // Notify the ticket's conversations whenever it ends via a pull request.
          const ended = event.type === 'ticket.ended' ? store.tickets.get(event.data.ticketId) : undefined
          if (ended && setup.configured()) {
            const request = store.triggers.get(ended.origin.triggerId)?.text ?? ''
            for (const message of pullEndNotices(ended, request, setup.deployment.repository ?? '')) outbox.send(message) /* goal-0acebfbf R3 */
          }
        } })
      // p10（2026-12-08）：上一进程留下的进行中评估立刻重排——评估在内存里，重启后没人会给它结论，留着它只会占着会话线程
      // 直到 120 秒截止时间。放在引擎刚建好、处理循环还没建出来的时候：这一刻本进程不可能有自己刚开的评估。
      const interrupted = engine.resumeInterruptedEvals()
      if (interrupted > 0) ctx.logger.info('dsh-superagent: queued again %d evaluation(s) left in progress by an earlier run', interrupted)
      // Update the `evals` health entry on every pass if an evaluation failed as unavailable within the last hour.
      const evals = board.claim('evals', { state: 'ready', detail: 'No unavailable Eval in the last hour' })
      const evaluateDue = () => { engine.evaluateDue(); evals.set(evalsHealth(store)) }
      const passes = this.passes = new Passes({ engine: { receive: trigger => engine.receive(trigger), evaluateDue }, effects,
        health: this.runtimeHealth, lifetime: this.lifetime, configured: () => setup.configured(), closing: () => this.closing() })
      this.sourceDeps = { store, engine, outbox, commands, sources, get ready() { return runtime.ready },
        get deployment() { return setup.deployment }, configured: () => setup.configured(),
        get setupProblem() { return setup.problem }, get feishuProblem() { return setup.feishuProblem }, receive: trigger => passes.receive(trigger) }
      // B33：主 bot 会话（masterSessionId 钉定的那个；没钉就是 DS-Bot 主 bot 的当前段）的用户消息 → local Trigger → engine intake。
      // 没有主 bot 时 masterId 是 orchestrator-<hash> 兜底会话，收不到 UI 消息 = 不监听 UI。
      // UI 验收 B2 残余：监听一直挂着，换段只 retarget（补记窗口内先到的用户消息），不再摘旧挂新。
      const masterWatch = this.masterWatch = watchLocalMaster(ctx, { receive: trigger => passes.receive(trigger) })
      this.disposers.push(() => masterWatch.stop())
      masterWatch.retarget(masterId)
      // B41a：UI 主 bot 变更（setMain 写 bots.json）→ 重解析 masterId → 不匹配则 restart 重订。
      // watch 只在未 pin（masterSessionId 空）时挂；discovered 已是当前值时不动作。
      if (!machine.masterSessionId?.trim()) {
        const watchDir = machine.dataDir ?? process.env.PBOTS_DATA_DIR
        if (watchDir) this.disposers.push(watchBotsMeta(watchDir, masterId, restart))
      }

      this.toolHost = { context: ctx, engine, store, prompts, sessions, settings: this.settings, assessor, resources,
        get github() { return runtime.context({ kind: 'github', health: ['github'] }) },
        requestPass: () => { passes.request() }, sendReplies: () => outbox.sent(),
        quietly: run => { this.quiet++; try { return run() } finally { this.quiet-- } } }
      this.ready = this.initialize()
    } catch (error) {
      // Release the database and state lock if initialization fails so an in-process restart can reacquire them.
      try { opened?.close() } finally { stateLock.release() }
      throw error
    }
  }
  get health(): Readonly<Record<string, Health>> { return this.board.all }
  /** Aborted when dsh-superagent stops or loses its state directory lock, cancelling running reads and subprocesses. */
  get lifetime(): AbortSignal { return this.stopped.signal }
  context(kind: { kind: string; health: readonly string[] }): SourceContext { return sourceContextOf(this.sourceDeps, kind) }
  /** Resolved deployment; throws while waiting for setup (`!configured()`). */
  get deployment(): Deployment { return this.setup.deployment }
  configured(): boolean { return this.setup.configured() }
  get setupProblem(): SetupProblem | undefined { return this.setup.problem }
  /** Why the Feishu bot is unavailable even though the Feishu Source configures a CLI. */
  get feishuProblem(): SetupProblem | undefined { return this.setup.feishuProblem }
  links(): LinkTarget {
    const resolved = this.setup.configured() ? this.setup.deployment : undefined
    const links = resolved ? { repository: resolved.repository, ...(resolved.feishu ? { feishu: resolved.feishu } : {}) } : {}
    return channel => this.sources.link(channel, links)
  }
  ticketEnvironment(ticket: Ticket): Variable[] {
    const trigger = sourceTrigger(this, ticket)
    const { setup: { deployment }, sources } = this
    return ticketEnvironment({ deployment, sources, settings: this.store.settings(), ticket, ...trigger ? { trigger } : {} })
  }
  checkSetup(): void { this.setup.check() }
  receive(trigger: Trigger): ReceiveResult { return this.passes.receive(trigger) }
  idle(): Promise<void> { return this.passes.idle() }
  pump(): Promise<void> { return this.passes.pump() }
  sendReplies(): Promise<void> { return this.outbox.sent() }
  private closing(): boolean { return this.closingFlag }
  /**
   * p10（2026-12-08）：主会话归不归本插件管。钉了 masterSessionId、或它就是插件自建的兜底会话 → 归（独立部署：挂本插件的提示词和工具）；
   * 否则它是 DS-Bot 的主 bot（Chief）→ 不归：只被监听（记账），不装饰、不替它开工单、不往它的会话里投卡片。
   */
  ownsMaster(id: string): boolean { return !!this.machine.masterSessionId?.trim() || id === this.ownMasterId }
  /** Hold evaluation, dispatch, and outbound delivery while paused or awaiting setup; sources still record incoming triggers. */
  private paused(): boolean { return !this.setup.configured() || this.store.settings().paused }
  private async initialize(): Promise<void> {
    // Register management HTTP routes before setup completes so operators can fix setup problems in the UI.
    // 走查 N04：先过滤登记处的 list() 再挂 HTTP 路由，state 里的 presets 读数一出来就是现读的（读不到按「还会被列出来」算）。
    this.presetVisibility.apply()
    await this.presetVisibility.check()
    if (this.presetVisibility.outcome === 'unavailable') this.ctx.logger.warn('dsh-superagent: the agent preset registry cannot be filtered; its internal presets stay listed for people')
    this.disposers.push(registerHttp(this.ctx, this.httpHost()))
    // goal-0acebfbf R5 + 纠错轮二（Codex #2）：ds-bot 段轮转后 state.json 不更新——
    // 一次性校验会留半切换（新段能回复但 watch/KV/ensure 留旧段）。改为初始化校验 + 60s 周期巡检，
    // 每次漂移都原子重挂（watch+KV+ensure 同步走）。
    if (!this.machine.masterSessionId?.trim()) {
      const scheduler = createRebindScheduler(() => this.rebindMasterIfNeeded(), { firstMs: 300, settleMs: 3000 })
      await scheduler.now()
      const dataDir = this.machine.dataDir ?? process.env.PBOTS_DATA_DIR
      // UI 验收 B2 残余：DS-Bot 换段落盘即刻重算（state.json 是原子替换，watch 的是 bot/ 目录），不等下一次巡检。
      const stateWatch = dsBotStateWatcher(dataDir, () => { scheduler.soon() })
      stateWatch.ensure()
      const timer = setInterval(() => { stateWatch.ensure(); void scheduler.now().catch(() => { /* 巡检失败下轮再试 */ }) }, 60_000)
      this.disposers.push(() => { stateWatch.close(); scheduler.stop(); clearInterval(timer) })
    }
    if (!await this.setup.run(this.store.settings())) {
      this.runtimeHealth.set({ ...health('paused', 'setupPending'), at: now() })
      return
    }
    this.sessions.install()
    this.executor.install()
    await this.ensureMaster(this.masterId)
    for (const id of this.settings.syncable()) await this.settings.sync(id).catch(() => { /* sync() records its failure in health. */ })
    // If stop() was called while awaiting setup, session creation, or policy sync, do not start background loops.
    if (this.closing()) return
    this.executor.resume()
    this.passes.start()
    this.effects.start()
    this.runtimeHealth.set({ state: 'ready', detail: 'Orchestrator is ready', at: now() })
  }
  /**
   * Codex 复测 #2：masterId 漂移的原子重挂。每次调用：live 解析（DS-Bot 认定的主 bot 当前段）→
   * 漂移则一次完成 监听切到新段（补记换段窗口内先到的用户消息）→ 新段 ensure（keepTitle）→ masterId/KV 回写。任何一步失败
   * 抛给调用方（初始化=致命；巡检=吞掉下轮再试），不产生半切换的中间稳定态。
   */
  /**
   * p10（2026-12-09，K-040）：主会话的 ensure 都走这里。接入 DS-Bot（配了发现目录）时，主会话还没出现的那段里
   * 不建插件自己的兜底会话——否则 DS-Bot 的会话库里会永久留下一个没人用的空会话和一个指向状态目录的工作区
   * （理由与实测见 master-id.ts 的 ensuresMaster）。等 DS-Bot 把 Chief 建出来，巡检会改绑过去。
   */
  private async ensureMaster(id: string): Promise<void> {
    const discoveryDir = this.machine.dataDir ?? process.env.PBOTS_DATA_DIR
    if (!ensuresMaster({ pinned: !!this.machine.masterSessionId?.trim(), discoveryDir, masterId: id, fallbackId: this.ownMasterId })) {
      this.ctx.logger.info('dsh-superagent: the host app has no main bot yet; not creating a fallback orchestrator session (will bind when it appears)')
      return
    }
    await this.sessions.ensure(id, this.machine.stateDir, 'dsh-superagent orchestrator', 'orchestrator', { keepTitle: true })
  }
  private async rebindMasterIfNeeded(): Promise<void> {
    const sc = this.ctx.sessionController as unknown as { list: (...a: unknown[]) => Promise<{ items?: Array<{ sessionId?: string; updatedAt?: number }> }> }
    const dataDir = this.machine.dataDir ?? process.env.PBOTS_DATA_DIR
    // 身份认定跟 DS-Bot 认定的主 bot（state.json mainBotIds[0]，其次 m3 bots.json），不是跟当前 candidate。
    const live = await resolveLiveMasterId(this.masterId, { list: sc.list.bind(sc) },
      readDsBotBotIdentity(dataDir, readDsBotMainBotId(dataDir) ?? readDiscoveredMasterId(dataDir)))
    if (live === this.masterId) return
    this.ctx.logger.warn('dsh-superagent: master session rotated (%s → %s); rebinding atomically', this.masterId, live)
    // 监听切到新段（补记换段窗口内先到的用户消息）。retarget 指向同一会话是空操作：ensure 失败后下一轮重进这里
    // 不会重复补记。监听在构造时已建好，??= 只是防御。
    const watch = this.masterWatch ??= watchLocalMaster(this.ctx, { receive: t => this.passes.receive(t) })
    watch.retarget(live)
    // 纠错轮三自审：ensure 必须在 masterId/KV 提交之前——否则 ensure 失败时 watch/KV 已切到新段，
    // 下一轮 early-return（live===masterId）永不重试 ensure，留下「新段无 decorate」的半切换稳定态。
    if (this.setup.configured()) {
      await this.ensureMaster(live)
    }
    this.masterId = live
    this.store.set(KV.runtime.masterId, live)
  }
  private httpHost(): HttpHost {
    const runtime = this
    const { store, sources, prompts, sessions, settings, engine, executor, health, machine, ready, sourceLinks, setup, passes } = this
    return { store, sources, prompts, sessions, settings, engine, executor, health, machine, masterId: () => this.masterId, ready, sourceLinks, presetVisibility: this.presetVisibility,
      get deployment() { return setup.deployment },
      get setupProblem() { return setup.problem }, get feishuProblem() { return setup.feishuProblem },
      configured: () => setup.configured(), links: () => runtime.links(), ticketEnvironment: ticket => runtime.ticketEnvironment(ticket),
      checkSetup: () => { setup.check() }, requestPass: () => { passes.request() }, models: () => this.ctx.sessionController.modelCatalog() }
  }
  /** Idempotent stop; concurrent or repeated calls share the same shutdown promise. */
  stop(): Promise<void> { return this.stopping ??= this.shutdown() }
  private async shutdown(): Promise<void> {
    this.closingFlag = true; const passes = this.passes.stop(); this.stopped.abort()
    try {
      this.assessor.stop()
      const ids = [this.masterId, ...this.store.tickets.list().map(ticket => workerSessionId(ticket.id))]
      const agents = ids.map(id => this.ctx.agents.get(id as SessionId)).filter((agent): agent is Agent => agent !== undefined)
      for (const agent of agents) agent.cancel({ kind: 'user' }, { keepInbox: true })
      await Promise.allSettled([passes, this.effects.drain(), ...agents.map(agent => agent.whenIdle())])
      // The workers' jobs and subagents stop too: their ends would start worker turns without the tool limits released below.
      await this.executor.shutdown()
      this.executor.dispose()
      this.sessions.dispose()
      for (const dispose of this.disposers.reverse()) dispose()
      await this.ctx.sessionPersistence.flush()
    } finally {
      // Close the database before releasing the directory lock so another process cannot open the database mid-write; a compromised lock may already be released.
      this.setup.restore()
      try { this.store.close() } finally {
        const unreleased = (error: unknown) => { this.ctx.logger.warn('dsh-superagent could not release its state directory lock: %s',
          String(error)) }
        await this.releaseLock?.().catch(unreleased)
      }
    }
  }
}
