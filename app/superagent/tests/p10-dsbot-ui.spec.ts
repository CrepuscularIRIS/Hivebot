import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { toSnapshot, apply, LedgerPanel, LEDGER_ID, LEDGER_LABEL } from '../src/dsbot-ui/ledger.ts'

describe('DS-Bot 桌面入口（dsBot.ui）：插件在 DS-Bot 0.4.7 的界面里看得见', () => {
  it('package.json 声明了 dsBot.ui，入口是构建出来的 lib/dsbot-ui.js', () => {
    const pkg = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8'))
    expect(pkg.dsBot?.ui).toMatchObject({ entry: 'lib/dsbot-ui.js', name: LEDGER_LABEL })
    expect(pkg.exports['./dsbot-ui']).toBe('./lib/dsbot-ui.js')
    expect(pkg.files).toContain('lib')
  })

  it('apply 往侧栏登记一个条目、往主面板登记一个同 key 的面板', () => {
    const slots: { descriptor: Record<string, unknown>; component: unknown }[] = []
    const React = { createElement: (...a: unknown[]) => ({ tag: a[0] }), useState: () => [null, () => {}], useEffect: () => {} }
    apply({ get: (name) => (name === 'react' ? React : undefined), slot: (d, c) => slots.push({ descriptor: d, component: c }) })
    const entry = slots.find(s => s.descriptor.name === 'sidebar.panellist')
    const panel = slots.find(s => s.descriptor.name === 'main')
    expect(entry?.descriptor).toMatchObject({ id: LEDGER_ID, label: LEDGER_LABEL })
    expect(panel?.descriptor).toMatchObject({ key: LEDGER_ID })
    expect(typeof entry?.component).toBe('function')
    expect(typeof panel?.component).toBe('function')
  })

  it('把接口读数整理成面板要的快照：条数、每条一行', () => {
    const snap = toSnapshot(
      { flow: { received: 7 } },
      { items: [
        // title 是线索的首句；最新一句在 latest.preview，说话的人在 latest.actor.name（接口的真实形状）
        { key: 'a', title: '第一句话', latest: { preview: '  帮我\n建一个文件 ', at: '2026-12-09T10:05:00Z', actor: { name: { zh: '本地主人', en: 'Local Owner' } } }, lastAt: '2026-12-09T10:05:00Z' },
        { key: 'b', title: '', latest: {} },
        { key: 'c', title: 'x', latest: { preview: '记录验收结果', actor: { name: 'Local Owner' } } },
      ] },
    )
    expect(snap.received).toBe(7)
    // 一行 = 谁说的：最新一句的预览（不是线索首句）；没有内容的线索不列；内容里的换行、首尾空白压成一个空格；没有 lastAt 就留空
    expect(snap.lines).toEqual([
      { key: 'a', text: '本地主人：帮我 建一个文件', at: '2026-12-09T10:05:00Z' },
      { key: 'c', text: 'Local Owner：记录验收结果', at: '' },
    ])
  })

  it('面板自己取数、定时刷新、卸载时停掉', async () => {
    let calls = 0
    const api = {
      overview: async () => ({ flow: { received: ++calls } }),
      threads: async () => ({ items: [] }),
    }
    const state: unknown[] = []
    const React = {
      createElement: (...a: unknown[]) => ({ tag: a[0], props: a[1] }),
      useState: <T,>(): [T | null, (next: T) => void] => [state[state.length - 1] as T | null, (v: T) => { state.push(v) }],
      useEffect: (fn: () => () => void) => { cleanup = fn() },
    }
    let cleanup: () => void = () => {}
    const Panel = LedgerPanel(React, api)
    const out = Panel()
    await new Promise(r => setTimeout(r, 10))
    expect(calls).toBe(1)
    expect(state[state.length - 1]).toMatchObject({ received: 1, lines: [] })
    expect(out.props.className).toBe('sa-ledger')
    expect(cleanup).toBeTypeOf('function')
    cleanup()
  })
})