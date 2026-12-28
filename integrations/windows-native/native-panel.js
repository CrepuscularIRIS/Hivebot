import { SelectMenu } from './ui/controls.js'
import { WorkingFolders } from './folder-menu.js'
import { CallSwitch } from './native-calls.js'
import { createElement as h, useState, useEffect, useRef } from 'react'
import { language, t } from './i18n.js'
import { MonitorIcon, ChevronRightIcon, WaveIcon } from './icons.js'
import { currentPart } from './text.js'

const l = (en, zh) => language().startsWith('zh') ? zh : en
const button = (label, onClick, props) => h('button', { type: 'button', className: 'bt-soft bt-soft-sm', onClick, ...props }, label)

export function MemberComputer({ roster, actions, bot:selected, choose }) {
  if (!selected || roster.readOnly) return null
  return h('div', { className: 'hv-member', 'data-hive-member': selected.id },
    roster.bots.length > 1 ? h(SelectMenu, { value: selected.id, 'aria-label': l('Choose a Bot', '选择成员'),
      onChange: choose, options: roster.bots.map(b => ({ value: b.id, label: b.name })) }) : null,
    button([h(MonitorIcon, { key: 'screen' }), h('span', { key: 'name' }, selected.name),
      h('small', { key: 'label' }, l('Open computer', '进入电脑')), h(ChevronRightIcon, { key: 'go' })],
    () => { actions.setLeftDrawer?.(false); actions.showDetails(selected.id, 'computer') },
    { className: 'hv-member-open', 'data-hive-open': 'computer' }),
    button([h(WaveIcon, { key: 'wave' }), l('Voice chat', '语音通话')],
      () => actions.openVoice(currentPart(selected)), { 'data-hive-open': 'voice' }),
    h(CallSwitch, {bot:selected, actions}))
}

function WindowPreview() {
  const [phase, setPhase] = useState('idle')
  const stream = useRef(null)
  const generation = useRef(0)
  const video = useRef(null)
  const stop = () => {
    generation.current++
    stream.current?.getTracks().forEach(track => track.stop())
    stream.current = null
    if (video.current) video.current.srcObject = null
    setPhase('idle')
  }
  useEffect(() => {
    const changed = () => { if (document.hidden) stop() }
    document.addEventListener('visibilitychange', changed)
    return () => { document.removeEventListener('visibilitychange', changed); stop() }
  }, [])
  async function open() {
    const id = ++generation.current
    setPhase('pending')
    try {
      const selected = await navigator.mediaDevices.getDisplayMedia({ audio: false, video: { frameRate: { ideal: 10, max: 15 } } })
      if (id !== generation.current || document.hidden) {
        selected.getTracks().forEach(track => track.stop())
        return
      }
      stream.current = selected
      selected.getVideoTracks()[0].onended = () => { if (id === generation.current) stop() }
      video.current.srcObject = selected
      await video.current.play()
      if (id === generation.current) setPhase('live')
    } catch {
      if (id === generation.current) { stop(); setPhase('cancelled') }
    }
  }
  return h('div', { className: 'hv-window', 'data-view': phase },
    h('video', { ref: video, muted: true, playsInline: true, hidden: phase !== 'live', onDoubleClick: () => video.current.requestFullscreen?.() }),
    phase === 'live' ? h('div', { className: 'hv-window-row' },
      button(l('Full screen', '全屏'), () => video.current.requestFullscreen?.()),
      button(l('Stop preview', '结束预览'), stop)) :
      button(phase === 'pending' ? l('Choosing…', '选择中…') : l('Preview a window', '预览窗口'), open,
        { disabled: phase === 'pending', 'data-hive-preview': '' }),
    h('small', { role: 'status' }, phase === 'cancelled' ? l('No window shared. Choose again to retry.', '未选择可用窗口，可重新选择。') :
      l('Local view only. This does not grant Bot access.', '仅在本机查看。预览不会授权 Bot。')))
}

