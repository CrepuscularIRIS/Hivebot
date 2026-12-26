"""Extend the desktop sidebar without changing DS-Bot's ordinary plugin clients."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    shutil.copy(HERE / 'roster.mjs', client.parent / 'shared/hive-roster.mjs')
    shutil.copy(HERE / 'roster-client.js', client)
    shutil.copy(HERE / 'roster-host.mjs', host)
    change(host / 'roster.js',
           ("import { randomUUID }", """import { orderChats, addFromSidebar } from './roster-host.mjs'
import { randomUUID }"""),
           ("    const isMove = req.moveId", """    if (req.list === 'chats') {
      if (!desktopPins) throw new Error('Chat order needs the desktop app')
      return orderChats(rt, () => allSidebarEntries().filter(e => e.id !== state.mainBotIds[0] && !deleting.has(e.id)), req)
    }
    const isMove = req.moveId"""),
           ('    planRoomChange(asked, patch, actorId)', """    planRoomChange(asked, patch, actorId)
    if (patch.rosterJoin !== undefined) {
      if (!desktopPins || actorId !== undefined) throw new Error('Only the desktop user can drag a Bot into a group')
      return addFromSidebar(rt, asked, patch, { liveRoom, liveBot, planRoomChange, autoRoomName, retitleRoom })
    }"""))
    change(host / 'channel.js',
           ('            add: Array.isArray(body.add)', '''            rosterJoin: body.rosterJoin,
            add: Array.isArray(body.add)'''))
    change(client / 'sidebar-order.js',
           ("import { desktopPins }", """import { manualOrder } from '../shared/hive-roster.mjs'
import { desktopPins }"""),
           ('  return orderConversations(entries,', '  const ordered = orderConversations(entries,'),
           ('undefined : roster.sections })', '''undefined : roster.sections })
  return desktopPins() ? manualOrder(ordered) : ordered'''))
    change(client / 'context-menu.js',
           ('import { shelfMenu }', """import { resetMenu } from './roster-client.js'
import { desktopPins } from './sidebar-groups.mjs'
import { orderedTeamEntries } from './sidebar-order.js'
import { listable } from './inbox-store.mjs'
import { shelfMenu }"""),
           ('  const mainCount = (roster.mainBotIds', """  const all = !isTile && desktopPins() ? orderedTeamEntries(roster, () => 0) : null
  const mainCount = (roster.mainBotIds"""),
           ('      ...(isMainBot || isTile ? [] : shelfMenu',"""      all ? resetMenu(roster, entry, actions, all, all.filter(e => listable(roster,e)), ChevronDownIcon) : null,
      ...(isMainBot || isTile ? [] : shelfMenu"""))
    view = client / 'sidebar.js'
    change(view,
           ('import { beginSidebarPointer }', """import { JoinDialog, dropLabel, moveKey, rosterTarget } from './roster-client.js'
import { beginSidebarPointer }"""),
           ('  dragCtx.current = { order, sections,', """  const [joinRequest, setJoinRequest] = useState(null)
  dragCtx.current = { allEntries, order, sections,"""),
           ('        ? event => beginSidebarPointer(event, { dragItemRef,', """        ? event => beginSidebarPointer(event, { rosterTarget, ask:setJoinRequest, dragItemRef,"""),
           ('    h(SnoozePicker,', '''    joinRequest ? h(JoinDialog, { request:joinRequest, roster, actions, close:() => setJoinRequest(null) }) : null,
    h(SnoozePicker,'''),
           ('canDrag: entry => hasSections ||', 'canDrag: entry => desktopPins() || hasSections ||'),
           ('    if (!entry || entry.item.pinned !== true) return\n    const secId = ownerSectionOf', '''    if (desktopPins() && entry && !entry.item.pinned) return moveKey(ctx, event, id)
    if (!entry || entry.item.pinned !== true) return
    const secId = ownerSectionOf'''),
           ("    'data-room-id': id, title: wide ? undefined : room.name,", """    'data-room-id': id, title: wide ? undefined : room.name,
    'data-group-drop': dropLabel(dropPos) ? dropPos : undefined,"""),
           ("""    approval ? h('span', { className: 'bt-row-preview bt-row-preview-wait' }, waitLine)
      : workingLine ?""", """    dropLabel(dropPos) ? h('span', {className:'bt-row-preview'}, dropLabel(dropPos))
      : approval ? h('span', { className: 'bt-row-preview bt-row-preview-wait' }, waitLine)
      : workingLine ?"""),
           ('.bt-row[data-drop-pos=before]::after', """.bt-row[data-group-drop]::after{display:none}
.bt-row[data-group-drop=join]{background:color-mix(in srgb,var(--bt-accent) 9%,transparent);box-shadow:inset 0 0 0 1.5px color-mix(in srgb,var(--bt-accent) 65%,transparent)}
.bt-row[data-group-drop=join] .bt-row-preview{color:var(--bt-accent)}
.hv-join-body{padding:12px 16px 0;font-size:13px;line-height:1.5;color:var(--bt-ink-2);overflow-wrap:anywhere}
.hv-join-body .hv-later-head{padding:0}
.hv-join-body strong{min-width:0;overflow-wrap:anywhere}
.hv-join-body .bt-tag{flex:none}
.hv-join-body p{margin:8px 0 0}
.hv-join-body [role=alert]{color:var(--bt-ink);font-weight:600}
.bt-row[data-drop-pos=before]::after"""))
    keydown = 'onKeyDown: canDropPin && onKeyDownRow ?'
    src = view.read_text()
    if src.count(keydown) != 3:
        raise ValueError('Unexpected sidebar keyboard handlers')
    view.write_text(src.replace(keydown, 'onKeyDown: (canDropPin || desktopPins()) && onKeyDownRow ?'))
    with (client.parents[1] / 'test/sections.test.js').open('a') as out:
        out.write('\n' + (HERE / 'roster-host.check.js').read_text())
