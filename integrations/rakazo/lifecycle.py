"""Desktop lifecycle hooks on pinned DS-Bot 0.4.15, after instructions.py."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    shutil.copy(HERE / 'bot-lifecycle.mjs', host)
    shutil.copy(HERE / 'group-rules.mjs', host)
    for file in ('lifecycle-state.mjs', 'lifecycle-dialog.js'):
        shutil.copy(HERE / file, client)
    change(host / 'store.js', ('hiveInstructions: {}, mainBotIds:', 'hiveInstructions: {}, hiveResume: {}, mainBotIds:'))
    # The native browser cleanup decorator must preserve the host-only permit.
    change(host / 'browser-plugins.js',
           ("""    rt.deleteBot = async (id) => {
      const result = await originalDelete(id)""", """    rt.deleteBot = async (id, permit) => {
      const result = await originalDelete(id, permit)"""))
    change(host / 'roster.js',
           ('  async function deleteRoom(id) {', """  async function deleteRoom(id, permit) {
    rt.guardLifecycle?.(id, permit)"""),
           ('  async function deleteBot(id) {', """  async function deleteBot(id, permit) {
    rt.guardLifecycle?.(id, permit)
    for (const room of Object.values(state.rooms)) {
      if (room.members.includes(id)) rt.guardLifecycle?.(room.id, permit)
    }"""),
           ('      delete state.rooms[room.id]', """      delete state.rooms[room.id]
      delete state.hiveResume?.[room.id]"""),
           ('      const savedRoom = Object.hasOwn(state.rooms, room.id)', """      const oldResume = state.hiveResume?.[room.id]
      const savedRoom = Object.hasOwn(state.rooms, room.id)"""),
           ('        if (savedRoom !== undefined) state.rooms[room.id] = savedRoom', """        if (savedRoom !== undefined) state.rooms[room.id] = savedRoom
        if (oldResume) state.hiveResume[room.id] = oldResume"""),
           ('  function planRoomChange(room, patch, actorId) {', """  function planRoomChange(room, patch, actorId) {
    rt.guardLifecycle?.(room.id)"""),
           ('    checkMembers(members)\n    const custom', """    checkMembers(members)
    for (const member of members) rt.checkAwake?.(member)
    const custom"""),
           ('      checkMembers(live)', """      checkMembers(live)
      for (const member of live) rt.checkAwake?.(member)"""),
           ('    const current = room.members.filter(member => liveBot(member))', """    const current = room.members.filter(member => liveBot(member))
    for (const member of members) if (!current.includes(member)) rt.checkAwake?.(member)"""),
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
           ("    if (helperParent !== undefined) return deliverHelper", """    rt.checkAwake(rt.roomOf?.(ref)?.id ?? rt.selfOf?.(ref) ?? ref)
    if (helperParent !== undefined) return deliverHelper"""),
           ("          return ok(await rt.scheduleEndpoint(endpoint, body, { remote }))",
            """          await rt.checkSchedule(endpoint, body ?? {})
          return ok(await rt.scheduleEndpoint(endpoint, body, { remote }))"""),
           ("          if(body.action?.startsWith?.('event-'))", """          if (!['history','locate','stop','range'].includes(body.action))
            rt.checkAwake(body.botId ?? rt.selfOf(body.sessionId))
          if(body.action?.startsWith?.('event-'))"""))
    change(host / 'parts.js', ('    // A raw user-authored prompt must never', """    const groupId = rt.groupOwners?.get(agent.id)?.roomId ?? rt.roomOf?.(agent.id)?.id
    if (rt.botOf(rt.selfOf(agent.id))?.hiveArchive || (groupId && rt.roomOf(groupId)?.hiveArchive))
      return { kind: 'reject' }
    // A raw user-authored prompt must never"""))
    change(host / 'delivery.js', ('    const to = rt.botOf(toId)\n    if (to === undefined)', """    const to = rt.botOf(toId)
    if (to?.hiveArchive) throw Object.assign(new Error('Bot is archived'), { delivered:false })
    if (to === undefined)"""))
    change(client / 'team-core/actions.js',
           ("import { opened }", """import { openLifecycle } from '../lifecycle-state.mjs'
import { opened }"""),
           ("    deleteRoom: id => after(call('delete-room', { id })),", """    deleteRoom: async id => globalThis.dsBotApp?.localDesk
      ? openLifecycle(id,'delete','room') : after(call('delete-room', { id })),"""),
           ("    deleteBot: id => after(call('delete-bot', { id })),", """    botLifecycle: req => req.action === 'preview' ? call('bot-lifecycle', req) : after(call('bot-lifecycle', req)),
    deleteBot: async id => globalThis.dsBotApp?.localDesk ? openLifecycle(id,'delete') : after(call('delete-bot', { id })),"""))
    change(client / 'sidebar.js',
           ("import { Collections, SnoozePicker", """import { LifecycleDialog } from './lifecycle-dialog.js'
import { Collections, SnoozePicker"""),
           ('    h(SnoozePicker, { shelf, roster }),', """    h(LifecycleDialog, { actions, roster }),
    h(SnoozePicker, { shelf, roster }),"""))
    change(client.parents[2] / 'app/ui/src/composer-area.js',
           ("  const isRoomChat = Boolean(roster.roomsById?.[sessionId])", """  const heldGroup = roster.roomsById?.[sessionId]?.hiveArchive
  if (roster.byId?.[sessionId]?.hiveArchive || heldGroup) {
    disabled = true
    const zh = document.documentElement.lang.startsWith('zh')
    placeholder = heldGroup
      ? (zh ? '群聊已停用，前往「已归档」恢复' : 'Group paused. Restore it from Archived.')
      : (zh ? 'Bot 已停用，前往「已归档」恢复' : 'Bot paused. Restore it from Archived.')
  }
  const isRoomChat = Boolean(roster.roomsById?.[sessionId])"""))
    change(client / 'context-menu.js',
           ('  const groups = [\n    [\n      isTile ? null :', """  const groups = entry.hiveArchive && globalThis.dsBotApp?.localDesk ? [[
    ...shelfMenu(entry, room, roster),
    [deleteLabel, TrashIcon, () => bot ? actions.deleteBot(bot.id) : actions.deleteRoom(menu.id), true],
  ]] : [
    [
      isTile ? null :"""),
           ("      bot && !isPrivate ? [t('Duplicate'),", """      room && globalThis.dsBotApp?.localDesk && !room.hiveArchive
        ? [t('Duplicate'), DuplicateIcon, async () => {
            const copy = await actions.botLifecycle({action:'commit',intent:'duplicate',kind:'room',id:room.id})
            actions.openSession(copy.id)
          }] : null,
      bot && !isPrivate ? [t('Duplicate'),"""),
           ('actions.deleteRoom(menu.id)), true, false, true],',
            'actions.deleteRoom(menu.id)), true, false, !globalThis.dsBotApp?.localDesk],'))
    change(client / 'bot-settings.js',
           ('if (confirming) void run(actions.deleteBot(bot.id))',
            'if (globalThis.dsBotApp?.localDesk || confirming) void run(actions.deleteBot(bot.id))'))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, (HERE / 'lifecycle.css').read_text() + anchor))
