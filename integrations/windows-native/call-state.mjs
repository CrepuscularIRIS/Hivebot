// A fresh DS Bot direct question can request an in-app conversation.
// No transcript, permission, secret or answer is stored in this history.
export const lifetime = 30_000
export const callKey = ({botId,part,ref}) => JSON.stringify([botId,part,ref])
// A question in a voice session is an existing chat card, not a new invitation.
// Neither the ringtone preference nor its timeout changes the card's lifetime.
export function followupId(roster, part, joined, now) {
  const q = roster.questions?.[part]
  if (!roster.ready || roster.readOnly || !q?.id || !q.question || q.id === joined.ref ||
      !Number.isFinite(q.askedAt) || q.askedAt <= joined.since || q.askedAt > now) return null
  return roster.bots?.some(bot => !bot.archived && (bot.sessionId ?? bot.id) === part) ? q.id : null
}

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
  const next = available.find(q => !state.seen?.has(callKey(q)) &&
    !state.history.some(entry=>entry.botId===q.botId && entry.part===q.part && entry.ref===q.ref))
  if (!next) return state
  const pending = {...state, ringing:next}
  return voice ? finish(pending,voice === next.part ? 'inCall' : 'busy') : pending
}

export function finish(state, result) {
  if (!state.ringing) return state
  // A burst of more than 40 live invitations must not requeue an evicted card.
  const seen = new Map(state.seen)
  for (const [id,until] of seen) if (until <= state.ringing.time) seen.delete(id)
  seen.set(callKey(state.ringing),state.ringing.until)
  return {ringing:null, seen, history:[{...state.ringing, result}, ...state.history].slice(0,40)}
}

// A dead device is not silence. Stop the current capture instead of reopening
// a different default microphone when the voice activity timer next fires.
export function watchMicrophone(stream, recorder, onLoss) {
  const tracks = stream.getAudioTracks()
  if (!tracks.length || tracks.some(t => t.readyState === 'ended') || recorder.state === 'inactive')
    throw Object.assign(new Error('Microphone disconnected'), {kind:'disconnected'})
  const events = [[recorder,'error'], [recorder,'stop'], ...tracks.map(track=>[track,'ended'])]
  const release = () => {
    for (const [target,event] of events) target.removeEventListener(event,lost)
  }
  function lost() {
    release()
    onLoss()
  }
  for (const [target,event] of events) target.addEventListener(event,lost)
  return release
}

// Re-check the team setting before handing off WAV bytes. The provider chosen
// at record time is the only one allowed to receive this utterance.
export async function confirmVoiceInput(catalog, provider, refresh, signal) {
  signal?.throwIfAborted()
  const fail = () => { throw Object.assign(new Error('Voice input changed'), {kind:'input-changed'}) }
  const next = await refresh().catch(fail)
  signal?.throwIfAborted()
  if (!next.usable || !provider?.id || provider.id !== next.provider?.id ||
      provider.location !== next.provider.location ||
      ['language','mode','providerId'].some(key=>catalog.selection?.[key] !== next.catalog.selection?.[key])) fail()
  return provider.id
}
