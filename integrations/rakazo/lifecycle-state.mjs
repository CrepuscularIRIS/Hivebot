let current = null
const subscribers = new Set()
export const snapshot = () => current
export function subscribe(fn) {
  subscribers.add(fn)
  return () => subscribers.delete(fn)
}
export function openLifecycle(id, intent, kind='bot') {
  current = id ? {id, intent, kind} : null
  for (const fn of subscribers) fn()
}
