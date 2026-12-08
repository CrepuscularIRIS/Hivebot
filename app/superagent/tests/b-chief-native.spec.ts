import { describe, expect, it, vi } from 'vitest'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { Sessions, ROUTER_PRESET } from '../src/app/sessions.ts'
import { settingsPolicy, type Settings } from '../src/policy.ts'
import { localTrigger } from '../src/sources/local-trigger.ts'
import { z } from 'zod'

// p10（2026-12-08，M1）：Chief 会话归 DS-Bot 和用户管，插件只监听它。此前的行为是：引擎重启后插件把 Chief 当成自己的
// orchestrator 装饰——系统提示整段换成插件的（原生人设归零）、收走 bash / write 等工具、挂上 13 个编排工具；Chief 会话里
// 用户手打的消息被当成给插件下的指令，评估一判 accept 就开工单、往会话里投卡片（回灌）。
// 这里守住两件事：①被监听的主会话不装饰（提示词、工具、预设、模型、改名一概不碰），插件自己的会话照旧装饰；
// ②被监听时本地消息只记账（watchOnly），不评估、不开工单，跟 eval.mode 无关；独立部署不受影响。

const settings = (mode: 'off' | 'observe' | 'auto') => ({ paused: false, eval: { mode, timeoutSeconds: 120 }, policy: { rules: [], sources: {} } }) as unknown as Settings
const scope = { scope: () => ({ listened: false, observed: false }) } as never
const local = () => localTrigger({ sessionId: 's', messageId: 'm', text: 'do it', at: '2026-12-08T00:00:00.000Z' })
/** 同一条消息换到别的来源（GitHub 上一个不在名单里的人）。 */
const fromGithub = () => ({ ...local(), source: 'github', actor: { source: 'github', id: 'person' }, threads: [], channel: {} }) as never

describe('被监听的主会话：本地消息只记账', () => {
  const watched = settingsPolicy(settings('observe'), scope, t => t.source === 'local')
  it('observe 模式：不可评估，原因 watchOnly（不是「不是成员」那种准入问题）', () => {
    const gate = watched.gate(local(), { subscriptions: [], context: [] } as never, [])
    expect(gate).toEqual({ admissible: false, reason: 'watchOnly' })
  })
  it('auto 模式下也一样：用户在跟 Chief 说话，不是在给插件开工单', () => {
    const gate = settingsPolicy(settings('auto'), scope, t => t.source === 'local').gate(local(), { subscriptions: [], context: [] } as never, [])
    expect(gate).toEqual({ admissible: false, reason: 'watchOnly' })
  })
  it('别的来源不经过这道判断', () => {
    expect(watched.gate(fromGithub(), { subscriptions: [], context: [] } as never, [])).toEqual({ admissible: false, reason: 'not_a_member' })
  })
  it('独立部署（没传这个判断）：本机 owner 的直接消息照旧是 explicit 请求', () => {
    for (const mode of ['observe', 'auto'] as const) {
      const gate = settingsPolicy(settings(mode), scope).gate(local(), { subscriptions: [], context: [] } as never, [])
      expect(gate).toMatchObject({ admissible: true, strength: 'explicit' })
    }
  })
})

/** 一个假的 ctx：把插件往会话上挂的东西都记下来。own=插件自己的主会话 id，其余会话一律当作 DS-Bot 的。 */
function rig(own: string, masterId: string, opts: { evalModel?: boolean; missing?: boolean } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'chief-'))
  const section = vi.fn((_spec: unknown) => () => {})
  const register = vi.fn(() => () => {})
  const restrict = vi.fn(() => () => {})
  const guard = vi.fn(() => () => {})
  const skills = vi.fn(() => () => {})
  const append = vi.fn()
  const resolveCallConfig = vi.fn(async (m: { provider: string; model: string }) => ({ provider: m.provider, model: m.model }))
  const create = vi.fn()
  const rename = vi.fn()
  const select = vi.fn(async () => 'ok')
  const handlers: Record<string, (...args: unknown[]) => unknown> = {}
  const mk = (id: string) => {
    const tools = { register, restrict, guard, get: vi.fn(() => undefined) }
    const ctx = {
      systemPrompt: { section },
      on: vi.fn(() => () => {}),
      effect: (fn: () => (() => void)[]) => { const disposers = fn(); return () => disposers.forEach(dispose => dispose()) },
      tools,
      inject: (_deps: string[], fn: (scope: unknown) => void) => {
        fn({ skills: { register: skills }, dispose: async () => {} })
        return Object.assign(Promise.resolve(), { dispose: async () => {} })
      },
    }
    return { id, ctx, status: 'idle', inbox: { nextTurn: [], nextStep: [] }, session: { id, header: {}, requestHeader: () => undefined, snapshotEvents: () => [], append } }
  }
  const agents = new Map([own, masterId].filter(Boolean).map(id => [id, mk(id)]))
  const ctx = {
    on: vi.fn(() => () => {}),
    inject: (_deps: string[], fn: (child: unknown) => void) => {
      fn({ on: (name: string, handler: (...args: unknown[]) => unknown) => { handlers[name] = handler; return () => {} }, get: () => ({ select }) })
      return Object.assign(Promise.resolve(), { dispose: async () => {} })
    },
    agents: { get: (id: string) => agents.get(id) }, workspaceRegistry: { create: async () => ({ id: 'w' }) },
    logger: { warn: vi.fn() },
    sessionPersistence: { flush: async () => {} },
    llm: { resolveCallConfig },
    sessionController: { resolveAgent: async (id: string) => agents.has(id) ? { agent: agents.get(id) } : { error: { code: 'session/not-found' } },
      create, rename, modelCatalog: () => [] },
    permissionPresets: { current: () => 'workspace-write', set: vi.fn(), defaultPreset: 'workspace-write',
      resolve: (name: string) => ({ sandbox: name, approval: name === 'danger-full-access' ? 'never' : 'ask' }) },
    get: () => undefined,
  }
  const prompts = { current: () => ({ revision: 1, config: { skills: {} } }), version: () => ({ revision: 1, config: { skills: {} } }),
    compose: () => 'PLUGIN PROMPT', skills: () => [] }
  const host = {
    context: ctx, prompts, health: { set: vi.fn() } as never, toolHealth: { set: vi.fn() } as never, masterId: () => masterId, decorateMaster: (id: string) => id === own,
    lifetime: new AbortController().signal, closing: () => false, environment: () => [], tools: () => (opts.missing ? [] : [{ name: 'orchestrator_route', description: 'route', schema: z.object({}), execute: async () => ({}) }]),
    effects: { handle() {}, enqueue() {}, idle: async () => {}, pending: () => false },
    store: { tickets: { list: () => [], get: () => undefined }, settings: () => ({ eval: { model: opts.evalModel ? { provider: 'p', model: 'm' } : null } }),
      get: () => undefined, set() {}, keys: () => [] },
    dataDir: dir,
  }
  const sessions = new Sessions(host as never)
  return { sessions, agents, ctx, mk, section, register, restrict, guard, skills, append, resolveCallConfig, create, rename, select, handlers, dir }
}

