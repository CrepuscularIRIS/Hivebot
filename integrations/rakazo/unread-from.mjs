// DS reads boolean marks. Keep those usable on rollback, and commit an exact
// origin alongside the boolean in the same profile-local sharedMap write.
const slot = id => 'hive:unread-from:' + id
export function origin(marks,id) {
  return marks?.[id] === true ? marks[slot(id)] : undefined
}

export function writeMark(marks,id,enabled,anchor,token) {
  const next = {...marks}
  delete next[slot(id)]
  if (!enabled) delete next[id]
  else {
    next[id] = true
    if (anchor) {
      const {sessionId,role,messageId} = anchor
      next[slot(id)] = {sessionId,role,messageId,token}
    }
  }
  return next
}

// A delayed render must never dismiss a newer mark, even one at the same row.
export function acknowledge(marks,id,token) {
  if (!token || origin(marks,id)?.token !== token) return marks
  return writeMark(marks,id,false)
}

function match(row,from,sessionId) {
  if ((row.sessionId ?? sessionId) !== from.sessionId) return false
  if (from.role === 'prompt') return row.kind === 'user' && 'event:'+row.seq === from.messageId
  if (row.kind === 'post') return row.messageId === from.messageId || row.messageIds?.includes(from.messageId)
  return (row.kind === 'assistant' || row.kind === 'bot') && 'event:'+row.seq === from.messageId
}

function incoming(row) {
  if (row.kind === 'post' || row.kind === 'bot') return true
  return row.kind === 'assistant' && !row.streaming && !!(row.texts?.length || row.images?.length)
}

// First visible incoming message at/after the mark. A prompt is a valid
// place to resume, but never itself gets the New divider. Don't guess by time.
export function boundary(rows,sessionId,visit,older=false) {
  const from = visit?.from
  if (!from) return null
  const index = rows.findIndex(r=>match(r,from,sessionId))
  if (index < 0) return null
  const sent = rows.some(r=>r.kind==='user' && r.time>visit.entered && Number.isSafeInteger(r.seq))
  const target = sent ? -1 : rows.findIndex((r,i)=>i>=index && incoming(r))
  const prior = older || rows.some((r,i)=>i<target && (r.kind==='user' || incoming(r)))
  return {divider:prior && target>=0 ? rows[target] : null, token:from.token}
}