function Folders({bot,roster,actions}) {
  const [scope,pick]=useState('')
  const [error,warn]=useState('')
  const groups=(roster.rooms??[]).filter(r=>!r.hiveArchive&&r.members?.includes(bot.id))
  const group=groups.find(r=>r.id===scope)
  const owner=group??bot
  const run=task=>Promise.resolve(task).then(result=>{warn('');return result},err=>{
    warn(err?.message||l('Reopen the folder picker.','请重新打开文件夹选择器。'))
  })
  const label=l('Folder scope','工作区范围')
  return h('details',{className:'hv-folders'},
    h('summary',null,l('Working folders','工作文件夹')),
    h(SelectMenu,{'aria-label':label,value:group?.id??'',onChange:value=>{warn('');pick(value)},
      options:[{value:'',label:(bot.private?l('Private','私有'):l('Member','成员'))+' · '+bot.name},
        ...groups.map(r=>({value:r.id,label:l('Team','团队')+' · '+r.name}))]}),
    h('small',null,group ? l('Shared in this group. To stop sharing, restore each Bot’s own folder.','此群共享。恢复为各成员自己的文件夹可停止共享。'):
      l('Used outside group overrides. A folder does not isolate the Windows desktop.','在未指定群工作目录时使用。目录不隔离 Windows 桌面。')),
    h(WorkingFolders,{key:owner.id,workDir:owner.workDir,extraDirs:owner.extraDirs,group:!!group,
      multiple:!!group||bot.private!==true,compact:true,wide:true,actions,run,disabled:!!roster.readOnly,
      onChange:patch=>run(group?actions.updateRoom(group.id,patch):actions.updateBot(bot.id,patch))}),
    button(l('Open files · ','打开文件 · ')+owner.name,()=>{
      actions.openSession(owner.id)
      actions.openFiles()
    },{disabled:!actions.canOpenFiles?.(),'data-hive-files':owner.id}),
    group&&group.workDir&&button(l('Stop sharing folder','停止共享目录'),
      ()=>run(actions.updateRoom(group.id,{workDir:'',extraDirs:[]})),{disabled:!!roster.readOnly}),
    error&&h('small',{role:'alert'},error))
}

// Match DS Bot Inbox routing. Open the original approval, never answer it here.
function PendingAccess({bot,roster,actions,asks}) {
  const targets=new Map()
  for(const ask of asks) {
    const room=ask.roomId===undefined?null:roster.roomsById?.[ask.roomId]
    if(ask.roomId!==undefined && (!room?.members?.includes(bot.id)||room.hiveArchive)) continue
    targets.set(ask.roomId??bot.id,room?.name??bot.name)
  }
  return [...targets].map(([id,name])=>button(
    l('Review in ','前往审批 · ')+name,()=>{
      actions.closeOverlay()
      actions.openSession(id)
      if(id!==bot.id) actions.openApproval(id)
    },{key:id,'data-hive-review':id,className:'bt-soft bt-soft-sm hv-review-access'}))
}

export function NativePanel({ bot, roster, actions, children, useComputer }) {
  const live=useComputer(map=>map)
  const entry=live.bots?.[bot.id]
  const asks=Object.values(live.asks??{}).filter(ask=>ask.botId===bot.id)
  const taken=entry?.state==='user'
  const waiting=asks.length>0 || entry?.state==='waiting'

  const on = roster.computer?.enabled === true
  const provider = roster.computer?.provider?.state
  const ready = on && provider === 'ready'
  const disabledInEngine = roster.computer?.provider?.reason === 'builtin-off'
  const hint = disabledInEngine
    ? l('Open Engine plugins → Built-in plugin settings → Computer use. Enable it, then retry under Permissions.',
        '打开引擎插件 → 内置插件设置 → 电脑操控，启用后回到操控权限重试。')
    : ({
        loading: l('Loading the driver…', '正在载入驱动…'),
        occupied: l('Another provider is active. Check DSH plugins before retrying.', '其他插件正占用操控服务，请先核对 DSH 插件，再重试。'),
        unsupported: l('Check that this is Windows x64 Native.', '请检查当前应用是否为 Windows x64 原生版。'),
        missing: l('Driver missing. Quit and run Hivebot-Native.cmd → I to repair.', '缺少驱动。退出后用 Hivebot-Native.cmd → I 修复。'),
        error: l('Retry under Permissions. If it still fails, quit and run Hivebot-Native.cmd → D.', '请在操控权限里重试。若仍失败，退出后用 Hivebot-Native.cmd → D 自检。')
      })[provider]
  const level = bot.computer?.level ?? 'background'
  const labels = { off: 'Off', view: 'View only', background: 'Background', foreground: 'Foreground', full: 'Full access' }
  return h('section', { className: 'hv-native-panel', 'data-hive-panel': bot.id },
    h('div', { className: 'hv-window-row' },
      h('strong', null, bot.name, ' · Windows'),
      button(l('Permissions', '操控权限'), () => actions.openSettings('computer'))),
    h('span', { className: 'hv-provider', 'data-ready': ready && level !== 'off' && !taken && !waiting },
      !on ? l('Computer use is off', '电脑操控已关闭') :
      taken ? t('You have the computer') :
      asks.length ? l('Waiting for app approval','等待应用访问审批') :
      waiting ? t('Waiting for you') :
      (ready ? t('Ready') : l('Provider not ready', '驱动未就绪')) + ' · ' + t(labels[level] ?? 'Off')),
    on && !taken && !roster.readOnly && asks.length>0 && h(PendingAccess,{bot,roster,actions,asks}),
    on && !ready && hint ? h('small', { className:'hv-provider', role:'status' }, hint) : null,
    on && !ready && (disabledInEngine || provider==='occupied') &&
      button(l('Engine plugins','引擎插件'),()=>actions.openSettings('plugins','dsh')),
    h(WindowPreview, { key: bot.id }),
    actions.openBrowser&&button(l('Open member browser','打开成员浏览器'),()=>actions.openBrowser(bot.id)),
    h(Folders,{bot,roster,actions}),
    on ? children : null)
}
