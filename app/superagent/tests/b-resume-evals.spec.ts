// p10（2026-12-08，M3）：进程重启后，上一进程留下的「进行中评估」不能等它的截止时间。
// 评估跑在内存里（MasterAssessor 的读缓存、effects 句柄），进程一退就没人会再给它结论。旧实现里它继续占着线程，
// 同一线程的新消息只能排队，直到 evalTimeoutMs（120 秒）到点被当成超时重排——升级或崩溃后重启的头两分钟就是这样。
import { expect, it, vi } from 'vitest'
import { localTrigger } from '../src/sources/local-trigger.ts'
import { Engine, MemoryRepositories, type Executor, type Policy } from '../src/core/index.ts'

/** 同一份存储上起一个新进程：评估器是新的，上一进程要过的评估它一概不知。 */
function boot(repo: MemoryRepositories) {
  const request = vi.fn()
  const policy: Policy = { version: 'v1', paused: false, evalTimeoutMs: 120_000,
    gate: () => ({ admissible: true, strength: 'explicit', basis: { via: 'followup' } }),
    revalidate: () => true, admitsInferred: () => true }
  const executor: Executor = { start: async () => {}, deliver: async () => {}, stop: async () => {} }
  const engine = new Engine({ repo, policy: () => policy, scope: { scope: () => ({ listened: true as const, observed: true }) },
    assessor: { request }, executor, outbox: { send: () => {}, status: () => undefined, withdraw: () => {} } })
  return { engine, request }
}
const msg = (id: string) => localTrigger({ sessionId: 's-main', messageId: id, text: '帮我整理 inbox 里的三份情报', at: new Date().toISOString() })
const asked = (request: ReturnType<typeof vi.fn>) => (request.mock.calls[0]?.[0] as { triggers: { id: string }[] } | undefined)?.triggers.map(t => t.id)

it('进程重启时评估正在进行：上一进程留下的评估立刻重排，新进程从头评估一次', () => {
  const repo = new MemoryRepositories()
  const first = boot(repo)
  first.engine.receive(msg('m-1'))
  first.engine.evaluateDue()
  expect(asked(first.request)).toEqual(['local:s-main:m-1']) // 评估进行中，进程在这里退出
  const second = boot(repo)
  expect(second.engine.resumeInterruptedEvals()).toBe(1)
  second.engine.evaluateDue()
  expect(second.request).toHaveBeenCalledTimes(1)
  expect(asked(second.request)).toEqual(['local:s-main:m-1'])
})

it('不重排的后果（旧实现）：没到截止时间的旧评估一直占着线程，后来的消息只能排队；重排后两条并成一次评估', () => {
  const repo = new MemoryRepositories()
  const first = boot(repo)
  first.engine.receive(msg('m-1'))
  first.engine.evaluateDue()
  const second = boot(repo)
  second.engine.evaluateDue()
  second.engine.receive(msg('m-2'))
  second.engine.evaluateDue()
  expect(second.request).not.toHaveBeenCalled() // 新消息被旧评估挡住
  expect(second.engine.resumeInterruptedEvals()).toBe(1)
  second.engine.evaluateDue()
  expect(asked(second.request)).toEqual(['local:s-main:m-1', 'local:s-main:m-2'])
})

it('重排不算超时：线程的超时计数清零，之后真超时仍有完整的重试次数', () => {
  const repo = new MemoryRepositories()
  const first = boot(repo)
  first.engine.receive(msg('m-1'))
  first.engine.evaluateDue()
  const thread = repo.threads.active()[0]!
  thread.expired = 2
  repo.threads.save(thread)
  const second = boot(repo)
  expect(second.engine.resumeInterruptedEvals()).toBe(1)
  expect(repo.threads.active()[0]!.expired).toBeUndefined()
  expect(repo.threads.active()[0]!.evaluating).toBeUndefined()
  expect(repo.threads.active()[0]!.pending).toEqual(['local:s-main:m-1'])
})

it('没有进行中的评估：什么都不动，返回 0', () => {
  const repo = new MemoryRepositories()
  const { engine } = boot(repo)
  engine.receive(msg('m-1'))
  expect(engine.resumeInterruptedEvals()).toBe(0)
  expect(repo.threads.active()[0]!.pending).toEqual(['local:s-main:m-1'])
})
