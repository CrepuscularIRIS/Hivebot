import { createElement as h, useEffect, useRef, useState } from 'react'
import { flushSync } from 'react-dom'
import { language, t } from './i18n.js'
import { currentPart } from './text.js'
import { goalView } from './goal-model.js'
import { progress } from './progress.mjs'
import { waitsOf } from './inbox-summary.js'
import { FolderMenu } from './folder-menu.js'
import { ChatsIcon, ClockIcon, MonitorIcon, GlobeIcon, ComputerUseIcon, FolderIcon } from './icons.js'
export { Rakazo } from './rakazo.js'

const label = (en, zh) => language().startsWith('zh') ? zh : en

export function HiveTabs({ pane, setPane, placement = 'sidebar', reveal }) {
  const tabs = [['chats', t('Chats'), ChatsIcon], ['activity', label('Activity', '动态'), ClockIcon],
    ['local', label('Computer','电脑'), MonitorIcon]]
  if (globalThis.dsBotApp?.rakazo) tabs.push(['rakazo', 'Rakazo', GlobeIcon])
  function choose(id) {
    if (reveal) {
      setPane(id)
      reveal()
      return
    }
    if (id === pane) return
    const body = document.body.dataset
    if (document.startViewTransition && body.btEffects !== 'off' && body.btMotion !== 'quiet'
        && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      const list = document.querySelector('.bt-side > .bt-list, .bt-side > .hv-cloud:not([hidden])')
      if (!list) return setPane(id)
      document.body.classList.add('hv-changing')
      const transition = document.startViewTransition(() => flushSync(() => setPane(id)))
      transition.finished.finally(() => document.body.classList.remove('hv-changing'))
    } else setPane(id)
  }
  return h('div', { className: 'hv-tabs', role: 'group', 'aria-label': 'Hivebot',
    'data-hive-nav': 'local-4', 'data-placement': placement },
    tabs.map(([id, title, Icon]) => h('button', { key: id, type: 'button', title,
      'data-hive-pane': id, 'aria-pressed': reveal ? undefined : pane === id,
      onClick: () => choose(id) }, reveal ? h(Icon) : null, title)))
}

// Read the same inbox and session stores as the native rows. No transcript copy.
export function Activity({ order, main, rowProps, markedUnread, renderSidebarEntry }) {
  const { roster, useSessionStatus, useBotCompletions, useWork, useSessions } = rowProps
  const entries = main ? [{ kind: 'bot', item: main }, ...order] : order
  const ids = ({ kind, item }) => kind === 'agent' ? item.sessions : [currentPart(item)]
  const active = useSessions(state => state.ids.find(id => state.byId[id]?.retainedBy?.mainView > 0))
  const flags = JSON.parse(useSessionStatus(map => JSON.stringify(entries.map(entry => {
    const sessions = ids(entry) ?? []
    return [
      sessions.some(id => map.get(id)?.pendingInteraction != null),
      sessions.some(id => map.get(id)?.running),
      sessions.some(id => id !== active && map.get(id)?.completionUnread),
    ]
  }))))
  const unread = useBotCompletions(map => JSON.stringify(entries.map(e =>
    e.kind === 'bot' && currentPart(e.item) !== active && !!map[currentPart(e.item)])))
  const completions = unread ? JSON.parse(unread) : []
  const roomWork = (useWork ?? (() => '[]'))(work => JSON.stringify(
    Object.keys(work.rooms ?? {}).filter(key => work.rooms[key]?.length)))
  const running = new Set(JSON.parse(roomWork))
  const sections = [[], [], [], []]
  const boards = new Map()
  entries.forEach((entry, i) => {
    const { kind, item } = entry
    const [pending, working, newReply] = flags[i]
    const asks = kind !== 'agent' && waitsOf(roster, kind === 'bot' ? { botId: item.id } : { roomId: item.id }).any
    const board = kind === 'room' ? progress(item) : null
    if (board?.visible) boards.set(item.id, board)
    if (asks || pending || board?.attention) sections[0].push(entry)
    else if (working || running.has(item.id)) sections[1].push(entry)
    else if (board?.visible) sections[2].push(entry)
    else if (newReply || completions[i] || markedUnread[item.id]) sections[3].push(entry)
  })
  const titles = [label('Needs you', '等你处理'), t('Working'), t('Task board'), t('Unread activity')]
  return h('div', { className: 'bt-list hv-activity', 'aria-label': label('Activity', '动态') },
    sections.every(s => !s.length) ? h('div', { className: 'hv-empty', role: 'status' },
      roster.inbox?.count > 0
        ? h('button', { type:'button', className:'bt-soft bt-soft-sm', onClick:() => rowProps.actions.openInbox() },
            label('Open inbox', '查看收件箱'), ' · ', roster.inbox.count)
        : label('No activity to show', '暂无动态')) : null,
    sections.map((s, i) => !s.length ? null : h('div', { key: i, className: 'hv-group', 'data-state': i },
      h('strong', null, titles[i], h('span', null, s.length)),
      s.map(e => h('div', { key:e.kind+e.item.id },
        renderSidebarEntry(e, rowProps, markedUnread),
        e.kind === 'room' && boards.has(e.item.id)
          ? h(Progress, { board:boards.get(e.item.id), roster }) : null)))))
}

