import { createElement as h, useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { language, t } from './i18n.js'
import { retainNotice } from './notice-policy.mjs'

const label = (en, zh) => language().startsWith('zh') ? zh : en

// Keep the native banner or one in-window fallback, never both for a single event.
export function useNotices(actionsRef) {
  const live = useRef(new Map())
  const [items, setItems] = useState([])
  const drop = id => {
    if (!live.current.delete(id)) return
    setItems(list => list.filter(item => item.sessionId !== id))
    globalThis.dsBotApp?.dismissHiveNotice?.(id)
  }
  const reconcile = (rows, prefs, snoozed, viewing, focused) => {
    if (!live.current.size) return
    const byId = new Map(rows.map(row => [row.id, row]))
    for (const [id, notice] of live.current) {
      const row = byId.get(id)
      if (!retainNotice(row, notice.kind, prefs, row && snoozed(row), viewing, focused)) drop(id)
    }
  }
  const show = async (notice, focused) => {
    const id = notice.sessionId
    drop(id)
    live.current.set(id, notice)
    if (!focused) {
      try { if (await globalThis.dsBotApp?.notify?.(notice)) return } catch {}
    }
    if (live.current.get(id) === notice) setItems(list => [...list, notice].slice(-3))
  }
  useEffect(() => () => {
    for (const id of live.current.keys()) globalThis.dsBotApp?.dismissHiveNotice?.(id)
    live.current.clear()
  }, [])
  const open = id => {
    drop(id)
    const actions = actionsRef.current
    actions?.closeSettings?.()
    actions?.closeMemory?.()
    actions?.openSession?.(id)
  }
  return { reconcile, show, view: !items.length ? null : createPortal(
    h('div', { className: 'hv-notices', 'aria-live': 'polite' },
      items.map(item => h(Banner, { key: item.sessionId, item, open, drop }))), document.body) }
}

function Banner({ item, open, drop }) {
  const [held, setHeld] = useState(false)
  const latest = useRef(drop)
  latest.current = drop
  useEffect(() => {
    if (held) return
    let timer
    const start = () => {
      clearTimeout(timer)
      if (!document.hidden) timer = setTimeout(() => latest.current(item.sessionId), 8500)
    }
    start()
    document.addEventListener('visibilitychange', start)
    return () => {
      document.removeEventListener('visibilitychange', start)
      clearTimeout(timer)
    }
  }, [item, held])
  return h('div', { className: 'hv-notice', onMouseEnter: () => setHeld(true), onMouseLeave: () => setHeld(false),
    onFocus: () => setHeld(true), onBlur: () => setHeld(false) },
    h('button', { type: 'button', onClick: () => open(item.sessionId) },
      h('strong', null, item.title), h('span', null, item.body)),
    h('button', { type: 'button', 'aria-label': t('Close'), onClick: () => drop(item.sessionId) }, '×'))
}

export function NoticeTest({ enabled }) {
  const [state, setState] = useState('')
  const shell = globalThis.dsBotApp
  if (!shell?.notify) return null
  const test = async () => {
    setState('busy')
    try {
      const ok = await shell.notify({ title: 'Hivebot', body: label('Test notification', '这是一条测试通知') })
      setState(ok ? 'sent' : 'error')
    } catch { setState('error') }
  }
  return h('div', { className: 'bt-set-row' },
    h('div', { className: 'bt-set-copy' },
      h('span', null, label('Desktop alerts', '桌面提醒')),
      h('span', { className: 'bt-set-hint', role: 'status' }, !enabled ? label('Notifications off', '通知已关闭')
        : state === 'error' ? label('System unavailable. In-app reminders still work.', '系统通知不可用，仍可在窗口内查看提醒。')
        : state === 'sent' ? label('Requested. Verify the banner in your system.', '已请求系统通知，请核对桌面是否出现横幅。')
        : label('Snooze keeps requests for your input. Mute silences both.', '稍后提醒仍会提示待确认事项。静音会关闭两类提醒。'))),
    h('div', { className: 'bt-set-control' },
      h('button', { className: 'bt-soft bt-soft-sm', disabled: !enabled || state === 'busy', type: 'button', onClick: test },
        label('Test notification', '测试通知'))))
}
