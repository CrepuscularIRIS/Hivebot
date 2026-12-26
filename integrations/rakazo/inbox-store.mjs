import { chatState, createInbox, nextWake, shelfId } from './shelf.mjs'

const subscribers = new Set()
let current = {records:{}, now:Date.now(), problem:false, choosing:null}
let alarm
export const snapshot = () => current
export const localInbox = () => Boolean(globalThis.dsBotApp?.localDesk)

function tick() {
  clearTimeout(alarm)
  const now = Date.now()
  current = {...current, now}
  const next = nextWake(current.records, now)
  if (next && subscribers.size) alarm = setTimeout(tick, Math.min(next - now, 2147483647))
  for (const listener of subscribers) listener()
}

export const change = createInbox(req => globalThis.dsBotApp.localDesk(req), (records, problem) => {
  current = {...current, records, problem}
  tick()
})
export const reload = () => { if (localInbox()) void change() }

export function subscribe(listener) {
  if (!localInbox()) return () => {}
  subscribers.add(listener)
  if (subscribers.size === 1) {
    window.addEventListener('focus', reload)
    document.addEventListener('visibilitychange', reload)
    reload()
  }
  return () => {
    subscribers.delete(listener)
    if (!subscribers.size) {
      clearTimeout(alarm)
      window.removeEventListener('focus', reload)
      document.removeEventListener('visibilitychange', reload)
    }
  }
}

export function choose(choosing) {
  current = {...current, choosing}
  for (const listener of subscribers) listener()
}

export function stateOf(roster, kind, id, snap = current) {
  return chatState(roster, kind, id, snap.records, snap.now)
}

export function listable(roster, entry, snap = current) {
  const {kind, item} = entry
  const state = stateOf(roster, kind, item.id, snap)
  if (state === 'archived') {
    // A local archive does not deactivate a bot. Keep outstanding requests reachable.
    return (roster.inbox?.items ?? []).some(row => kind === 'room'
      ? row.roomId === item.id : !row.roomId && row.botId === item.id)
  }
  return state !== 'snoozed'
}

export function opened(roster, id) {
  if (!localInbox() || roster.readOnly) return
  const kind = roster.roomsById?.[id] ? 'room' : 'bot'
  const key = kind + ':' + id
  if (stateOf(roster, kind, id) === 'woke') void change(key, 'ack', current.records[key])
}

export function partition(all, roster, snap) {
  const snoozed = [], archived = [], order = []
  for (const entry of all) {
    const state = stateOf(roster, entry.kind, entry.item.id, snap)
    if (state === 'snoozed') snoozed.push(entry)
    if (listable(roster, entry, snap)) order.push(entry)
    else if (state === 'archived') archived.push(entry)
  }
  const time = entry => snap.records[shelfId(entry)]
  snoozed.sort((a,b) => time(a) - time(b))
  return {snoozed, archived, order}
}