function Progress({board, roster}) {
  const view = goalView(board.goal,{roster})
  const names = {active:t('In progress'),review:t('Awaiting review'),blocked:t('Blocked')}
  return h('div',{className:'hv-progress'},
    view && h('div',null,
      h('span',null,view.barLabel),
      view.count ? h('div',{className:'hv-steps','aria-label':view.barLabel},
        view.segments.map((status,i)=>h('i',{key:i,'data-step':status,title:board.goal.stages[i].title}))) : null),
    board.tasks.slice(0,3).map(task=>h('div',{key:task.id,title:task.goal},
      h('b',{'data-task':task.status},names[task.status]),
      ' · ',roster.byId?.[task.botId]?.name || t('a Bot'),
      h('div',null,task.progress || task.goal))),
    board.tasks.length>3 && h('div',null,'+',board.tasks.length-3))
}

export function HiveTools({ actions, roster }) {
  const [team, setTeam] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const saving = useRef(false)
  useEffect(() => {
    let current = true
    const sync = () => actions.folders().then(info => {
      if (current && !saving.current) setTeam(info.team)
    }).catch(e => { if (current) setError(e.message) })
    sync()
    window.addEventListener('hive-workspace', sync)
    return () => { current = false; window.removeEventListener('hive-workspace', sync) }
  }, [actions])
  const run = task => Promise.resolve(task).catch(e => setError(e.message))
  const pick = path => {
    if (!path || saving.current || roster.readOnly || path === team) return
    saving.current = true
    setBusy(true)
    setError('')
    return run(actions.setTeamWorkspace(path).then(({ team }) => {
      setTeam(team)
      globalThis.dsBotApp?.teamWorkspaceChanged?.(team)
    }).finally(() => { saving.current = false; setBusy(false) }))
  }
  const computer = roster.computer
  const state = !computer?.enabled ? 'off' : computer.provider?.state ?? 'loading'
  const status = { off: t('Off'), ready: t('Ready'), loading: label('Starting', '启动中'),
    unsupported: label('Unavailable', '不可用') }[state] ?? label('Check', '待检查')
  return h('div', { className: 'hv-tools' },
    h('div', { className: 'hv-folder' }, h(FolderIcon), team
      ? h(FolderMenu, { value: team, team: true, actions, run, onPick: pick, disabled: busy || !!roster.readOnly })
      : h('span', null, t('Team workspace'))),
    error ? h('div', { className: 'bt-error', role: 'alert' }, error) : null,
    h('button', { type: 'button', className: 'hv-computer', onClick: () => actions.openSettings('computer') },
      h(ComputerUseIcon), t('Computer use'), h('span', { 'data-state': state }, status)))
}
