"""Bind the shared local task board to the native desktop host and Activity."""
from pathlib import Path
import shutil

HERE=Path(__file__).parent
SHARED=HERE.parent/'rakazo'


def backend(host,change):
    shutil.copyfile(HERE/'board-values.mjs',host/'board-values.mjs')
    shutil.copyfile(SHARED/'ticket-store.mjs',host/'ticket-store.mjs')
    change(host/'ticket-store.mjs',('./upstream/page-kit/tickets.mjs','./board-values.mjs'),
           ('  rt.checkAwake(id)', '''  if (rt.state.bots[id]?.hiveArchive || rt.deletingBots?.has(id)) stale()
  rt.checkAwake?.(id)'''),
           ('    rt.checkAwake(roomId)', '''    if (room.hiveArchive) stale()
    rt.checkAwake?.(roomId)'''))
    change(host/'channel.js',
           ("'goal-control', 'task-note',", "'goal-control', 'ticket-edit', 'task-note',"),
           ('export function install(rt) {', """import { saveTicket } from './ticket-store.mjs'
export function install(rt) {"""),
           ("        case 'task-note': {", """        case 'ticket-edit':
          if (process.env.DS_BOT_APP !== '1' || remote || meta?.validatePageAsk) return fail('Desktop only', 'bot/refused')
          await rt.load()
          return ok(await saveTicket(rt,body))
        case 'task-note': {"""))


def frontend(client,ui,change):
    for module in ('board-values.mjs','native-board.js','work-summary.js','work-summary.mjs'):
        shutil.copyfile(HERE/module,client/module)
    shutil.copyfile(SHARED/'tickets.js',client/'tickets.js')
    change(client/'group-delegations.js',
           ("import { Elapsed }", "import { WorkSummary, LiveWork } from './work-summary.js'\nimport { delegationMark } from './work-summary.mjs'\nimport { Elapsed }"),
           ("  const [showAll, setShowAll]", """  const live = useWork(work => summary ? work?.rooms?.[room.id] : undefined)
  const [showAll, setShowAll]"""),
           ("state: avatarStateOf(entry.status)", """state: summary ? delegationMark(entry.status) : avatarStateOf(entry.status),
            live: summary && !terminal"""),
           ("        h('div', { className: 'bt-delegation-meta' },", """        summary && bot.role && h('span',{className:'hv-job-role',title:bot.role},bot.role),
        h('div', { className: 'bt-delegation-meta' },
          summary && !terminal && h(LiveWork,{room,bot,actions,entry,live}),"""),
           ('GroupDelegations({ room, roster, actions, useWork })',
            'GroupDelegations({ room, roster, actions, useWork, summary = false })'),
           ("    h('div', { className: 'bt-delegations-head' },",
            "    summary ? h(WorkSummary,{entries,roster,jump:jumpToResult}) : h('div', { className: 'bt-delegations-head' },"))
    change(client/'tickets.js',
           ("import {useColumnDrag} from './upstream/ticket-drag.mjs'", "import {useColumnDrag,board} from './native-board.js'"),
           ("import {board,priorities,statuses} from './upstream/tickets.mjs'", "import {priorities,statuses} from './board-values.mjs'"),
           ("localStorage.getItem(key)==='on'", "localStorage.getItem(key)!=='off'"),
           ('[dispatch,setDispatch]=useState(true)','[dispatch,setDispatch]=useState(false)'),
           ("    groups.length>1?select(", """    button(l('Open chat','回到群聊'),()=>{onExit();actions.openSession(room.id)},busy),
    groups.length>1?select("""))
    with (ui/'app.css').open('a',encoding='utf8') as css:
        css.write('\n'+(SHARED/'tickets.css').read_text('utf8'))
    change(client/'team-core/actions.js',('    taskNote: (roomId, id, text) =>',
        "    editTicket: req => after(call('ticket-edit',req)),\n    taskNote: (roomId, id, text) =>"))
    change(ui/'app.js',
           ("import { closeTopCloseLayer,", """import { TicketRoot } from '../../../ds-bot/src/client/tickets.js'
import { closeTopCloseLayer,"""),
           ("    h(Overlays, { ...views, workspace, dshBridgeProps }),", """    h(TicketRoot, { actions, useRoster:hooks.useRoster }),
    h(Overlays, { ...views, workspace, dshBridgeProps }),"""))
    change(client/'hive.js',
           ("import { goalView }", """import { TicketButton, ticketLabel } from './tickets.js'
import { goalView }"""),
           ("    sections.every(s => !s.length) ?", """    h(TicketButton,{rooms:entries.filter(e=>e.kind==='room').map(e=>e.item)}),
    sections.every(s => !s.length) ?"""),
           ("names[task.status])","task.boardPending===task.updatedAt && task.status==='active' ? ticketLabel('todo') : names[task.status])"))
    # The native delegation view already filters private work, owns timers and
    # knows the result anchor for every settled job. Forward that anchor too.
    change(client/'sidebar.js',
           ('const navigate = (open, id) => {\n      const result = open(id)',
            'const navigate = (open, id, ...args) => {\n      const result = open(id, ...args)'),
           ('openSession: id => navigate(actions.openSession, id),',
            'openSession: (id, ...args) => navigate(actions.openSession, id, ...args),'))
    change(client/'hive.js',
           ("import { TicketButton, ticketLabel }", """import { GroupDelegations } from './group-delegations.js'
import { TicketButton, ticketLabel }"""),
           ('  const running = new Set(JSON.parse(roomWork))',"""  const running = new Set(JSON.parse(roomWork))
  const delegationState = (useWork ?? (() => '{}'))(work => JSON.stringify(Object.fromEntries(
    Object.entries(work.delegations ?? {}).filter(([,v])=>v?.length).map(([id,items])=>[id,
      items.some(x=>['failed','paused','needs_verification'].includes(x.status)) ? 0 :
      items.some(x=>!['done','stopped'].includes(x.status)) ? 1 : 2]))))
  const jobs = JSON.parse(delegationState)"""),
           ('    if (asks || pending || board?.attention)', '''    const queue = kind === 'room' ? jobs[item.id] : undefined
    if (asks || pending || board?.attention || queue === 0)'''),
           ('else if (working || running.has(item.id))','else if (working || running.has(item.id) || queue === 1)'),
           ('else if (board?.visible) sections[2]', 'else if (board?.visible || queue === 2) sections[2]'),
           ('        renderSidebarEntry(e, rowProps, markedUnread),',"""        renderSidebarEntry(e, rowProps, markedUnread),
        e.kind === 'room' && useWork && jobs[e.item.id] !== undefined
          ? h('div',{className:'hv-jobs','data-jobs':e.item.id},
              h(GroupDelegations,{summary:true,room:e.item,roster,actions:rowProps.actions,useWork})) : null,"""))
