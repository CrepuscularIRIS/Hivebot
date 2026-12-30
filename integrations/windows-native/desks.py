"""Optional per-member, offline guest desktops. The native provider remains intact."""
from pathlib import Path
import shutil

HERE=Path(__file__).parent

def backend(host,change):
    for f in ('desk-worker.mjs','desk-pool.mjs','desk-probe.mjs','desk_runner.py','desk_guest.py'):
        shutil.copyfile(HERE/f,host/f)
    shutil.copyfile(HERE.parent/'rakazo/screen.py',host/'screen.py')
    change(host/'channel.js',
           ("'reply-pages', 'ticket-edit',", "'hive-seat', 'hive-clear-access', 'reply-pages', 'ticket-edit',"),
           ("export function install(rt) {", """import {desktopPool} from './desk-pool.mjs'
export function install(rt) {
  if(process.env.DS_BOT_APP==='1')rt.hiveDesks=desktopPool(rt)"""),
           ("        case 'reply-pages': {", """        case 'hive-clear-access': {
          if (!rt.hiveDesks || remote || meta?.validatePageAsk) return fail('Desktop only','bot/refused')
          await rt.load()
          if (rt.readOnly()!=null || typeof body.botId!=='string' || !rt.botOf(body.botId))
            return fail('Member unavailable','bot/refused')
          return ok(await rt.hiveClearAccess(body.botId))
        }
        case 'hive-seat': {
          if(!rt.hiveDesks||remote||meta?.validatePageAsk)return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(await rt.hiveDesks.desktop(body))
        }
        case 'reply-pages': {"""),
           ('      library?.dispose()', '''      rt.hiveDesks?.dispose()
      library?.dispose()'''))
    # 0.4.15 stores "once" for the entire conversation. Drop only these
    # temporary allows on explicit stop/off, using DS Bot's own invalidation
    # points. A takeover is reversible and does not end the session.
    change(host/'computer/index.js',
           ('  const sessionDecisions = new Map()', """  const sessionDecisions = new Map()
  const temporarySessions = botId => {
    let count = 0
    for (const [key, decisions] of sessionDecisions) {
      if (!key.startsWith(botId + ':')) continue
      for (const decision of decisions.values()) {
        if (decision === 'once') { count++; break }
      }
    }
    return count
  }
  const forgetSessionAllows = botId => {
    for (const [key, decisions] of sessionDecisions) {
      if (botId !== undefined && !key.startsWith(botId + ':')) continue
      for (const [app, decision] of decisions) {
        if (decision === 'once') decisions.delete(app)
      }
    }
  }"""),
           ('  const invalidateGlobalEnabled = () => {\n    globalOffEpoch += 1',
            '  const invalidateGlobalEnabled = () => {\n    globalOffEpoch += 1\n    forgetSessionAllows()'),
           ('  function revokeSeat(message) {\n    globalOffEpoch += 1',
            '  function revokeSeat(message) {\n    globalOffEpoch += 1\n    forgetSessionAllows()'),
           ('    botOffEpochs.set(botEpochKey(botId), ++revokeEpochSeq)',
            '    botOffEpochs.set(botEpochKey(botId), ++revokeEpochSeq)\n    forgetSessionAllows(botId)'),
           ('  const cancelBotComputer = (botId) => {\n    markRevokeEpoch(botId)',
            '  const cancelBotComputer = (botId) => {\n    markRevokeEpoch(botId)\n    forgetSessionAllows(botId)'),
           ('      state: entry.state,', '''      state: entry.state,
      temporarySessions: temporarySessions(id),'''),
           ('  const stopBotWork = async (botId) => {', '''  // Use the native stop barrier for approved/in-flight actions and pending
  // cards. Keep chat work, user holds, denials and stored grants intact.
  rt.hiveClearAccess = async botId => {
    if (!temporarySessions(botId)) return false
    await cancelBotComputer(botId)
    rt.inboxChanged?.()
    return true
  }
  const stopBotWork = async (botId) => {'''),
           ('    normalizeCuaExecutionArguments(exec)\n    const call = classify(exec.name, exec.arguments)',
            """    if(rt.hiveDesks?.has(bot.id))return {kind:'deny',reason:'This Bot is assigned an isolated desktop. Use hive_desktop. No host fallback.'}
    normalizeCuaExecutionArguments(exec)
    const call = classify(exec.name, exec.arguments)"""),
           ('    const ticket = trackLevelMutation(botId, level)', """    const ticket = trackLevelMutation(botId, level)
    rt.hiveDesks?.permissionsChanged(botId)"""),
           ("prepare: freshBot => ({ apply: () => applyLevel(freshBot, 'full') }),",
            """prepare: freshBot => ({ apply: () => {
              rt.hiveDesks?.permissionsChanged(freshBot.id)
              return applyLevel(freshBot, 'full')
            } }),"""),
           ('  rt.computerStatus = () => {', """  rt.hiveDeskEpoch = (id,reading) => {
    const bot=rt.botOf(id)
    if (!bot || stopped || !enabled() || pendingGlobalDisableCount>0 || providerStatus.state!=='ready'
      || levelMutationTickets.has(botEpochKey(id))
      || controlOf(id).state==='user' || holds.has(id)
      || !levelAllows(effectiveLevelOf(bot),reading?'observe':'background'))return
    return [globalOffEpoch,botOffEpochOf(id),botTakeoverEpochOf(id),botStopEpochOf(id),effectiveLevelOf(bot)].join('/')
  }
  rt.computerStatus = () => {"""))
    change(host/'constants.js',
           ("'open_canvas', 'open_reader',\n  ...(process.env.DS_BOT_APP === '1' ? ['save_page']",
            "'open_canvas', 'open_reader',\n  ...(process.env.DS_BOT_APP === '1' ? ['save_page','hive_desktop']"),
           ("'browser_handoff',\n  ...(process.env.DS_BOT_APP === '1' ? ['save_page']",
            "'browser_handoff',\n  ...(process.env.DS_BOT_APP === '1' ? ['save_page','hive_desktop']"))
    change(host/'tools.js',
           ("import { agentScope, pageSpec }", """import {browserOutput as desktopOutput} from './browser/mount.js'
import { agentScope, pageSpec }"""),
           ("    name: pageSpec.name, output,", """    name:'hive_desktop',output:desktopOutput,
    description:'Use only your explicitly opened isolated offline desktop in this chat. First request frame. After each input request another frame. Coordinates are 960x600. Each request needs separate approval. Never substitute the host or retry a rejected action.',
    parameters:{
      op:{type:'string',required:true,enum:['frame','click','key','text','scroll']},
      x:{type:'integer'},y:{type:'integer'},right:{type:'boolean'},double:{type:'boolean'},
      down:{type:'boolean'},text:{type:'string'},key:{type:'string',description:'Return, BackSpace, Tab, arrows, Escape or ctrl+letter'}
    },
    async execute(args,exec){
      try{
        await rt.load()
        return await rt.hiveDesks.tool(args,exec,()=>agentScope(rt,exec.agent?.id),
          image=>ctx.get('attachments').saveImage(image))
      }catch{return 'Isolated desktop unavailable. Check assignment and permissions. Do not retry automatically.'}
    },
  }))
  if (process.env.DS_BOT_APP === '1') rt.teamTools.push(defineTool({
    name: pageSpec.name, output,"""))

