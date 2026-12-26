"""Desktop lifecycle hooks on pinned DS-Bot 0.4.15, after instructions.py."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    shutil.copy(HERE / 'bot-lifecycle.mjs', host)
    for file in ('lifecycle-state.mjs', 'lifecycle-dialog.js'):
        shutil.copy(HERE / file, client)
    change(host / 'store.js', ('hiveInstructions: {}, mainBotIds:', 'hiveInstructions: {}, hiveResume: {}, mainBotIds:'))
    change(host / 'roster.js',
           ('      delete state.hiveInstructions?.[id]\n      state.mainBotIds',
            '      delete state.hiveInstructions?.[id]\n      delete state.hiveResume?.[id]\n      state.mainBotIds'),
           ('        delete state.hiveInstructions?.[id]\n        rt.forgetBotRequests',
            '        delete state.hiveInstructions?.[id]\n        delete state.hiveResume?.[id]\n        rt.forgetBotRequests'),
           ('    if (main && bot.private === true)', '    if (main) rt.checkAwake?.(id)\n    if (main && bot.private === true)'))
    change(host / 'channel.js',
           ("  'create-bot', 'bot-instructions',", "  'create-bot', 'bot-lifecycle', 'bot-instructions',"),
           ('export function install(rt) {', """import { lifecycle } from './bot-lifecycle.mjs'
export function install(rt) {
  const manageBot = lifecycle(rt)"""),
           ("        case 'bot-instructions':", """        case 'bot-lifecycle':
          if (!allowPins || remote || meta?.validatePageAsk) return fail('Desktop only', 'bot/refused')
          await rt.load()
          return ok(await manageBot(body))
        case 'bot-instructions':"""),
           ("    if (helperParent !== undefined) return deliverHelper", """    rt.checkAwake(rt.selfOf?.(ref) ?? ref)
    if (helperParent !== undefined) return deliverHelper"""),
           ("          return ok(await rt.scheduleEndpoint(endpoint, body, { remote }))",
            """          await rt.checkSchedule(endpoint, body ?? {})
          return ok(await rt.scheduleEndpoint(endpoint, body, { remote }))"""),
           ("          if(body.action?.startsWith?.('event-'))", """          if (!['history','locate','stop','range'].includes(body.action))
            rt.checkAwake(body.botId ?? rt.selfOf(body.sessionId))
          if(body.action?.startsWith?.('event-'))"""))
    change(host / 'parts.js', ('    // A raw user-authored prompt must never', """    if (rt.botOf(rt.selfOf(agent.id))?.hiveArchive) return { kind: 'reject' }
    // A raw user-authored prompt must never"""))
    change(host / 'delivery.js', ('    const to = rt.botOf(toId)\n    if (to === undefined)', """    const to = rt.botOf(toId)
    if (to?.hiveArchive) throw Object.assign(new Error('Bot is archived'), { delivered:false })
    if (to === undefined)"""))
    change(client / 'team-core/actions.js',
           ("import { opened }", """import { openLifecycle } from '../lifecycle-state.mjs'
import { opened }"""),
           ("    deleteBot: id => after(call('delete-bot', { id })),", """    botLifecycle: req => req.action === 'preview' ? call('bot-lifecycle', req) : after(call('bot-lifecycle', req)),
    deleteBot: async id => globalThis.dsBotApp?.localDesk ? openLifecycle(id,'delete') : after(call('delete-bot', { id })),"""))
    change(client / 'sidebar.js',
           ("import { Collections, SnoozePicker", """import { LifecycleDialog } from './lifecycle-dialog.js'
import { Collections, SnoozePicker"""),
           ('    h(SnoozePicker, { shelf, roster }),', """    h(LifecycleDialog, { actions, roster }),
    h(SnoozePicker, { shelf, roster }),"""))
    change(client.parents[2] / 'app/ui/src/composer-area.js',
           ("  const isRoomChat = Boolean(roster.roomsById?.[sessionId])", """  if (roster.byId?.[sessionId]?.hiveArchive) {
    disabled = true
    placeholder = document.documentElement.lang.startsWith('zh')
      ? 'Bot 已停用，前往「已归档的 Bot」恢复' : 'Bot paused. Restore it from Archived Bots.'
  }
  const isRoomChat = Boolean(roster.roomsById?.[sessionId])"""))
    change(client / 'context-menu.js',
           ('actions.deleteRoom(menu.id)), true, false, true],',
            'actions.deleteRoom(menu.id)), true, false, !(bot && globalThis.dsBotApp?.localDesk)],'))
    change(client / 'bot-settings.js',
           ('if (confirming) void run(actions.deleteBot(bot.id))',
            'if (globalThis.dsBotApp?.localDesk || confirming) void run(actions.deleteBot(bot.id))'))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, (HERE / 'lifecycle.css').read_text() + anchor))
