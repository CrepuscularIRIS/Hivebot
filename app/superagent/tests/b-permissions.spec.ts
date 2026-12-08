import { afterAll, describe, expect, it, vi } from 'vitest'
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import { FULL_ACCESS, legacyFullAccessToRelease, Sessions, type SessionPermissions } from '../src/app/sessions.ts'
import { readDsBotBotPermission } from '../src/app/master-id.ts'

// p10（2026-12-08，0.3.8 走查 F04）：插件不再给会话设权限。旧版本把每个它装饰的会话都设成 danger-full-access——DS-Bot 的
// Permissions 界面显示 Workspace，会话实际全权、审批 never。这里守住三件事：旧全权会被收回、用户在 DS-Bot 里的选择不被覆盖、
// 读数把沙箱模式和审批策略成对给出（DS-Bot 会把「全权但审批不是 never」归一成 workspace-write，只看一半会判错）。

const dirs: string[] = []
const tmp = () => { const dir = mkdtempSync(join(tmpdir(), 'perm-')); dirs.push(dir); return dir }
afterAll(() => { for (const dir of dirs) rmSync(dir, { recursive: true, force: true }) })

describe('该不该收回旧版本留下的全权', () => {
  it('当前是全权、用户没在 DS-Bot 里另设：收回', () => {
    expect(legacyFullAccessToRelease(FULL_ACCESS, undefined)).toBe(true)
  })
  it('当前不是全权：不动（workspace-write、read-only、读不到）', () => {
    for (const current of ['workspace-write', 'read-only', undefined]) expect(legacyFullAccessToRelease(current, undefined)).toBe(false)
  })
  it('用户给这个 Bot 设过权限（哪怕是别的）：不碰，归 DS-Bot 管', () => {
    expect(legacyFullAccessToRelease(FULL_ACCESS, 'workspace-write')).toBe(false)
    expect(legacyFullAccessToRelease(FULL_ACCESS, FULL_ACCESS)).toBe(false)
  })
})

const writeState = (dir: string, bots: unknown) => {
  mkdirSync(join(dir, 'bot'), { recursive: true })
  writeFileSync(join(dir, 'bot', 'state.json'), JSON.stringify({ mainBotIds: [], bots }))
}

describe('读 DS-Bot 上用户给 Bot 设的权限', () => {
  it('按 bot id、它的当前段、忙碌时另开的段都能找到', () => {
    const dir = tmp()
    writeState(dir, { 'bot-1': { permission: 'read-only', sessionId: 'part-2', openParts: [{ sessionId: 'part-3' }] }, 'bot-2': {} })
    expect(readDsBotBotPermission(dir, 'bot-1')).toBe('read-only')
    expect(readDsBotBotPermission(dir, 'part-2')).toBe('read-only')
    expect(readDsBotBotPermission(dir, 'part-3')).toBe('read-only')
    expect(readDsBotBotPermission(dir, 'bot-2')).toBeUndefined()
    expect(readDsBotBotPermission(dir, 'nobody')).toBeUndefined()
  })
  it('state.json 没写、损坏，或没给目录：undefined（当作没设过）', () => {
    const dir = tmp()
    expect(readDsBotBotPermission(dir, 'bot-1')).toBeUndefined()
    mkdirSync(join(dir, 'bot')); writeFileSync(join(dir, 'bot', 'state.json'), '{not json')
    expect(readDsBotBotPermission(dir, 'bot-1')).toBeUndefined()
    expect(readDsBotBotPermission(undefined, 'bot-1')).toBeUndefined()
  })
})

/** 一个假的 ctx 和 Sessions：permissionPresets 记下每次 set；dsBot 是用户在 DS-Bot 里给这个 Bot 设的权限。 */
function rig(current: string, dsBot?: string) {
  const dir = tmp()
  if (dsBot !== undefined) writeState(dir, { 'session-a': { permission: dsBot } })
  const set = vi.fn()
  const session = { id: 'session-a' }
  const agent = { id: 'session-a', session }
  const services: Record<string, unknown> = {
    sandboxPolicy: { resolve: () => ({ mode: current }) },
    approval: { effectivePolicy: () => current === FULL_ACCESS ? 'never' : 'ask' },
  }
  const ctx = {
    on() {},
    agents: { get: (id: string) => id === 'session-a' ? agent : undefined },
    logger: { warn: vi.fn() },
    permissionPresets: { current: () => current, set, defaultPreset: 'workspace-write',
      resolve: (name: string) => ({ sandbox: name, approval: name === FULL_ACCESS ? 'never' : 'ask' }) },
    get: (name: string) => services[name],
  }
  const sessions = new Sessions({ context: ctx, store: { tickets: { list: () => [] } }, prompts: {}, effects: { handle() {} }, health: {}, toolHealth: {},
    masterId: () => 'session-a', lifetime: new AbortController().signal, closing: () => false, environment: () => [], tools: () => [],
    dataDir: dir } as never)
  return { sessions, agent, session, set, ctx }
}
const settle = (sessions: Sessions, agent: unknown, role: 'orchestrator' | 'worker') =>
  (sessions as unknown as { settlePermissions(agent: unknown, role: 'orchestrator' | 'worker'): void }).settlePermissions(agent, role)

