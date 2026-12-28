// A fresh DS Bot direct question can request an in-app conversation.
// No transcript, permission, secret or answer is stored in this history.
export const lifetime = 30_000
export function candidates(roster, enabled, prefs, now) {
  if (!roster.ready || roster.readOnly || !prefs.enabled) return []
  return (roster.bots ?? []).flatMap(bot => {
    const part = bot.sessionId ?? bot.id
    const q = roster.questions?.[part]
    if (bot.archived || prefs.muted[bot.id] || !q?.id || !Number.isFinite(q.askedAt) ||
        !enabled[bot.id] || q.askedAt <= enabled[bot.id] || q.askedAt > now ||
        q.askedAt + lifetime <= now || !q.question) return []
    return [{ botId:bot.id, part, ref:q.id, time:q.askedAt, until:q.askedAt + lifetime }]
  }).sort((a,b)=>a.time-b.time)
}

export function nextCall(state, available, voice, now) {
  const call = state.ringing
  if (call) {
    if (voice === call.part) return finish(state,'opened')
    if (now >= call.until) return finish(state,'missed')
    if (!available.some(q=>q.ref===call.ref && q.part===call.part && q.botId===call.botId)) return finish(state,'closed')
    if (voice) return finish(state,'busy')
    return state
  }
  const next = available.find(q => !state.history.some(entry=>entry.ref===q.ref))
  if (!next) return state
  const pending = {...state, ringing:next}
  return voice ? finish(pending,'busy') : pending
}

export function finish(state, result) {
  if (!state.ringing) return state
  return {ringing:null, history:[{...state.ringing, result}, ...state.history].slice(0,40)}
}