def frontend(client,change):
    shutil.copyfile(HERE/'desk-ui.js',client/'desk-ui.js')
    change(client/'sidebar.js',
           ("import { LocalDesk, useShelf }","import { DeskInbox } from './desk-ui.js'\nimport { LocalDesk, useShelf }"),
           ("    wideContent && roster.readOnly ? h('div', { className: 'bt-hint bt-read-only'",
            """    globalThis.dsBotApp && roster.ready && !roster.readOnly && actions.desktopSeat
      ? h(DeskInbox, {roster, actions, compact:!wideContent}) : null,
    wideContent && roster.readOnly ? h('div', { className: 'bt-hint bt-read-only'"""))
    change(client/'team-core/actions.js',("    pages: req =>", """    clearTemporaryAccess: botId => after(call('hive-clear-access',{botId})),
    desktopSeat: async req => {
      const result=await call('hive-seat',req)
      if(['start','stop','take','answer'].includes(req.op))window.dispatchEvent(new Event('hive-desks-changed'))
      return result
    },
    pages: req =>"""))
    change(client/'native-panel.js',
           ('import { WorkingFolders }',"""import {DeskButton} from './desk-ui.js'
import { WorkingFolders }"""),
           ('    h(Folders,{bot,roster,actions}),',"""    h(Folders,{bot,roster,actions}),
    h(DeskButton,{key:'desk:'+bot.id,bot,roster,actions}),"""))
