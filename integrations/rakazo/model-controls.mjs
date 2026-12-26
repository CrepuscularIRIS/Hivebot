// Commands are opt-in desktop bindings. No global key listener or fallback Bot.
const controls = new Map()
export function registerModelControl(sessionId, handle) {
  controls.set(sessionId, handle)
  return () => { if (controls.get(sessionId) === handle) controls.delete(sessionId) }
}
export function triggerModelControl(sessionId, action) {
  return controls.get(sessionId)?.(action)
}

export function nextEffort(stops, current, defaultEffort) {
  const levels = stops.map(stop => stop.effort)
  if (levels.length < 2) return undefined
  const active = levels.includes(current) ? current : defaultEffort
  const next = levels[(levels.indexOf(active) + 1) % levels.length]
  return next === defaultEffort ? null : next ?? null
}