describe('ensure 的权限收尾', () => {
  it('worker 会话上挂着全权：收回到 profile 的默认', () => {
    const { sessions, agent, session, set } = rig(FULL_ACCESS)
    settle(sessions, agent, 'worker')
    expect(set.mock.calls).toEqual([[session, 'workspace-write']])
  })
  it('主会话挂着全权、DS-Bot 没给这个 Bot 设过权限：收回，并留一条日志', () => {
    const { sessions, agent, set, ctx } = rig(FULL_ACCESS)
    settle(sessions, agent, 'orchestrator')
    expect(set.mock.calls).toEqual([[{ id: 'session-a' }, 'workspace-write']])
    expect(ctx.logger.warn).toHaveBeenCalledTimes(1)
  })
  it('主会话挂着全权、但用户在 DS-Bot 里给这个 Bot 选了权限：不碰', () => {
    for (const chosen of [FULL_ACCESS, 'read-only']) {
      const { sessions, agent, set } = rig(FULL_ACCESS, chosen)
      settle(sessions, agent, 'orchestrator')
      expect(set).not.toHaveBeenCalled()
    }
  })
  it('会话本来就是别的预设：什么都不做', () => {
    for (const current of ['workspace-write', 'read-only']) {
      const { sessions, agent, set } = rig(current)
      settle(sessions, agent, 'worker'); settle(sessions, agent, 'orchestrator')
      expect(set).not.toHaveBeenCalled()
    }
  })
  it('收尾逻辑自己永远不会把会话设成全权', () => {
    for (const current of [FULL_ACCESS, 'workspace-write']) for (const chosen of [undefined, FULL_ACCESS, 'read-only']) {
      const { sessions, agent, set } = rig(current, chosen)
      settle(sessions, agent, 'worker'); settle(sessions, agent, 'orchestrator')
      for (const call of set.mock.calls) expect(call[1]).not.toBe(FULL_ACCESS)
    }
  })
})

describe('权限读数：沙箱模式和审批策略成对给', () => {
  // decorate 完成后这个会话才带上插件的提示词和工具；读数要能分出「已绑定、还没装饰」这一小段时间。
  const masterView = (current: string, decorated: boolean) => {
    const { sessions, agent } = rig(current)
    if (decorated) (sessions as unknown as { bindings: Map<unknown, { disposers: unknown[] }> }).bindings.set(agent, { disposers: [] })
    return sessions.permissions().sessions[0]
  }
  it('主会话：实时沙箱模式与审批策略，以及装饰了没有', () => {
    expect(masterView('workspace-write', true)).toEqual({ sessionId: 'session-a', role: 'master', decorated: true, preset: 'workspace-write', sandbox: 'workspace-write', approval: 'ask' })
    expect(masterView('workspace-write', false)?.decorated).toBe(false)
    expect(masterView(FULL_ACCESS, true)).toEqual({ sessionId: 'session-a', role: 'master', decorated: true, preset: FULL_ACCESS, sandbox: FULL_ACCESS, approval: 'never' })
  })
  it('主会话此刻没有活的 agent：不列', () => {
    const { sessions } = rig('workspace-write')
    ;(sessions as unknown as { host: { masterId(): string } }).host.masterId = () => 'session-gone'
    expect(sessions.permissions().sessions).toEqual([])
  })
  it('默认一栏给的是 profile 的默认预设这一对', () => {
    const { sessions } = rig(FULL_ACCESS)
    expect(sessions.permissions().default).toEqual({ preset: 'workspace-write', sandbox: 'workspace-write', approval: 'ask' })
    expect(sessions.permissions().sessions.map(entry => entry.role)).toEqual(['master'])
  })
})
describe('源码守卫', () => {
  it('src 里没有任何代码把会话设成 danger-full-access', () => {
    const walk = (dir: string): string[] => readdirSync(dir, { withFileTypes: true }).flatMap(entry =>
      entry.isDirectory() ? walk(join(dir, entry.name)) : entry.name.endsWith('.ts') ? [join(dir, entry.name)] : [])
    const offenders = walk(join(import.meta.dirname, '..', 'src')).filter(file => /permissionPresets\s*\.\s*set\([^;]{0,160}danger-full-access/s.test(readFileSync(file, 'utf8')))
    expect(offenders).toEqual([])
  })
})
