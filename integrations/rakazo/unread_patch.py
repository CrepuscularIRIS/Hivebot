"""Use the native shared marks, visit lifecycle and New divider on the desktop."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    for file in ('unread-from.mjs', 'unread-ui.js'):
        shutil.copy(HERE / file, client)
    change(client / 'team-core/store.js',
           ('import { noteLeft,', """import { desktopPins } from '../sidebar-groups.mjs'
import { acknowledge, origin, writeMark } from '../unread-from.mjs'
import { valid } from '../../shared/message-pins.mjs'
import { noteLeft,"""),
           ("""  const writeUnread = (id, value) => {
    const unread = unreadStore.update(marks => setUnread(marks, id, value), ui.getSnapshot().unread)""",
            """  const changeUnread = change => {
    const unread = unreadStore.update(change, ui.getSnapshot().unread)"""),
           ('  const beginVisit = (id) => {', """  const writeUnread = (id,value,anchor) => {
    if (!desktopPins()) return changeUnread(marks=>setUnread(marks,id,value))
    const snap = roster.getSnapshot()
    if (anchor && (snap.readOnly || !(snap.byId[anchor.sessionId] || snap.roomsById[anchor.sessionId]) || !valid(anchor,!!snap.roomsById[anchor.sessionId])
      || seenKeyOf(snap,anchor.sessionId)!==id)) return
    changeUnread(marks=>writeMark(marks,id,value,anchor,anchor ? crypto.randomUUID() : undefined))
    if (value) return
    const part = partFor(id)
    ui.set(state=>{
      const visit = state.visits[part]
      if (!visit?.from) return state
      const {from,...rest}=visit
      return {...state,visits:{...state.visits,[part]:rest}}
    })
  }

  const readVisit = (part,visit,token) => {
    if (ui.getSnapshot().visits[part]!==visit || visit?.from?.token!==token) return
    changeUnread(marks=>acknowledge(marks,seenKey(part),token))
  }

  const beginVisit = (id) => {"""),
           ('    ui.set(state => ({ ...state, visits: { ...state.visits, [id]: { seen, entered: Date.now() } } }))',
            """    const owner=seenKey(id)
    const marks=ui.getSnapshot().unread
    const from=origin(marks,owner)
    const exact=desktopPins() && from?.token && valid(from,!!snap.roomsById[from.sessionId])
      && seenKeyOf(snap,from.sessionId)===owner
    const visit=exact ? {from, entered:Date.now()} : {seen, entered:Date.now()}
    ui.set(state=>({...state,visits:{...state.visits,[id]:visit}}))
    if (desktopPins() && !exact && marks[owner]===true) {
      changeUnread(current=>origin(current,owner)?.token===from?.token ? writeMark(current,owner,false) : current)
    }"""),
           ('    writeUnread,\n', '    writeUnread,\n    readVisit,\n'))
    change(client / 'team-core/actions.js',
           ('    markUnread: id => store.writeUnread(id, true),', """    unreadUi: store.ui,
    readVisit: store.readVisit,
    markUnread: (id,anchor) => store.writeUnread(id, true, anchor),"""))
    # Keep the agent rows and embedded client on DS's normal unread lifecycle.
    sidebar = client / 'sidebar.js'
    text = sidebar.read_text()
    rows = text[text.index('const BotRow = memo'):text.index('function AgentRow(')]
    change(sidebar, (rows, rows.replace('useMarkedUnread(id, active, marked, actions)',
                                        'useMarkedUnread(id, active && !desktopPins(), marked, actions)')
                     .replace('(marked && !active)', '(marked && (desktopPins() || !active))')
                     .replace('wide && unread && !active ?', 'wide && unread && (!active || (marked && desktopPins())) ?')
                     .replace('!wide && !active && (', '!wide && (!active || (marked && desktopPins())) && (')))
    change(client / 'context-menu.js',
           ("import { autoOption }", """import { clearTitle } from './unread-ui.js'
import { autoOption }"""),
           ("      [t('Mark as Unread'), UnreadIcon, () => actions.markUnread(menu.id)],",
            """      desktopPins() && actions.chatUnread?.(menu.id)
        ? [clearTitle(), CheckIcon, () => actions.markChatRead(menu.id)]
        : [t('Mark as Unread'), UnreadIcon, () => actions.markUnread(menu.id)],"""))
    change(client / 'message-pin-ui.js',
           ('import {PinIcon,', """import {useMarked, markTitle} from './unread-ui.js'
import {UnreadIcon, PinIcon,"""),
           ('  const pinned = item?', """  const marked = useMarked(actions,item?.id,pin)
  const pinned = item?"""),
           ('  return {pinned, busy,', """  const mark=marked ? null : ()=>actions.markUnread(item.id,pin)
  return {mark,pinned, busy,"""),
           ("  return pin && h('button',{", """  return pin && [
    pin.mark && h('button',{key:'unread',type:'button',className:'bt-tool hv-unread',
      title:markTitle(),'aria-label':markTitle(),onClick:e=>{e.stopPropagation();pin.mark()}},h(UnreadIcon)),
    h('button',{key:'pin',"""),
           ('h(pin.pinned ? PinMarkIcon : PinIcon))', 'h(pin.pinned ? PinMarkIcon : PinIcon))]'))
    change(client / 'cells.js',
           ('import { useSpeech }', """import { UnreadIcon } from './icons.js'
import { markTitle, useReadVisit } from './unread-ui.js'
import { boundary } from './unread-from.mjs'
import { useSpeech }"""),
           ('      speech.option?.(close),', """      pin?.mark ? item(markTitle(),UnreadIcon,pin.mark) : null,
      speech.option?.(close),"""),
           ('  const claimedPostKeys = useMemo', """  const edge = clock && boundary(rows,sessionId,visit,rows[0]?.kind==='divider')
  useReadVisit(actions,sessionId,visit,edge?.token)
  const claimedPostKeys = useMemo"""),
           ('clock && !newShown && unseenSince(visit, row.time)',
            'clock && !newShown && (visit?.from ? edge?.divider===row : unseenSince(visit, row.time))'))
    change(client / 'styles.js',
           ('.hv-user-line>.bt-tool[aria-pressed=false]{opacity:0}',
            """.hv-user-line>.bt-tool[aria-pressed=false],
.bt-urow:not(:hover):not(:focus-within) .hv-user-line>.hv-unread{opacity:0}"""))
    change(client.parents[2] / 'app/ui/src/session-chat.js',
           ('import { useAutoRead }', """import { useReadVisit } from '../../../ds-bot/src/client/unread-ui.js'
import { boundary } from '../../../ds-bot/src/client/unread-from.mjs'
import { useAutoRead }"""),
           ('  const firstUnreadKey = useMemo(', """  const edge = useMemo(()=>visit?.from && !classic
    ? boundary([...rowParts.committed,...rowParts.live],sessionId,visit,hasMore)
    : null,[visit,classic,rowParts,sessionId,hasMore])
  useReadVisit(actions,sessionId,visit,edge?.token)
  const automaticKey = useMemo("""),
           ('  const displayCommitted = useMemo(', """  const firstUnreadKey = visit?.from ? (edge?.divider?.key ?? null) : automaticKey
  const displayCommitted = useMemo("""))

    # A menu read is also a read of completed turns. Let DS advance its own
    # per-part cursor rather than hiding the dot with another local preference.
    change(client / 'bot-completions.js',
           ('unread, ui, onReconcile })', 'unread, ui, onReconcile, registerRead })'),
           ('  const sync = () => {', '''  const sync = () => refresh(null)
  const refresh = explicit => {'''),
           ('      const active = (row?.retainedBy?', '      const active = explicit === id || (row?.retainedBy?'),
           ('  sync()\n  return () => { offRoster();', '''  registerRead?.(refresh)
  sync()
  return () => { registerRead?.(null); offRoster();'''))
    change(client.parents[2] / 'app/ui/src/team.js',
           ('  const actions = assembleTeamActions({', '''  let readCompleted = null
  const actions = assembleTeamActions({'''),
           ('    extra: {', '''    extra: {
      chatUnread: id => {
        const part = store.partFor(id)
        return ui.getSnapshot().unread[id] === true || (roster.getSnapshot().roomsById[id]
          ? status.getSnapshot().get(part)?.completionUnread === true
          : botCompletions.getSnapshot()[part] === true)
      },
      markChatRead: id => {
        const part = store.partFor(id)
        store.writeUnread(id,false)
        store.leaveVisits([part])
        setStatus(part,{completionUnread:false})
        readCompleted?.(part)
      },'''),
           ('      unread: botCompletions,', '''      unread: botCompletions,
      registerRead: fn => { readCompleted = fn },'''))
    with (client.parents[1] / 'test/team-core.test.js').open('a') as out:
        out.write('\n' + (HERE / 'unread-store.check.js').read_text())
