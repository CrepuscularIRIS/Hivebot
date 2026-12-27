"""An opt-in second view of DS-Bot's group tasks, including member updates."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    client, host = src / 'client', src / 'host'
    shutil.copy(HERE / 'ticket-store.mjs', host)
    shutil.copy(HERE / 'tickets.js', client)
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'tickets.css').read_text())
    change(host / 'channel.js',
           ("  'goal-draft', 'goal-control', 'task-note',", "  'goal-draft', 'goal-control', 'ticket-edit', 'task-note',"),
           ('export function install(rt) {', """import { saveTicket } from './ticket-store.mjs'
export function install(rt) {"""),
           ("        case 'task-note': {", """        case 'ticket-edit':
          if (!allowPins || remote || meta?.validatePageAsk) return fail('Desktop only', 'bot/refused')
          await rt.load()
          return ok(await saveTicket(rt,body))
        case 'task-note': {"""))
    change(client / 'team-core/actions.js',
           ('    taskNote: (roomId, id, text) =>', """    editTicket: req => after(call('ticket-edit',req)),
    taskNote: (roomId, id, text) =>"""))
    change(src.parents[1] / 'app/ui/src/app.js',
           ("import { ChatLinkPrompt }", """import { TicketRoot } from '../../../ds-bot/src/client/tickets.js'
import { ChatLinkPrompt }"""),
           ("  globalThis.dsBotApp?.localDesk ? h(ChatLinkPrompt,", """  globalThis.dsBotApp?.localDesk ? h(TicketRoot, { actions, useRoster:hooks.useRoster }) : null,
  globalThis.dsBotApp?.localDesk ? h(ChatLinkPrompt,"""))
    change(client / 'settings.js',
           ('import { ChatLinkSettings }', """import { TicketSetting } from './tickets.js'
import { ChatLinkSettings }"""),
           ('      globalThis.dsBotApp?.localDesk ? h(ChatLinkSettings,', """      globalThis.dsBotApp?.localDesk ? h(TicketSetting, { actions, readOnly }) : null,
      globalThis.dsBotApp?.localDesk ? h(ChatLinkSettings,"""))
    change(client / 'task-board.js',
           ("import { BotMark }", """import { TicketButton, ticketLabel } from './tickets.js'
import { BotMark }"""),
           ('t(STATUS_KEY[task.status] ?? task.status)', "task.boardPending===task.updatedAt && task.status==='active' ? ticketLabel('todo') : t(STATUS_KEY[task.status] ?? task.status)"),
           ("      open.length > 0 ? h('span', { className: 'bt-tasks-count' }, open.length) : null),",
            """      open.length > 0 ? h('span', { className: 'bt-tasks-count' }, open.length) : null,
      globalThis.dsBotApp?.localDesk && h(TicketButton,{room})),"""))
    change(client / 'hive.js',
           ("import { goalView }", """import { TicketButton, ticketLabel } from './tickets.js'
import { goalView }"""),
           ("    sections.every(s => !s.length) ?", """    globalThis.dsBotApp?.localDesk && h(TicketButton,{rooms:entries.filter(e=>e.kind==='room').map(e=>e.item)}),
    sections.every(s => !s.length) ?"""),
           ("names[task.status])", "task.boardPending===task.updatedAt && task.status==='active' ? ticketLabel('todo') : names[task.status])"))
