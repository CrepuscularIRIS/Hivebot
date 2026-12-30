import { Dialog } from './ui/dialog.js'
import { SelectMenu } from './ui/controls.js'
import { WorkingFolders } from './folder-menu.js'
import { CallSwitch } from './native-calls.js'
import { createElement as h, useState, useEffect, useRef, useImperativeHandle } from 'react'
import { createPortal } from 'react-dom'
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
    h(CallSwitch, {bot:selected, actions},
    button([h(WaveIcon, { key: 'wave' }), l('Voice chat', '语音通话')],
      () => actions.openVoice(currentPart(selected)), { 'data-hive-open': 'voice' })))
}

// Expand the member panel, so the same DS Bot controls and approvals remain
// available. A preview never grants access, stops a Bot or hands control back.
function WindowPreview({ panel, controller, dock }) {
  const [phase, setPhase] = useState('idle')
  const [expanded, setExpanded] = useState(false)
  const [screenError, setScreenError] = useState(false)
  const stream = useRef(null)
  const choosing = useRef(false)
  const generation = useRef(0)
  const video = useRef(null)
  const toggle = useRef(null)
  const active = phase === 'live' || phase === 'starting'
  useEffect(() => {
    if (phase === 'live') video.current?.scrollIntoView({ block:'nearest', container:'nearest' })
  }, [phase, expanded])
  const leave = async target => {
    if (!target || document.fullscreenElement !== target) return
    try { await document.exitFullscreen() }
    catch { if (document.fullscreenElement === target) setScreenError(true) }
  }
  const stop = (target = panel.current) => {
    generation.current++
    if (choosing.current) {
      choosing.current = false
      window.dsBotApp?.cancelWindowChoice?.()
    }
    stream.current?.getTracks().forEach(track => track.stop())
    stream.current = null
    if (video.current) video.current.srcObject = null
    setPhase('idle')
    setScreenError(false)
    void leave(target)
  }
  useImperativeHandle(controller, () => ({ stop: () => stop() }))
  useEffect(() => {
    const target = panel.current
    const visibility = () => { if (document.hidden) stop(target) }
    const resize = () => {
      const full = document.fullscreenElement === target
      if (full && (!stream.current || document.hidden)) { void leave(target); return }
      setExpanded(full)
      setScreenError(false)
      if (full) toggle.current?.focus({ preventScroll: true })
    }
    const escape = e => {
      if (e.key !== 'Escape' || e.isComposing || document.fullscreenElement !== target) return
      e.stopPropagation()
      e.preventDefault()
      void leave(target)
    }
    document.addEventListener('visibilitychange', visibility)
    document.addEventListener('fullscreenchange', resize)
    window.addEventListener('keydown', escape, true)
    return () => {
      document.removeEventListener('visibilitychange', visibility)
      document.removeEventListener('fullscreenchange', resize)
      window.removeEventListener('keydown', escape, true)
      stop(target)
    }
  }, [])
  async function expand() {
    const target = panel.current
    if (!target || !stream.current || phase !== 'live') return
    if (document.fullscreenElement === target) return leave(target)
    const id = generation.current
    try {
      await target.requestFullscreen()
      if (id !== generation.current || document.hidden) await leave(target)
    } catch {
      if (id === generation.current) setScreenError(true)
    }
  }
  async function open() {
    if (choosing.current || stream.current) return
    const id = ++generation.current
    choosing.current = true
    setPhase('pending')
    try {
      const selected = await navigator.mediaDevices.getDisplayMedia({ audio: false, video: { frameRate: { ideal: 10, max: 15 } } })
      if (id === generation.current) choosing.current = false
      if (id !== generation.current || document.hidden) {
        selected.getTracks().forEach(track => track.stop())
        if (id === generation.current) stop()
        return
      }
      stream.current = selected
      const track = selected.getVideoTracks()[0]
      if (!track || track.readyState === 'ended') throw Error('Window closed')
      track.onended = () => { if (id === generation.current) stop() }
      // Capture already exists while Chromium is waiting for the first frame.
      setPhase('starting')
      video.current.srcObject = selected
      await video.current.play()
      if (id === generation.current) setPhase('live')
    } catch {
      if (id === generation.current) { choosing.current = false; stop(); setPhase('cancelled') }
    }
  }
  return h('div', { className: 'hv-window', 'data-view': phase },
    h('video', { ref: video, muted: true, playsInline: true, hidden: phase !== 'live', onDoubleClick: expand }),
    active ? dock && createPortal(h('div', { className: 'hv-window-row' },
      h('span', { role:'status' }, phase === 'starting' ? l('Starting…', '加载中…') : l('Local preview · no new access', '本机预览 · 未新增授权')),
      button(expanded ? l('Exit full screen', '退出全屏') : l('Full screen', '全屏'), expand, { ref: toggle, disabled: phase !== 'live' }),
      button(l('Stop preview', '结束预览'), () => stop())), dock) :
      phase === 'pending'
        ? button(l('Cancel selection','取消选择'), () => stop(), { 'data-hive-cancel-preview': '' })
        : button(l('Preview a window', '预览窗口'), open, { 'data-hive-preview': '' }),
    screenError && h('small', { role: 'alert' }, l('Full screen unavailable. Try again or press Esc.', '全屏切换失败，请重试或按 Esc。')),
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
function PendingAccess({bot,roster,actions,asks,stopPreview}) {
  const targets=new Map()
  for(const ask of asks) {
    const room=ask.roomId===undefined?null:roster.roomsById?.[ask.roomId]
    if(ask.roomId!==undefined && (!room?.members?.includes(bot.id)||room.hiveArchive)) continue
    targets.set(ask.roomId??bot.id,room?.name??bot.name)
  }
  return [...targets].map(([id,name])=>button(
    l('Review in ','前往审批 · ')+name,()=>{
      stopPreview()
      actions.closeOverlay()
      actions.openSession(id)
      if(id!==bot.id) actions.openApproval(id)
    },{key:id,'data-hive-review':id,className:'bt-soft bt-soft-sm hv-review-access'}))
}

function TemporaryAccess({bot, count, actions}) {
  const [busy,setBusy]=useState(false)
  const [failed,setFailed]=useState(false)
  async function clear() {
    if (busy) return
    setBusy(true)
    setFailed(false)
    try { await actions.clearTemporaryAccess(bot.id) }
    catch { setFailed(true) }
    finally { setBusy(false) }
  }
  return h('div',{className:'hv-session-access'},
    h('div',{className:'hv-window-row'},
      h('strong',null,l('Temporary','临时授权'),' · ',
        l(count+' conversation'+(count===1?'':'s'),count+' 个会话')),
      button(l('Clear','清除'),clear,{disabled:busy,'data-hive-clear-access':bot.id,
        'aria-label':l('Clear temporary access for ','清除此成员的临时授权 · ')+bot.name})),
    h('small',null,l('Clearing cancels this Bot’s current computer actions and requests. Always-allowed apps stay allowed.',
      '清除会取消此成员当前的电脑操作和待审批请求。已选「一直允许」的应用不受影响。')),
    failed&&h('small',{role:'alert'},l('Check permissions and retry.','请核对权限后重试。')))
}

// This dialog only formats a task for a practice window created separately by
// the recipient. It never enumerates apps, enables Computer Use or sends chat.
function PracticeGuide({name,available,viewOnly,existingAccess,hint,close}){
  const [value,type]=useState('')
  const [copied,mark]=useState(null)
  const [mode,setMode]=useState(viewOnly?'inspect':'direct')
  const [copying,setCopying]=useState(false)
  const taskBox=useRef(null)
  const match=/^(?:Hivebot Check )?([1-9][0-9]{0,9})$/.exec(value.trim())
  const pid=match&&Number(match[1])<=4294967295?match[1]:''
  const inspect=mode==='inspect'
  // An existing app or conversation grant can return a screenshot without
  // asking. Never silently switch a blocked inspection to a click task.
  const blocked=inspect&&existingAccess
  const choices=[['inspect',l('Inspect only','仅查看')]]
  if(!viewOnly){
    choices.push(['direct',l('Direct chat','私聊任务')])
    if(name==='Desktop')choices.push(['group',l('Group delegation','群聊派工')])
  }
  const delegate=mode==='group'&&name==='Desktop'?l(
    'Lead, delegate the following task unchanged to Desktop. Have Desktop report the result in this group. ',
    '请 Lead 将下列任务原样派给 Desktop，由 Desktop 在本群回报结果。'):''
  const target=l(
    'Use Computer Use to list windows for PID '+pid+' only. Require one exact match for "Hivebot Check '+pid+'". ',
    '只用电脑操控工具列出 PID '+pid+' 的窗口。要求恰好一个窗口的标题完全匹配「Hivebot Check '+pid+'」。')
  const prompt=!blocked&&pid&&delegate+target+(inspect?l(
    'Request a view of that window only. If denied or unavailable, stop. No clicks, typing, commands, retries or other windows.',
    '只申请查看该窗口。被拒绝或不可用时立即停止。不要点击、输入、执行命令、重试或访问其他窗口。'):l(
    'Keep the same window_id. Click Verify once in the background, then read the updated title and reply with its HIVE code. Stop on failure. No retries, foreground input, commands or other windows.',
    '始终使用同一 window_id。后台点一次 Verify，再读新标题，只回复其中的 HIVE 回执。失败就停止，不要重试点击、切到前台、执行命令或访问其他窗口。'))
  const copy=async()=>{
    if(!prompt||copying)return
    setCopying(true)
    try{await navigator.clipboard.writeText(prompt);mark(prompt)}
    catch{mark(false)}
    finally{setCopying(false)}
  }
  // Keep the review text in view on short screens without stealing input focus.
  const hasTask=available&&!!prompt
  useEffect(()=>{
    if(hasTask)taskBox.current?.scrollIntoView({block:'nearest'})
  },[hasTask,mode])
  const label=l('Test Computer Use','验证电脑操控')
  return h(Dialog,{variant:'modal',portal:true,focusTrap:true,title:label,label,width:'min(500px,94vw)',onClose:close},
    h('section',{className:'hv-practice'},
      h('div',{className:'hv-input-body'},
        h('strong',null,l('1   Check the driver','1　检查驱动')),
        h('p',null,l('Exit the tray first. In Hivebot-Native.cmd use D to check for PASS CU, C to test a click without a model, or I to repair a missing driver.',
          '退出托盘，用 Hivebot-Native.cmd 按 D 查找 PASS CU。按 C 可免模型验证点击。缺少驱动时按 I 修复。')),
        h('strong',null,l('2   Practice with ','2　练习成员 · '),name),
        h('p',null,l('On an isolated test desktop, close other Python apps. Start your team with S, then reopen the launcher and press B for a five-minute practice window. Never click Verify yourself.',
          '请在隔离测试桌面关闭其他 Python 应用。按 S 启动团队，再打开一次启动器，按 B 打开五分钟练习窗。请勿手动点击 Verify。')),
        !available?h('p',{role:'status'},hint||l('Check the Computer Use switch and Bot permissions. Choose Background for this test.',
          '请在「操控权限」核对总开关和成员权限，练习时使用「后台操作」。')):
        h('div',null,
          (choices.length>1||blocked)&&h('div',{className:'hv-practice-mode',role:'group','aria-label':l('Task format','任务格式')},
            choices.map(([id,text])=>
              button(text,()=>{setMode(id);mark(null)},{key:id,disabled:copying||(id==='inspect'&&existingAccess),'aria-pressed':mode===id}))),
          h('input',{className:'bt-input',value,disabled:copying||blocked,'aria-label':l('Practice window title','练习窗标题'),
            placeholder:l('Enter Hivebot Check and its number','输入 Hivebot Check 及标题中的数字'),
            onChange:e=>{type(e.target.value);mark(null)}}),
          value&&!pid&&h('p',{role:'alert'},l('Enter the initial window title or its numeric PID.','请输入练习窗初始标题或其中的进程编号。')),
          prompt&&h('textarea',{ref:taskBox,className:'bt-input',readOnly:true,value:prompt,rows:5,'aria-label':l('Practice task','练习任务')}),
          copied===false&&h('p',{role:'alert'},l('Select and copy the task manually.','请选中上方任务并手动复制。'))),
        h('strong',null,inspect?l('3   Check the refusal','3　核对拒绝结果'):l('3   Compare the receipt','3　核对回执')),
        !blocked&&h('p',null,inspect?l('Deny the request in direct chat. Check that no screenshot was returned and the window title stayed unchanged. Do not retry in this chat.',
          '在成员私聊中拒绝请求，确认没有返回截图且窗口标题未变。不要在该私聊重试。'):l('Check the Bot and Python app before approving this conversation. Match HIVE and six digits in the reply and title. REPEATED means failure. Clear temporary access afterwards.',
          '确认成员和 Python 应用，只选「本次会话」。回复须与标题中的 HIVE 六位回执一致，REPEATED 表示重复点击。结束后清除临时授权。'))),
      available&&h('small',null,
        existingAccess&&h('span',{role:'status','data-hive-inspect-blocked':''},
          l('Inspect only blocked. Clear temporary access and revoke always-allowed apps in this Bot’s settings first. ',
            '仅查看练习已停用。请先清除临时授权，并在该成员设置中撤销一直允许的应用。')),
        !blocked&&(inspect?l('For a refusal test, deny access in direct chat.','拒绝练习时，请在成员私聊点拒绝。'):delegate?l('Paste in the group with Lead and Desktop.','请自行粘贴到 Lead 与 Desktop 所在群。'):l('Paste in the selected Bot’s chat.','请自行粘贴到成员私聊。')),
        l(' Your model may receive the image.','模型可能收到窗口图像。')),
      h('div',{className:'hv-paper-actions'},button(l('Close','关闭'),close),
        available&&button(prompt&&copied===prompt?l('Copied','已复制'):l('Copy task','复制任务'),copy,{disabled:!prompt||copying,'data-primary':true}))))
}

export function NativePanel({ bot, roster, actions, ComputerView, useComputer }) {
  const panel = useRef(null)
  // Mount DS Bot's single action row outside the scrolling history. Keep the
  // same buttons, handlers and focus target in drawer and full-screen modes.
  const [guide,showGuide]=useState(false)
  const [footer, setFooter] = useState(null)
  const [previewDock, setPreviewDock] = useState(null)
  const preview = useRef(null)
  const stopPreview = () => preview.current?.stop()
  const settings = (...args) => {
    stopPreview()
    actions.openSettings(...args)
  }
  const live=useComputer(map=>map)
  const entry=live.bots?.[bot.id]
  const asks=Object.values(live.asks??{}).filter(ask=>ask.botId===bot.id)
  const taken=entry?.state==='user'
  const waiting=asks.length>0 || entry?.state==='waiting'

  useEffect(()=>{showGuide(false)},[bot.id,waiting,taken])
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
  const existingAccess = entry?.temporarySessions > 0 ||
    [bot.computer, roster.computer?.bots?.[bot.id]].some(c=>Object.keys(c?.apps??{}).length>0)
  const labels = { off: 'Off', view: 'View only', background: 'Background', foreground: 'Foreground', full: 'Full access' }
  const body = h('div',{className:'hv-panel-scroll'},
    h('div', { className: 'hv-window-row' },
      h('strong', { title: bot.name }, bot.name, ' · Windows'),
      !roster.readOnly&&!waiting&&!taken&&button(l('Test guide','验证方法'),()=>showGuide(true),{'data-cu-guide':''}),
      button(l('Permissions', '操控权限'), () => settings('computer'))),
    guide&&!roster.readOnly&&!waiting&&!taken&&h(PracticeGuide,{key:['guide',bot.id,ready,level].join(':'),name:bot.name,
      available:ready&&(level==='background'||level==='view'),viewOnly:level==='view',existingAccess,
      hint:on&&!ready?hint:null,close:()=>showGuide(false)}),
    h('span', { className: 'hv-provider', 'aria-live':'polite', 'data-waiting':on && !taken && waiting || undefined,
      'data-ready': ready && level !== 'off' && !taken && !waiting },
      !on ? l('Computer use is off', '电脑操控已关闭') :
      level === 'off' ? l('Computer access off for this Bot','此成员的电脑访问已关闭') :
      taken ? t('You have the computer') :
      asks.length ? l('Waiting for app approval','等待应用访问审批') :
      waiting ? t('Waiting for you') :
      (ready ? t('Ready') : l('Provider not ready', '驱动未就绪')) + ' · ' + t(labels[level] ?? 'Off')),
    on && !taken && !roster.readOnly && asks.length>0 && h(PendingAccess,{bot,roster,actions,asks,stopPreview}),
    on && !roster.readOnly && entry?.temporarySessions>0 &&
      h(TemporaryAccess,{key:'access:'+bot.id,bot,count:entry.temporarySessions,actions}),
    on && !ready && hint ? h('small', { className:'hv-provider', role:'status' }, hint) : null,
    on && !ready && (disabledInEngine || provider==='occupied') &&
      button(l('Engine plugins','引擎插件'),()=>settings('plugins','dsh')),
    h(WindowPreview, { key: bot.id, panel, controller: preview, dock: previewDock }),
    actions.openBrowser&&button(l('Open member browser','打开成员浏览器'),()=>actions.openBrowser(bot.id), { 'data-hive-browser': '' }),
    h(Folders,{bot,roster,actions}),
    on && footer ? h(ComputerView, {bot, actions, hooks:{useComputer},dock:row=>createPortal(row,footer)}) : null)
  return h('section', { ref: panel, className: 'hv-native-panel', 'data-hive-panel': bot.id },
    body, h('div',{ref:setPreviewDock,className:'hv-preview-dock'}),
    h('div',{ref:setFooter,className:'hv-control-dock'}))
}
