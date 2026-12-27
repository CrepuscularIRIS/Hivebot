// Project only visible, committed DS-Bot rows. Never carry arguments, output,
// source, reasoning or arbitrary provider errors into the activity disclosure.
const cached = new WeakMap()
const safeErrors = new Set(['FS_NOT_FOUND','FS_PERMISSION_DENIED','INTERRUPTED'])
const safeName = name => typeof name === 'string' && /^[\w.:-]{1,120}$/.test(name) ? name : 'tool'
const elapsed = (a,b) => Number.isFinite(a) && Number.isFinite(b) && b >= a ? b-a : undefined

function callInfo(block,live) {
  const done = block.phase === 'result' || block.kind === 'tool-result'
  const status = !done ? live ? 'running' : 'unknown'
    : block.isError || block.error ? 'error' : 'success'
  const error = block.error?.code
  return {
    name:safeName(block.name), status,
    code:status === 'error' && safeErrors.has(error) ? error : undefined,
    ms:done ? elapsed(block.callTime,block.time) : undefined,
  }
}

function project(group,kit,openTurn,sessionId) {
  const {turn,blocks,tail,files} = group
  const live = !tail && openTurn === turn
  const steps = []
  let errors = 0
  for (const block of blocks) {
    const info = callInfo(block,live)
    if (info.status === 'error') errors++
    const nested = (block.subCalls ?? []).map(child => callInfo(child,live))
    const prev = steps.at(-1)
    // Respect the upstream adjacent-label rule, keeping failures and code
    // dispatches separate. Only the last row is needed to fold a long run.
    const merge = prev && !nested.length && !prev.nested.length &&
      prev.status === 'success' && info.status === 'success'
    const next = kit.appendToolStep(merge ? [prev] : [], info.name)
    if (merge && next.length === 1) {
      prev.count = next[0].count
      prev.ms = prev.ms != null && info.ms != null ? prev.ms + info.ms : undefined
    } else steps.push({...info,...next.at(-1),nested})
  }
  const status = live ? 'running' : !tail ? 'unknown' : tail.aborted ? 'stopped'
    : tail.failed ? 'failed' : group.limited ? 'limited' : 'done'
  const duration = tail && tail.start?.seq !== tail.end?.seq
    ? elapsed(tail.start?.time, tail.end?.time) : undefined
  return {
    kind:'tool-steps', key:JSON.stringify(['tools',sessionId,turn]), turn,
    cardIds:blocks.filter(b => b.name === 'ask_user' || b.name === 'show_view')
      .map(b => b.callId).filter(Boolean),
    steps, files, errors, live, status, count:kit.toolStepCount(steps), duration,
  }
}

// DS-Bot closes the tool turn when it posts a question. The card can
// still require input until the user answers, even across a restart.
export function awaitingAnswer(roster,sessionId,cardIds) {
  if (!cardIds.length) return false
  return [roster.questions?.[sessionId],roster.views?.[sessionId]].some(card =>
    card && (card.callSessionId ?? sessionId) === sessionId && cardIds.includes(card.callId))
}

export function insertSteps(rows,openTurn,sessionId,kit) {
  const prior = cached.get(rows)
  if (prior && prior.openTurn === openTurn && prior.sessionId === sessionId) return prior.result
  const groups = new Map()
  for (const row of rows) {
    if (!Number.isSafeInteger(row.turn)) continue
    const turn = row.turn
    if (row.kind === 'tool' && row.block && row.block.phase !== 'preparing') {
      if (!groups.has(turn)) groups.set(turn,{turn,anchor:row,blocks:[],files:[],ids:new Set()})
      const g = groups.get(turn)
      if (row.block.callId != null && g.ids.has(row.block.callId)) continue
      g.ids.add(row.block.callId)
      g.blocks.push(row.block)
    }
    const group = groups.get(turn)
    if (!group) continue
    if (row.kind === 'turn-tail') group.tail = row.turnInfo
    if (row.kind === 'turn-status' && row.statusKind === 'max-tokens') group.limited = true
    if (row.kind === 'deliverables' && Number.isSafeInteger(row.seq)) {
      for (const file of row.files) {
        const name = file.path.split(/[\\/]/).at(-1)
        if (name && Number.isSafeInteger(file.index)) group.files.push({
          name, path:file.path, seq:row.seq, index:file.index,
        })
      }
    }
  }
  const result = groups.size ? [] : rows
  if (groups.size) for (const row of rows) {
    const group = groups.get(row.turn)
    if (group?.anchor === row && (group.tail || group.turn === openTurn)) result.push(project(group,kit,openTurn,sessionId))
    result.push(row)
  }
  cached.set(rows,{openTurn,sessionId,result})
  return result
}
