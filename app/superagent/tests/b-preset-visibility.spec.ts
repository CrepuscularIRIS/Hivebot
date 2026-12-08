import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { INTERNAL_PRESETS, PresetVisibility, hideInternalPresets } from '../src/app/preset-visibility.ts'

const ORIGINAL = Symbol.for('cordis.original')
const rows = () => [{ id: 'standard', order: 1 }, { id: 'dsh-superagent-worker', order: 90 }, { id: 'mine' }, { id: 'dsh-superagent-router', order: 91 }]

function registry() {
  class Registry { list = async function (this: unknown) { return rows() } }
  return new Registry()
}

describe('internal presets stay out of the preset pickers (walkthrough N04)', () => {
  it('lists every other preset, in order, and keeps the caller as this', async () => {
    const seen: unknown[] = []
    const target = { list: async function (this: unknown) { seen.push(this); return rows() } }
    expect(hideInternalPresets(target)).toBe('hidden')
    expect(await target.list()).toEqual([{ id: 'standard', order: 1 }, { id: 'mine' }])
    expect(seen).toEqual([target])
  })
  it('resolves a session by id after hiding (the picker filter touches list only)', async () => {
    const target = registry() as { list: () => Promise<unknown>; resolve: (id: string) => string }
    target.resolve = (id) => 'resolved:' + id
    hideInternalPresets(target)
    expect(target.resolve(String(INTERNAL_PRESETS[0]))).toBe('resolved:' + INTERNAL_PRESETS[0])
  })

  it('wraps once however often it is applied', async () => {
    const target = registry()
    expect(hideInternalPresets(target)).toBe('hidden')
    expect(hideInternalPresets(target)).toBe('already')
    expect(hideInternalPresets(target)).toBe('already')
    expect((await target.list()).map((row) => row.id)).toEqual(['standard', 'mine'])
  })

  it('patches the registry behind a cordis traceable proxy, not the proxy', () => {
    const raw = registry()
    const proxy = new Proxy({ [ORIGINAL]: raw }, { get: (t, p) => (p === 'list' ? (raw as unknown as Record<string, unknown>)[p] : Reflect.get(t, p)) })
    expect(hideInternalPresets(proxy)).toBe('hidden')
    expect(Object.hasOwn(raw, 'list')).toBe(true)
    expect(hideInternalPresets(raw)).toBe('already')
  })

  it('reports a registry it cannot filter and leaves it alone', () => {
    const bare = {}
    expect(hideInternalPresets(bare)).toBe('unavailable')
    expect(bare).toEqual({})
    const frozen = Object.freeze(registry())
    expect(hideInternalPresets(frozen)).toBe('unavailable')
  })

  it('passes a non-list answer through untouched', async () => {
    const target = { list: async () => ({ presets: rows() }) }
    expect(hideInternalPresets(target)).toBe('hidden')
    expect(await target.list()).toEqual({ presets: rows() })
  })

  it('hides exactly the ids it is given', async () => {
    const target = registry()
    hideInternalPresets(target, ['mine'])
    expect((await target.list()).map((row) => row.id)).toEqual(['standard', 'dsh-superagent-worker', 'dsh-superagent-router'])
  })
})

describe('PresetVisibility readout for /orchestrator/api/state', () => {
  it('leaked is what a picker would still see', async () => {
    const target = registry()
    const visibility = new PresetVisibility(() => target)
    expect(visibility.apply()).toBe('hidden')
    expect(await visibility.check()).toEqual([])
    expect(visibility.leaked).toEqual([])
  })

  it('names the internal presets while the registry cannot be filtered', async () => {
    const visibility = new PresetVisibility(() => ({}))
    expect(visibility.apply()).toBe('unavailable')
    expect(await visibility.check()).toEqual([...INTERNAL_PRESETS])
  })

  it('a preset the bundle adds without listing it here is still listed for people', async () => {
    const declared = [...readFileSync(new URL('../cordis.patch.yml', import.meta.url), 'utf8').matchAll(/name: '@deepseek-ai\/dsh-agent-preset'\s*\n\s*config:\s*\n\s*id:\s*(\S+)/g)].map((m) => m[1])
    expect(declared.sort()).toEqual([...INTERNAL_PRESETS].sort())
  })
})
