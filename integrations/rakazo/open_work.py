"""Native Bot settings, user-controlled direct chat context and scoped tools."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'open-work.mjs', host)
    shutil.copy(HERE / 'open-work.js', client)
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'open-work.css').read_text())
    change(host / 'store.js', ('hiveInstructions: {}, hiveResume:', 'hiveOpenWork: {}, hiveInstructions: {}, hiveResume:'))
    change(host / 'roster.js',
           ('      delete state.hiveResume?.[id]\n      state.mainBotIds',
            '      delete state.hiveResume?.[id]\n      delete state.hiveOpenWork?.[id]\n      state.mainBotIds'),
           ('        delete state.hiveResume?.[id]\n        rt.forgetBotRequests',
            '        delete state.hiveResume?.[id]\n        delete state.hiveOpenWork?.[id]\n        rt.forgetBotRequests'),
           ('    if (flag === true) bot.private = true', """    if (flag !== undefined && flag !== (bot.private === true) && state.hiveOpenWork?.[id]) {
      state.hiveOpenWork[id] = { ...state.hiveOpenWork[id], enabled:false, revision:workRevision() }
    }
    if (flag === true) bot.private = true"""),
           ('export function install(rt) {', """import { randomUUID as workRevision } from 'node:crypto'
export function install(rt) {"""))
    change(host / 'channel.js',
           ("'ticket-edit', 'artifact-library',", "'ticket-edit', 'open-work', 'artifact-library',"),
           ('export function install(rt) {', """import { openWork } from './open-work.mjs'
export function install(rt) {"""),
           ('              ownerComposer: meta?.ownerComposer === true,', """              ownerComposer: meta?.ownerComposer === true,
              workInput: allowPins && !remote && !meta?.validatePageAsk,"""),
           ('  async function sendUser({ helperParent,', '  async function sendUser({ workInput, helperParent,'),
           ('  const ownerPrompts = new Map()', """  // The first prompt is assembled before the user/message event sets
  // entry.userInput. Track only desktop requests, separately from card ownership.
  const workInputs = new Map()
  rt.hasWorkInput = id => (workInputs.get(id)?.until ?? 0) > Date.now()
  const forgetWorkInput = (id,key) => {
    if (workInputs.get(id)?.key === key) workInputs.delete(id)
  }
  rt.onSessionReleased?.(id => workInputs.delete(id))
  const ownerPrompts = new Map()"""),
           ('  const forgetOwnerPrompt = (sid, requestId) => {', """  const forgetOwnerPrompt = (sid, requestId) => {
    forgetWorkInput(sid, requestId)"""),
           ('          beforePrompt?.()\n          const timeZone = validPromptTimeZone(providedTimeZone)', """          beforePrompt?.()
          if (workInput && !hiddenPeerTurn && ownerBotId && state.hiveOpenWork?.[ownerBotId]?.enabled)
            workInputs.set(sessionId,{key:promptRequestId,until:Date.now()+120000})
          const timeZone = validPromptTimeZone(providedTimeZone)"""),
           ('      if (registerOwner && !accepted) forgetOwnerPrompt(sessionId, promptRequestId)', """      if (workInput && !accepted) forgetWorkInput(sessionId,promptRequestId)
      if (registerOwner && !accepted) forgetOwnerPrompt(sessionId, promptRequestId)"""),
           ("        case 'artifact-library':", """        case 'open-work':
          if (!allowPins || remote || meta?.validatePageAsk) return fail('Desktop only', 'bot/refused')
          await rt.load()
          return ok(await openWork(rt,body))
        case 'artifact-library':"""))
    change(host / 'tools.js',
           ('export function install(rt) {', """import { installOpenWork, workTools, openWorkAllowed } from './open-work.mjs'
export function install(rt) {"""),
           ('  installBuiltinPacks(rt)', '  installBuiltinPacks(rt)\n  installOpenWork(rt,defineTool,output)'),
           ("      const scopeKey = relayOnly ? 'relay' : scopeKeyOf(id)",
            "      const scopeKey = relayOnly ? 'relay' : scopeKeyOf(id) + ':' + openWorkAllowed(rt,id)"),
           ('  const hiddenTeamToolsFor = (id) => {\n    const hidden = new Set()',
            """  const hiddenTeamToolsFor = (id) => {
    const hidden = new Set()
    if (!openWorkAllowed(rt,id)) for (const tool of workTools) hidden.add(tool)"""))
    change(host / 'turns.js',
           ("export function install(rt) {", """import { settleOpenWork } from './open-work.mjs'
export function install(rt) {"""),
           ("        entry.quietHandoffPending = false\n        setActivity(id, undefined)\n        const cut = entry.cut",
            """        if (entry.hiveCompletions) {
          void settleOpenWork(rt,id,entry,entry.userInput === true && !entry.switched && event.data?.reason?.kind === 'completed')
            .catch(() => rt.warn?.('ds-bot: could not acknowledge completed items'))
        }
        entry.quietHandoffPending = false
        setActivity(id, undefined)
        const cut = entry.cut"""))
    change(host / 'prompt.js',
           ('export function install(rt) {', """import { openWorkContext } from './open-work.mjs'
export function install(rt) {"""),
           ('    return () => {\n      offIdentity?.()', """    const offWork = ctx.systemPrompt.section({
      name: 'hive-open-work',
      order: 10315,
      interpolate: false,
      text: context => openWorkContext(rt,context?.agent?.id),
    })
    return () => {
      offWork?.()
      offIdentity?.()"""))
    change(client / 'bot-settings.js',
           ('import { InstructionEditor,', """import { OpenWork } from './open-work.js'
import { InstructionEditor,"""),
           ("    h(BotCapabilitiesCard, { bot, roster, actions, run, Card, disabled: readOnly }),",
            """    globalThis.dsBotApp?.localDesk && !bot.hiveArchive ? h(OpenWork, {
      key: bot.id + ':' + Boolean(bot.private), bot, readOnly }) : null,
    h(BotCapabilitiesCard, { bot, roster, actions, run, Card, disabled: readOnly }),"""))
