import { randomUUID } from 'node:crypto'
import { canRetryRun } from './upstream/page-kit/run-retry.mjs'

const credentials = new Set(['MISSING_CREDENTIAL', 'INVALID_CREDENTIAL', 'AUTH',
  'ACCOUNT_SIGN_IN_REQUIRED', 'ACCOUNT_SIGNED_OUT', 'ACCOUNT_TOKEN_INVALID'])

// Session ids and the acting local profile are resolved by the desktop host.
// A renderer cannot supply the source kind, owner, or safety decision.
export function failureScope(rt, sessionId, origin, partial, tools, code) {
  const group = rt.groupOwners.get(sessionId)
  const seq = group && rt.roomOf(group.roomId)?.seq
  const paused = code === 'TURN_PAUSED_LOOP' || code === 'TURN_PAUSED_SWITCH_LIMIT'
  const retryable = paused || (origin === 'user' && !partial && tools === 0 && code !== 'INPUT_CONTENT_BLOCKED')
  return { id: randomUUID(), owner: rt.selfOf(sessionId), origin, retryable, paused, ...(group ? { roomId: group.roomId, seq } : {}) }
}

export function retryDispatcher(rt) {
  const flights = new Map()
  return async function retry(bot, body) {
    const { sessionId, roomId, runId, blockedAt } = body
    if (!sessionId || typeof sessionId !== 'string' || (roomId !== undefined && typeof roomId !== 'string')) return false
    const failure = bot.failures?.[sessionId]
    const scope = failure?.retryScope
    if (credentials.has(bot.blocked?.code)) return false
    const inbox = Number.isSafeInteger(blockedAt) && blockedAt > 0 && bot.blocked?.at === blockedAt
      && bot.blocked.roomId === roomId && (!bot.blocked.sessionId || bot.blocked.sessionId === sessionId)
    // Retain the native repair path for an interrupted part switch or a
    // blocked opening without a chat turn. It needs its own live inbox stamp.
    if (inbox && !scope) {
      if (roomId === undefined && rt.chatOf(bot.id) !== sessionId) return false
      await rt.resumeBot(bot, { sessionId, roomId })
      return true
    }
    if (!scope || (!inbox && (typeof runId !== 'string' || runId !== scope.id)) || scope.roomId !== roomId) return false
    // Scope to this local bot's session. This desktop has no cloud account.
    const owner = rt.selfOf(sessionId)
    if (!owner || owner !== bot.id || scope.owner !== owner) return false
    const local = rt.chatOf(bot.id)
    if (!scope.paused && !canRetryRun({ status:'failed', trigger:scope.origin,
      userId:scope.owner, retryable:scope.retryable }, owner)) return false
    if (flights.has(scope.id)) return flights.get(scope.id)
    if (scope.receipt) return false

    const current = () => {
      const entry = rt.live?.get(sessionId)
      const latest = rt.latestTurnOf?.(sessionId)
      if (scope.superseded || rt.selfOf(sessionId) !== owner || credentials.has(bot.blocked?.code)
          || rt.readOnly?.() !== undefined || rt.botOf(bot.id) !== bot || bot.failures?.[sessionId] !== failure
          || (latest !== undefined && latest > failure.turn) || entry?.turn !== undefined || entry?.pendingUserInput
          || rt.state.questions?.[sessionId] || rt.state.views?.[sessionId]
          || rt.taskOwners?.has(sessionId) || rt.pastOwners?.has(sessionId)) return false
      if (roomId === undefined) return local === sessionId && rt.chatOf(bot.id) === sessionId
      const room = rt.roomOf(roomId)
      return Number.isSafeInteger(scope.seq) && room?.seq === scope.seq && room.members.includes(bot.id)
        && room.sessions?.[bot.id] === sessionId && !rt.deletingRooms?.has(roomId)
    }
    if (!current()) return false
    const receipt = { runId:randomUUID() }
    const dispatch = async () => {
      // Persist the claim before invoking DSH. Once admission may have happened
      // an ambiguous error must never cause an automatic second delivery.
      scope.receipt = receipt.runId
      try { await rt.save() }
      catch (error) { delete scope.receipt; throw error }
      if (!current()) return false
      let invalidated = false
      const retryGuard = () => {
        if (!current()) invalidated = true
        return !invalidated
      }
      await rt.resumeBot(bot, { sessionId, roomId, retryGuard })
      return invalidated ? false : receipt
    }
    const result = Promise.resolve().then(dispatch)
    flights.set(scope.id, result)
    try { return await result }
    finally { flights.delete(scope.id) }
  }
}