describe('被监听的主会话（DS-Bot 的 Chief）：插件不装饰它', () => {
  it('decorate 什么都不挂：没有提示词段、没有工具、不收窄工具，读数里 decorated=false', async () => {
    const r = rig('own-1', 'chief-1')
    try {
      await (r.sessions as never as { decorate(a: unknown, as?: string): Promise<void> }).decorate(r.agents.get('chief-1'), 'master')
      expect(r.section).not.toHaveBeenCalled()
      expect(r.register).not.toHaveBeenCalled()
      expect(r.restrict).not.toHaveBeenCalled()
      expect(r.guard).not.toHaveBeenCalled()
      expect((r.sessions as never as { permissions(): { sessions: { decorated: boolean }[] } }).permissions().sessions.map(s => s.decorated)).toEqual([false])
    } finally { rmSync(r.dir, { recursive: true, force: true }) }
  })
  it('插件自己的主会话（独立部署）照旧装饰：挂提示词段、收窄工具', async () => {
    const r = rig('own-1', 'own-1')
    try {
      await (r.sessions as never as { decorate(a: unknown): Promise<void> }).decorate(r.agents.get('own-1'))
      expect(r.section).toHaveBeenCalledTimes(1)
      expect(r.section.mock.calls[0]?.[0]).toMatchObject({ name: 'dsh-superagent-policy', complete: true })
      expect(r.restrict).toHaveBeenCalledTimes(1)
      expect(r.register).toHaveBeenCalled()
    } finally { rmSync(r.dir, { recursive: true, force: true }) }
  })
  it('ensure：不新建会话、不给 Chief 种模型、不改名；会话不存在就报错（不替它造一个）', async () => {
    const r = rig('own-1', 'chief-1', { evalModel: true })
    try {
      await r.sessions.ensure('chief-1', r.dir, 'dsh-superagent orchestrator', 'orchestrator', { keepTitle: true })
      expect(r.create).not.toHaveBeenCalled()
      expect(r.rename).not.toHaveBeenCalled()
      expect(r.append).not.toHaveBeenCalled()
      expect(r.resolveCallConfig).not.toHaveBeenCalled()
      expect(r.section).not.toHaveBeenCalled()
      await expect(r.sessions.ensure('chief-gone', r.dir, 'x', 'orchestrator', { keepTitle: true })).rejects.toMatchObject({ code: 'session/not-found' })
      expect(r.create).not.toHaveBeenCalled()
    } finally { rmSync(r.dir, { recursive: true, force: true }) }
  })
  it('ensure：插件自己的主会话照旧——建会话、种模型、装饰', async () => {
    const r = rig('own-1', 'own-1', { evalModel: true })
    try {
      r.agents.delete('own-1') // 会话还不存在
      r.create.mockImplementation(async () => { r.agents.set('own-1', r.mk('own-1')) })
      await r.sessions.ensure('own-1', r.dir, 'orchestrator', 'orchestrator')
      expect(r.create).toHaveBeenCalledTimes(1)
      expect(r.rename).toHaveBeenCalledWith({ sessionId: 'own-1', title: 'orchestrator' })
    } finally { rmSync(r.dir, { recursive: true, force: true }) }
  })
  it('界面给 Chief 选了别的预设：插件不把它改回自己的 router 预设', async () => {
    const r = rig('own-1', 'chief-1')
    try {
      r.sessions.install()
      await r.handlers['agent-preset/selected']?.('chief-1', 'standard')
      expect(r.select).not.toHaveBeenCalled()
    } finally { rmSync(r.dir, { recursive: true, force: true }) }
  })
  it('插件自己的主会话被界面改了预设：照旧选回 router', async () => {
    const r = rig('own-1', 'own-1')
    try {
      r.sessions.install()
      await r.handlers['agent-preset/selected']?.('own-1', 'standard')
      expect(r.select).toHaveBeenCalledWith(r.agents.get('own-1'), ROUTER_PRESET)
    } finally { rmSync(r.dir, { recursive: true, force: true }) }
  })
})
