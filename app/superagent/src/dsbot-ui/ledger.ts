/**
 * DS-Bot desktop UI entry (DS-Bot >= 0.4.7 convention: `dsBot.ui` in package.json).
 *
 * DS-Bot's window is not the DSH Web front end: `dsh.client` (src/client/) is never loaded there.
 * This module is loaded by DS-Bot's own plugin runner, which hands `apply(ctx)` a small context:
 * `ctx.get('react')` → { createElement, useState, useEffect, … } and `ctx.slot(descriptor, Component)`.
 *
 * It registers one sidebar entry (`sidebar.panellist`) and one main panel (`main`, keyed by the entry id).
 * The panel is read-only: it polls the plugin's own management API (`/orchestrator/api/*`) and shows
 * what the ledger recorded. It adds no tools, changes no Chief behaviour, and posts nothing into chats.
 */

export const LEDGER_ID = 'dsh-superagent-ledger'
export const LEDGER_LABEL = 'SuperAgent 记账'

export type Line = { key: string; text: string; at: string }
export type Snapshot = { received: number; lines: Line[]; error?: string }

/** The two management routes the panel reads. Injectable so the panel can be tested without a host. */
export type LedgerApi = {
  overview: () => Promise<{ flow?: { received?: number }; problems?: { kind: string }[] }>
  /** title 是线索的首句；最新一句在 latest.preview（/orchestrator/api/threads 的真实形状）。 */
  threads: () => Promise<{ items?: { key: string; title?: string; source?: string; latest?: { preview?: string; at?: string; actor?: { name?: { zh?: string; en?: string } | string } }; lastAt?: string }[] }>
}

export const httpApi: LedgerApi = {
  overview: async () => {
    const r = await fetch('/orchestrator/api/overview', { headers: { 'x-orchestrator-request': '1' } })
    if (!r.ok) throw new Error('overview ' + r.status)
    return r.json()
  },
  threads: async () => {
    const r = await fetch('/orchestrator/api/threads?filter=all&limit=8', { headers: { 'x-orchestrator-request': '1' } })
    if (!r.ok) throw new Error('threads ' + r.status)
    return r.json()
  },
}

function oneLine(text: string | undefined, max = 80): string {
  return (text || '').replace(/\s+/g, ' ').trim().slice(0, max)
}

function actorName(actor: { name?: { zh?: string; en?: string } | string } | undefined): string {
  if (!actor) return ''
  return typeof actor.name === 'string' ? actor.name : (actor.name?.zh || actor.name?.en || '')
}

/** One line per recorded thread: who said the newest thing, then a preview of it. The API lists newest threads first. */
export function toSnapshot(overview: Awaited<ReturnType<LedgerApi['overview']>>, threads: Awaited<ReturnType<LedgerApi['threads']>>): Snapshot {
  const lines = (threads.items || []).map(item => ({
    key: item.key,
    text: [oneLine(actorName(item.latest?.actor), 24), oneLine(item.latest?.preview, 90)].filter(Boolean).join('：'),
    at: item.lastAt || item.latest?.at || '',
  })).filter(line => line.text)
  return { received: overview.flow?.received ?? 0, lines }
}

function fmt(n: unknown): string { return typeof n === 'number' ? String(n) : '—' }

