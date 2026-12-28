"""Scope desktop recovery to one recorded DS-Bot turn."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'run-retry.mjs', host)
    shutil.copy(HERE / 'failure-notice.js', client)
    change(host / 'turns.js',
           ("import { createHash, randomUUID }", """import { failureScope } from './run-retry.mjs'
import { createHash, randomUUID }"""),
           ('const rememberFailure = (id, turn, failure, session) =>',
            'const rememberFailure = (id, turn, failure, session, retryScope) =>'),
           ('failures[id] = { turn, ...failure, message, consecutive,',
            'failures[id] = { turn, ...failure, message, retryScope, consecutive,'),
           ('        entry.userInput = entry.pendingUserInput === true',
            """        entry.retryOrigin = entry.pendingUserInput === true ? 'user' : undefined
        entry.userInput = entry.pendingUserInput === true"""),
           ("        const isHumanUserInput = source?.kind === 'user'", """        if (entry.turn !== undefined && !bare(source)) {
          if (source?.kind === 'user') entry.retryOrigin = 'user'
          else if (source?.kind === 'schedule') entry.retryOrigin = 'routine'
          else if (source?.kind === SOURCE_KIND && (source.role === 'continue' ||
                   (source.role === 'room' && source.userOriginated === true))) entry.retryOrigin = 'user'
        }
        const isHumanUserInput = source?.kind === 'user'"""),
           ('        const hadUserMessage = entry.hadUserMessage === true',
            """        const retryOrigin = entry.retryOrigin
        const hadUserMessage = entry.hadUserMessage === true"""),
           ('if (watched) rememberFailure(id, turn, failure, session)',
            """if (watched) rememberFailure(id, turn, failure, session,
            { ...failureScope(rt, id, retryOrigin, wroteText, toolCount, failure.code), model: rt.botOf(rt.selfOf(id))?.model })"""),
           ('async function resumeBot(bot, { sessionId, roomId } = {})',
            'async function resumeBot(bot, { sessionId, roomId, retryGuard } = {})'),
           ('      const checkLiveGroupMember = (expectedSession) => {', """      const checkLiveGroupMember = (expectedSession) => {
        if (retryGuard?.() === false) return undefined"""),
           ('          await rt.retryRoomMember(liveRoom, liveBot, memberSession)\n        }',
            '          await rt.retryRoomMember(liveRoom, liveBot, memberSession, retryGuard)\n        }'),
           ('      await rt.retryRoomMember(liveRoom, liveBot, memberSession)\n      return',
            '      await rt.retryRoomMember(liveRoom, liveBot, memberSession, retryGuard)\n      return'),
           ('    if (await rt.releaseKickoff(bot)) return', """    if (retryGuard?.() === false) return
    if (await rt.releaseKickoff(bot)) return
    if (retryGuard?.() === false) return"""),
           ("      role: 'continue',\n      text,", "      role: 'continue',\n      shouldEnqueue: retryGuard,\n      text,"))
    change(host / 'groups.js',
           ('async function retryRoomMember(room, member, sessionId)',
            'async function retryRoomMember(room, member, sessionId, retryGuard)'),
           ('        shouldEnqueue: canRetry,', '        shouldEnqueue: () => retryGuard?.() !== false && canRetry(),'))
    change(host / 'channel.js',
           ('export function install(rt) {', """import { retryDispatcher } from './run-retry.mjs'
export function install(rt) {
  const retryReply = retryDispatcher(rt)"""),
           ("          await rt.resumeBot(bot, {", """          if (process.env.DS_BOT_APP === '1') {
            if (remote || meta?.validatePageAsk) return fail('Desktop only', 'bot/refused')
            const receipt = await retryReply(bot, body)
            return receipt ? ok(receipt) : fail('This reply can no longer be retried.', 'bot/stale')
          }
          await rt.resumeBot(bot, {"""),
           ("      rt.noteSendPrompted?.(sessionId, promptRequestId)", """      // Invalidate immediately on input admission, even before the next
      // turn/start reaches the failure card.
      const prior = rt.botOf?.(rt.selfOf?.(sessionId) ?? sessionId)?.failures?.[sessionId]?.retryScope
      if (prior) prior.superseded = true
      rt.noteSendPrompted?.(sessionId, promptRequestId)"""))
    change(client / 'team-core/actions.js',
           ("return after(call('resume', { botId,", "return after(call('resume', { botId, runId: target?.runId, blockedAt: target?.blockedAt,"))
    change(client / 'inbox.js',
           ('actions.resume(item.botId, { sessionId: item.sessionId, roomId: item.roomId })',
            'actions.resume(item.botId, { sessionId: item.sessionId, roomId: item.roomId, blockedAt: item.at })'))
    patch_card(client / 'turn-error.js', change)


def patch_card(path, change):
    change(path,
           ("import { currentPart, isHiddenTurn }", """import { useFailureNotice, retryAllowed, connectionHint, gatewayFailure } from './failure-notice.js'
import { currentPart, isHiddenTurn }"""),
           ("  const text = failureText(data.code,",
            """  const gateway = gatewayFailure(data.code, status)
  const text = gateway ?? failureText(data.code,"""),
           ("  const extractedReason = shouldShowProviderReason(",
            "  const extractedReason = !gateway && shouldShowProviderReason("),
           ("  if (!isAuthLikeFailure(data.code, status) && data.message)",
            "  if (!gatewayFailure(data.code, status) && !isAuthLikeFailure(data.code, status) && data.message)"),
           ("  const reason = failureLabelWithStatus(reply.code, reply.status, reply.text)",
            """  const gateway = gatewayFailure(reply.code, reply.status)
  const reason = gateway ?? failureLabelWithStatus(reply.code, reply.status, reply.text)"""),
           ("  const extracted = shouldShowProviderReason(reply.code,",
            "  const extracted = !gateway && shouldShowProviderReason(reply.code,"),
           ("isAuthLikeFailure(reply.code, reply.status) ? '' : reply.text",
            "gateway || isAuthLikeFailure(reply.code, reply.status) ? '' : reply.text"),
           ("  const provider = blocked?.provider ?? host?.provider ?? providerOf(bot, roster)",
            "  const provider = blocked?.provider ?? (host?.turn === failRow.turn ? host?.provider : undefined) ?? providerOf(bot, roster)"),
           ("  const reason = extractedReason !== '' && extractedReason !== text ? extractedReason : ''",
            "  const reason = globalThis.dsBotApp?.localDesk ? '' : extractedReason !== '' && extractedReason !== text ? extractedReason : ''"),
           ("  if (!current) return settled()", """  const scope = host?.turn === failRow.turn ? host?.retryScope : undefined
  const notice = useFailureNotice(scope, current)
  if (!current || scope?.superseded) return settled()
  if (notice.compact) return notice.expand(text)"""),
           ("const retrying = !asked &&", "const retrying = retryAllowed(scope, data.code, bot.model) && !asked &&"),
           ("actions.resume(bot.id, { sessionId, roomId: groupOwner?.roomId })",
            "actions.resume(bot.id, { sessionId, roomId: groupOwner?.roomId, runId: scope?.id })"),
           ("  if (!row.some(Boolean)) return settled()", "  if (!row.some(Boolean) && !notice.hint) return settled()"),
           ("  return h('div', { className: 'bt-fail', role: 'status' },",
            "  return h('div', { ref: notice.ref, className: 'bt-fail', role: 'status' },"),
           ("    repeatedCleanPart ? h('div',", """    notice.dismiss,
    notice.hint,
    scope && retrying && !paused ? connectionHint(data.code, status) : null,
    repeatedCleanPart ? h('div',"""),
           (".bt-fail-head{display:flex;", """.bt-fail:has(.bt-run-dismiss){position:relative;padding-right:40px;animation:bt-veil-in .15s ease-out}
.bt-fail>.bt-run-dismiss{position:absolute;top:6px;right:6px;width:26px;height:26px}
.bt-run-expand{display:inline-flex;align-items:center;gap:5px;max-width:100%;height:auto;white-space:normal;overflow-wrap:anywhere;text-align:left}
.bt-run-expand svg{flex:none}
@media (prefers-reduced-motion:reduce){.bt-fail:has(.bt-run-dismiss){animation:none}}
.bt-fail-head{display:flex;"""))
