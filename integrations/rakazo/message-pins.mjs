// DS-Bot message anchors identify events within a session, not across parts.
export const LIMIT = 20
export const same = (a,b) => a.sessionId === b.sessionId && a.role === b.role && a.messageId === b.messageId
export const valid = (p,room) => typeof p?.sessionId === 'string' && !!p.sessionId
  && ['prompt','response'].includes(p.role)
  && typeof p.messageId === 'string'
  && (room && p.role === 'response' ? /^line:[1-9]\d*$/ : /^event:(?:0|[1-9]\d*)$/).test(p.messageId)
  && Number.isSafeInteger(Number(p.messageId.split(':')[1]))

export function update(pins, request, now) {
  const {sessionId, role, messageId, pinned} = request
  if (pins.some(p=>same(p,request)) === pinned) return pins
  if (!pinned) return pins.filter(p=>!same(p,request))
  if (pins.length >= LIMIT) throw Error('Unpin a message before adding another.')
  // Explicit allowlist. Never persist message text or attachment paths here.
  return [{sessionId, role, messageId, at:now}, ...pins].sort((a,b)=>
    b.at-a.at || Number(b.messageId.split(':')[1])-Number(a.messageId.split(':')[1]))
}