type ReactLike = { createElement: (...args: any[]) => any; useState: <T,>(init: T | null) => [T | null, (next: T) => void]; useEffect: (fn: () => () => void, deps: readonly unknown[]) => unknown }
export function LedgerPanel(React: ReactLike, api: LedgerApi = httpApi) {
  // 观感对齐 DS-Bot 自己的页面（实测计算值：正文 14px/24px、次要文字 60% 不透明度、卡片圆角 12px、内边距 14px、
  // 分隔线 rgba(0,0,0,.08)、强调色 #4f6ef7）。不引样式表：DS-Bot 的插件面板是和主界面同一个文档，内联样式跟着主题走。
  const GREY = 'rgba(20,20,20,.62)'
  const LINE = 'rgba(20,20,20,.09)'
  const CARD = 'rgba(20,20,20,.035)'
  return function Panel() {
    const [snap, setSnap] = React.useState<Snapshot>(null)
    React.useEffect(() => {
      let alive = true
      let last: Snapshot = { received: 0, lines: [] }   // 读失败时保留上一次的读数，只换错误一行
      const run = async () => {
        try {
          const [o, t] = await Promise.all([api.overview(), api.threads()])
          last = toSnapshot(o, t)
          if (alive) setSnap(last)
        } catch (e) {
          if (alive) setSnap({ ...last, error: String(e) })
        }
      }
      run()
      const timer = setInterval(run, 4000)
      return () => { alive = false; clearInterval(timer) }
    }, [])
    const h = React.createElement
    const time = (iso: string) => { const d = new Date(iso); return iso && !Number.isNaN(d.getTime()) ? d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '' }
    // li 自己压掉 ::marker（ul 上的 list-style 在这个文档里压不住），grid 让文字列可收缩、时刻列不换行
    const row = (line: Line, i: number) => h('li', { key: line.key + i, style: { display: 'grid', gridTemplateColumns: 'minmax(0,1fr) auto', gap: '10px', padding: '11px 0', borderTop: i ? ('1px solid ' + LINE) : 'none', listStyle: 'none' } },
      h('span', { style: { minWidth: 0, overflowWrap: 'anywhere' } }, line.text),
      h('span', { style: { color: GREY, fontSize: '13px', whiteSpace: 'nowrap' } }, time(line.at)))
    return h('div', { className: 'sa-ledger', style: { height: '100%', overflow: 'auto', color: 'inherit' } },
      h('div', { style: { padding: '8px 8px 24px' } },
        h('h3', { style: { margin: '0 0 4px', fontSize: '18px', fontWeight: 700, letterSpacing: '-0.01em' } }, LEDGER_LABEL),
        h('p', { style: { margin: '0 0 18px', fontSize: '14px', lineHeight: '24px', color: GREY } }, '它记下有人提了什么；不替 Chief 派活，也不往对话里插话。'),
        // 一张卡片：24 小时内记下的条数
        h('div', { style: { display: 'flex', alignItems: 'baseline', gap: '10px', padding: '14px 16px', borderRadius: '12px', background: CARD, marginBottom: '22px' } },
          h('span', { style: { fontSize: '26px', fontWeight: 700, lineHeight: '32px' } }, snap ? fmt(snap.received) : '…'),
          h('span', { style: { fontSize: '14px', color: GREY } }, '24 小时内记下的条数')),
        h('div', { style: { fontSize: '14px', fontWeight: 600, margin: '0 0 2px' } }, '最近记下的'),
        snap?.error ? h('p', { style: { color: '#b42318', fontSize: '14px', margin: '6px 0' } }, '读取失败：' + snap.error) : null,
        snap && snap.lines.length === 0 && !snap.error ? h('p', { style: { color: GREY, fontSize: '14px', margin: '10px 0' } }, '还没有记下任何对话。') : null,
        h('ul', { style: { listStyle: 'none', margin: 0, padding: 0 } }, (snap?.lines ?? []).map(row)),
      ),
    )
  }
}

export function apply(ctx: { get: (name: string) => unknown; slot: (descriptor: Record<string, unknown>, component: unknown) => unknown }) {
  const React = ctx.get('react') as any
  ctx.slot({ name: 'sidebar.panellist', id: LEDGER_ID, order: 10, label: LEDGER_LABEL }, function Icon({ size, active }: { size: number; active?: boolean }) {
    return React.createElement('svg', { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: active ? '#4f6ef7' : 'currentColor', strokeWidth: 1.8, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true },
      React.createElement('path', { d: 'M6 3.5h9l3.5 1.75v2.5L15 9.5H6a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1z' }),
      React.createElement('path', { d: 'M10 9.5v10.25a1.75 1.75 0 0 0 3.5 0V9.5' }),
      React.createElement('path', { d: 'M10 15.5h3.5' }))
  })
  ctx.slot({ name: 'main', key: LEDGER_ID }, LedgerPanel(React))
}