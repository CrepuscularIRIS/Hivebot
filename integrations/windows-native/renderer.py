"""Reuse the Local 4 renderer on DS-Bot's own 0.4.15 Host, without a Linux bridge."""
import shutil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'rakazo'))
from build import REV, change, patch_client


def apply(source):
    client = source/'ds-bot/src/client'
    patch_client(client)
    change(client/'team-core/actions.js',
           ("    usage: () => call('usage',",
            """    groupUsage: hiveRoomId => call('usage', { hiveRoomId, timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone }),
    usage: () => call('usage',"""))
    import board
    board.frontend(client, source/"app/ui/src", change)
    change(client/'model-menu.js',
           ("import { t } from './i18n.js'", "import { language, t } from './i18n.js'"),
           ("import { currentPart }", "import { withMembers } from './work-summary.mjs'\nimport { currentPart }"),
           ("const groups = filterModelGroups(roster.models, trimmed)",
            "const groups = filterModelGroups(withMembers(roster.models,roster.bots), trimmed)"),
           ("${model.providerName ?? ''}`.toLowerCase()",
            "${model.providerName ?? ''} ${model.hiveMembers ?? ''}`.toLowerCase()"),
           ("h('span', { className: 'bt-menu-label' }, nameOf(model)),",
            """h('span', { className: 'bt-menu-label',title:model.ref }, nameOf(model),
        model.hiveMembers && h('small',{className:'hv-model-members',title:model.hiveMembers},model.hiveMembers)),"""),
           ("placeholder: inLocal ? t('Search local agents…') : t('Search models…'),",
            """placeholder: inLocal ? t('Search local agents…') : language().startsWith('zh') ? '搜索模型、供应商或成员…'
        : language().startsWith('en') ? 'Model, provider or member…' : t('Search models…'),"""))
    # Only render the frame associated with the current member and step.
    change(client/'computer.js',
           ('  const [shot, setShot] = useState(null)', '''  const [frame, setShot] = useState(null)
  const shot = frame && frame.owner === bot.id && frame.id === entry.lastShot?.attachmentId ? frame.value : null'''),
           ('if (current) setShot(value)', 'if (current) setShot({owner:bot.id,id,value})'),
           ('  }, [entry.lastShot?.attachmentId])', '  }, [bot.id,entry.lastShot?.attachmentId])'),
           ("'data-ok': step.ok === false ? 'no' : undefined",
            """'data-ok': step.ok === false ? 'no' : step.ok === true ? 'yes' : undefined"""),
           ("        step.ok === false ? h('span', { className: 'bt-cview-step-err'",
            """        step.ok === true ? h('span',{className:'hv-step-ok'},t('Done')) : null,
        step.ok === false ? h('span', { className: 'bt-cview-step-err'"""))
    change(client/'sidebar.js',
           ("globalThis.dsBotApp?.localDesk ? h('strong', null, 'Hivebot') : h(BrandName)",
            "h('strong', { 'data-hive-native': 'windows' }, 'Hivebot')"),
           ("title:'Hivebot Local 4 · DS Bot'", "title:'Hivebot Native · DS Bot 0.4.15'"))
    change(client/'local.js',
           ("""h('small',{role:'status'},l('Hive Desk is disconnected. Open Hivebot Local with Start-Hivebot.cmd on Windows.',
        'Hive Desk 未连接。Windows 请用本地包的 Start-Hivebot.cmd 启动。'))""",
            """h('small',{'data-hive-device':'win32'},l('Windows · Access follows DS Bot permissions',
        'Windows · 操控权限由 DS Bot 管理'))"""))

    here = Path(__file__).parent
    for name in ['native-panel.js','local-speech.js','native-calls.js','call-state.mjs']:
        shutil.copy(here / name, client)
    change(source / 'app/ui/src/overlays-lazy.js',
           ("import { createPortal }", """import { Incoming } from '../../../ds-bot/src/client/native-calls.js'
import { createPortal }"""),
           ("    ui.voice ? h(OverlayBoundary, {", """    h(OverlayBoundary, { key: 'hive:calls', name: 'incoming', notify: false },
      h(Incoming, { roster, actions, voice: ui.voice })),
    ui.voice ? h(OverlayBoundary, {"""))
    # Keep the original card identity across speech recognition and redraws.
    change(client/'team-core/actions.js',
           ('openVoice: (id) => { if (id) ui.set(state => ({ ...state, voice: id, menu: null })) },',
            'openVoice: (id, hiveCall=null) => { if (id) ui.set(state => ({ ...state, voice: id, hiveCall, menu: null })) },'),
           ('state.voice ? { ...state, voice: null }','state.voice ? { ...state, voice: null, hiveCall: null }'))
    change(source/'app/ui/src/overlays-lazy.js',
           ('key: ui.voice, sessionId: ui.voice,', 'key: ui.voice, sessionId: ui.voice, incoming: ui.hiveCall,'))
    change(client/'questions.js', ('function QuestionView({','export function QuestionView({'))
    # Native microphones can disappear while the VAD is waiting. Treat that
    # as an interruption in all three consumers, never as a silent new turn.
    change(client/'speech.js',
           ('export async function openCapture() {', """import { watchMicrophone, confirmVoiceInput } from './call-state.mjs'
export async function openCapture(onLoss, beforeRecord) {"""),
           ('    audio = new AudioContext()', '''    beforeRecord?.()
    audio = new AudioContext()'''),
           ('  const chunks = []', '  let releaseInput\n  const chunks = []'),
           ('    recorder.start()', """    recorder.start()
    releaseInput = watchMicrophone(stream, recorder, () => {
      close()
      onLoss?.()
    })"""),
           ('    closed = true', '    closed = true\n    releaseInput()'),
           ('    async finish(maxSeconds) {', """    async finish(maxSeconds) {
      releaseInput()"""),
           ('  const request = { audioBase64:', """  if (typeof speech.catalog === 'function') {
    providerId = await confirmVoiceInput(catalog, selectedSpeechProvider(catalog, options), async () => {
      const next = await speechCatalog(speech, options)
      return { ...next, provider: selectedSpeechProvider(next.catalog, options) }
    }, signal)
    signal?.throwIfAborted()
  }
  const request = { audioBase64:"""))
    change(client/'composer.js',
           ("import { openCapture,", """import { microphoneLost, inputChanged, dictationBackground } from './local-speech.js'
import { openCapture,"""),
           ("  const cancelDictationRef = useRef(null)", """  useEffect(() => {
    if (hostBusy || hostListening) {
      cancelHostDictation()
      actions.notice?.(inputChanged(), { tone: 'warn' })
    }
  }, [allowDeepseekAsr])
  useEffect(() => {
    if (!hostBusy && !hostListening) return
    const onHide = () => {
      if (document.hidden && !hostAbort.current) cancelHostDictation()
    }
    document.addEventListener('visibilitychange', onHide)
    return () => document.removeEventListener('visibilitychange', onHide)
  }, [hostBusy, hostListening])
  const cancelDictationRef = useRef(null)"""),
           ("actions.notice?.(kind === 'too-long'", """actions.notice?.(kind === 'input-changed' ? inputChanged()
            : kind === 'too-long'"""),
           ('        if (!usable) {', """        // A system permission dialog may briefly blur the window. Check
        // focus at both handoffs, before requesting and before using the mic.
        const requireForeground = () => {
          if (!mounted.current || hostGen.current !== gen || document.hidden || !document.hasFocus()) {
            throw Object.assign(new Error('background'), { kind: 'background' })
          }
        }
        requireForeground()
        if (!usable) {"""),
           ('        const cap = await openCapture()', """        const cap = await openCapture(() => {
          if (!mounted.current || hostGen.current !== gen) return
          cancelHostDictation()
          actions.notice?.(microphoneLost(), { tone: 'warn' })
        }, requireForeground)"""),
           ("kind === 'blocked' ? t('Microphone access is blocked')", """kind === 'background' ? dictationBackground()
            : kind === 'disconnected' ? microphoneLost()
            : kind === 'blocked' ? t('Microphone access is blocked')"""))
    change(client/'voice.js',
           ("import { stripHeader }", """import { CallAnswer, useCallAnswer } from './native-calls.js'
import { microphoneLost, inputChanged } from './local-speech.js'
import { QuestionView } from './questions.js'
import { stripHeader }"""),
           ('function VoiceMode({ sessionId,', 'function VoiceMode({ incoming, sessionId,'),
           ('  const submit = (text) => {', """  const call = useCallAnswer({ incoming, sessionId, roster, actions, phase, setPhase, turn,
    waiting, reply, transcribeCtl, stopSpeech, setHeard, setNote })
  const submit = (text) => {
    if (call.ref) {
      setHeard(text.trim())
      setPhase('review')
      return
    }"""),
           ("const listen = phase === 'listening'", "const listen = phase === 'listening' && !call.review && !call.hold"),
           ("    void actions.send(sessionId, text.trim()).catch((error) => {", """    const sentAt = turn.current
    void actions.send(sessionId, text.trim()).catch((error) => {
      if (turn.current !== sentAt) return"""),
           ("        fail: (error) => {", """        fail: (error) => {
          if (error?.kind === 'input-changed') {
            setPhase('input-changed')
            return
          }"""),
           ("const blocked = phase === 'unsupported'", "const blocked = phase === 'input-changed' || phase === 'unsupported'"),
           ('    openCapture().then((opened) => {', """    const disconnected = () => {
      if (stopped || turn.current !== own) return
      turn.current++
      cancelAnimationFrame(frame)
      setNote(microphoneLost())
      setPhase('paused')
    }
    openCapture(disconnected).then((opened) => {"""),
           ("      if (stopped) return\n      setNote(t(CAPTURE_NOTES", """      if (stopped) return
      if (error?.kind === 'disconnected') return disconnected()
      setNote(t(CAPTURE_NOTES"""),
           ("    speechCatalog(speech, { allowDeepseekAsr }).then(", """    // A preference refresh is not consent to resume a paused recording.
    if (phase === 'listening' || phase === 'transcribing') {
      turn.current++
      transcribeCtl.current?.abort()
      setPhase('input-changed')
    }
    speechCatalog(speech, { allowDeepseekAsr }).then("""),
           ("setPhase(usable ? 'listening' : 'setup')",
            "setPhase(prev => prev === 'starting' ? (usable ? 'listening' : 'setup') : prev)"),
           ("if (live) setPhase('setup')", "if (live) setPhase(prev => prev === 'starting' ? 'setup' : prev)"),
           ("if (phase === 'paused') { setPhase('listening'); return }",
            "if (phase === 'paused') { setPhase(speech && !selectedSpeechProvider(catalog, { allowDeepseekAsr }) ? 'setup' : 'listening'); return }"),
           ("    setHeard(text)\n    if (!final)", "    if (call.review || call.hold || phase !== 'listening') return\n    setHeard(text)\n    if (!final)"),
           ("!speech && phase === 'listening' && dictation.listening", "!speech && listen && dictation.listening"),
           ("const caption = phase === 'speaking' ? said : heard", "const caption = call.ref ? '' : phase === 'speaking' ? said : heard"),
           ("phase === 'thinking' ? h(Shimmer",
            "call.review ? '' : phase === 'input-changed' ? inputChanged() : phase === 'thinking' ? h(Shimmer"),
           ("      openSetup ? h('button'", """      h(CallAnswer, {call, heard, QuestionView}),
      !call.review && openSetup ? h('button'"""),
           ("      h('button', {\n        type: 'button', className: 'bt-voice-btn',", """      !call.review && h('button', {
        type: 'button', className: 'bt-voice-btn',"""))
    marker = 'export const SIDEBAR_CSS = `'
    change(client / 'sidebar.js', (marker, marker + (here / 'native-panel.css').read_text()))
    shell = source / 'app/src'
    import local_delivery
    local_delivery.apply_notices(client, change, shelf=False)
    local_delivery.install_notices(shell, change)
    # Suppress a second in-window banner for the same incoming question.
    change(client/'notification-watcher.js',
           ("import { useNotices }", "import { willRing } from './native-calls.js'\nimport { useNotices }"),
           ('      void notices.show(', '''      if (open && kind === 'question' && willRing(id, roster, prefs)) continue
      void notices.show('''))
    shutil.copy(here / 'native-view.mjs', shell)
    change(shell / 'main.mjs',
           ("import { app, BrowserWindow,", """import { installWindowPicker } from './native-view.mjs'
import { app, desktopCapturer, BrowserWindow,"""),
           ('  mainWindow = win\n', """  mainWindow = win
  installWindowPicker({ win, origin, desktopCapturer, Menu, chinese: app.getLocale().startsWith('zh') })
"""))
    change(client / 'local.js',
           ("import { useMemo }", "import { MemberComputer } from './native-panel.js'\nimport { useMemo }"),
           ("    h('div',{className:'hv-links'},\n      link(l('Files'",
            """    h(MemberComputer,{key:sid,bot,roster,actions,choose:id=>{pickMember({id,sid});actions.openSession(id)}}),
    h('div',{className:'hv-links'},
      link(l('Files'"""))
    change(client/'local.js',
           ('  const bot=roster.bots.find(b=>currentPart(b)===sid) ?? roster.byId[roster.mainBotId]',
            """  const [member,pickMember]=useState(null)
  const bot=(member && member.sid===sid && roster.byId[member.id]) ||
    roster.bots.find(b=>currentPart(b)===sid) || roster.byId[roster.mainBotId]"""),
           ("    h('div',{className:'hv-links'},\n      link(l('Files'", """    h('small',null,l('Files and terminal · ','文件与终端 · ')+(roster.roomsById?.[sid]?.name??roster.bots.find(b=>currentPart(b)===sid)?.name??l('Open chat','当前会话'))),
    h('div',{className:'hv-links'},
      link(l('Files'"""))
    # Opening Computer can restore sidebar scroll after the member menu opens.
    # Reposition this one menu while its anchor is visible. Preserve native
    # dismissal on other scrolls or when the control leaves the viewport.
    change(client/'select-menu.js',
           ("      if (!menu.current?.contains(event.target)) close()", """      const anchor = button.current
      if (anchor?.closest('.hv-member') && event.target === anchor.closest('.hv-desk')) {
        const rect = anchor.getBoundingClientRect()
        const pane = event.target.getBoundingClientRect()
        if (rect.top >= pane.top && rect.bottom <= pane.bottom) return onResize()
      }
      if (!menu.current?.contains(event.target)) close()"""))
    # Keep the original application decision and make its scope visible.
    change(client / 'approval-card.js',
           ("import { t } from './i18n.js'", "import { t, language } from './i18n.js'"),
           ("key: 'once', label: t('This time'), variant: 'secondary'",
            """key: 'once', label: !globalThis.dsBotApp ? t('This time') : language().startsWith('zh') ? '本次会话' : language().startsWith('en') ? 'This conversation' : t('This time'),
        title: language().startsWith('zh') ? '允许此成员在本次会话中重复访问该应用' : 'Allow repeated access to this app by this Bot in this conversation',
        variant: globalThis.dsBotApp ? 'primary' : 'secondary'"""),
           ("key: 'always', label: t('Always'), variant: 'primary'",
            "key: 'always', label: t('Always'), variant: globalThis.dsBotApp ? 'secondary' : 'primary'"))
    # DS Bot's member stop cancels this Bot's direct and group work. Distinguish
    # it from closing a local video feed without changing the stop handler.
    change(client / 'computer.js',
           ('function ComputerView({ bot, actions, hooks })',
            'function ComputerView({ bot, actions, hooks, dock = node => node })'),
           ("    h('div', { className: 'bt-cview-head' },",
            "    dock(h('div', { className: 'bt-cview-head' },"),
           ("entry.app) : null),\n    shot?.dataUrl", "entry.app) : null)),\n    shot?.dataUrl"),
           ("    entry.waitingFor === 'user-idle'\n      ? h('button'", "    entry.waitingFor === 'user-idle'\n      ? dock(h('button'"),
           ("actions.computerAllowForeground(bot.id) }, t('Let it continue'))", "actions.computerAllowForeground(bot.id) }, t('Let it continue')))"),
           ("    h('div', { className: 'bt-cview-actions' },",
            "    dock(h('div', { className: 'bt-cview-actions' },"),
           ("t('Hand back'))),\n    entry.steps.length",
            "t('Hand back')))),\n    entry.steps.length"),
           ("onClick: () => void actions.computerStop(bot.id) }, t('Stop'))",
            """'data-hive-stop-bot': bot.id,
        title: language().startsWith('zh') ? '停止此成员的私聊和群聊任务，清除该成员的临时允许' : 'Stop this Bot’s direct and group work and clear its temporary access',
        onClick: () => void actions.computerStop(bot.id) },
        !globalThis.dsBotApp ? t('Stop') : language().startsWith('zh') ? '停止成员任务' : language().startsWith('en') ? 'Stop Bot tasks' : t('Stop'))"""))
    # Make the Computer tab discoverable even before activation. Preview is
    # local to the operator. Only the upstream component can issue Bot actions.
    change(client / 'details-drawer.js',
           ("import { isMainOf }", "import { NativePanel } from './native-panel.js'\nimport { isMainOf }"),
           ("startTab === 'computer' && owner && roster.computer?.enabled === true", "startTab === 'computer' && owner && !roster.readOnly"),
           ("...(bot && roster.computer?.enabled === true ? ['computer']", "...(bot && !roster.readOnly ? ['computer']"),
           ("bot && activeTab === 'computer' ? h(ComputerView, { bot, actions, hooks: { useComputer } }) : null,",
            """bot && activeTab === 'computer' ? h(NativePanel, { key: bot.id, bot, roster, actions, useComputer, ComputerView }) : null,"""))
    for name in ['point-ui.js','point.mjs','route-check.mjs','route-check-ui.js']:
        shutil.copy(here/name,client)
    # Bring the existing team window forward without taking a screenshot or
    # binding a global shortcut. Only the foreground composer can offer capture.
    change(shell/'main.mjs',
           ('  openSettings: () => { deliverToMain(IPC.openSettings) },',
            """  pointAsk: () => { deliverToMain('hive:point-ask') },
  openSettings: () => { deliverToMain(IPC.openSettings) },"""))
    change(shell/'shell.mjs',
           ("        settings: typeof options.openSettings", """        pointAsk: options.pointAsk && (() => { open(); options.pointAsk() }),
        settings: typeof options.openSettings"""))
    change(shell/'tray.mjs',
           ("image, tooltip, open, reload, settings, quit,", "image, tooltip, open, pointAsk, reload, settings, quit,"),
           ("'open', 'reloadTeam', 'settings'", "'open', 'pointAsk', 'reloadTeam', 'settings'"),
           ('    if (settings) {', """    if (pointAsk) appItems.push({
      id:'hive-point-ask', label:labelOverrides.pointAsk ?? 'Point and ask…', click:pointAsk,
    })
    if (settings) {"""))
    change(shell/'preload.cjs',
           ("'open', 'reloadTeam', 'settings'", "'open', 'pointAsk', 'reloadTeam', 'settings'"),
           ("    onOpenSettings: (run) => {", """    onPointAsk: (run) => {
      if (typeof run !== 'function') return () => {}
      const handler = () => { run() }
      ipcRenderer.on('hive:point-ask', handler)
      return () => { ipcRenderer.removeListener('hive:point-ask', handler) }
    },
    onOpenSettings: (run) => {"""))
    change(client/'tray-status.js',
           ("import { t } from './i18n.js'", "import { t, language } from './i18n.js'"),
           ("    reloadTeam: t('Reload team view'),", """    pointAsk: language().startsWith('zh') ? '指点提问…' : 'Point and ask…',
    reloadTeam: t('Reload team view'),"""))
    change(client/'notification-watcher.js',
           ("import { localeKey } from './i18n.js'", "import { localeKey, language } from './i18n.js'"),
           ("    const offSettings = shell?.onOpenSettings", """    const offPoint = shell?.onPointAsk?.(() => {
      const triggers = Array.from(document.querySelectorAll('.hv-point > button:enabled'))
        .filter(button => button.checkVisibility() && !button.closest('[inert]'))
      if (document.querySelector('[aria-modal=true], [data-bt-dialog-mask]') || triggers.length !== 1) {
        actionsRef.current?.notice?.(language().startsWith('zh') ? '请先打开一个可发送消息的聊天。' : 'Open a chat where you can send a message first.')
        return
      }
      triggers[0].click()
    })
    const offSettings = shell?.onOpenSettings"""),
           ("      if (typeof offSettings === 'function') offSettings()", """      if (typeof offPoint === 'function') offPoint()
      if (typeof offSettings === 'function') offSettings()"""))
    shutil.copy(here/'point.mjs',shell)
    change(shell/'main.mjs',
           ("import { installWindowPicker }", "import { pointPicker } from './point.mjs'\nimport { installWindowPicker }"),
           ("  ipcMain.handle(IPC.notifyStatus,", """  ipcMain.handle('hive:point-screen',pointPicker({Menu,desktopCapturer,screen,fromWindow,
    windowOf:()=>mainWindow,chinese:app.getLocale().startsWith('zh')}))
  ipcMain.handle(IPC.notifyStatus,"""))
    change(shell/'preload.cjs',('    notifyStatus: () =>',"""    cancelWindowChoice: () => ipcRenderer.send('hive:cancel-window-choice'),
    pointScreen: () => ipcRenderer.invoke('hive:point-screen'),
    notifyStatus: () =>"""))
    change(source/'app/ui/src/composer-area.js',
           ('import { ComposerPlus, ComposerVoice }',"""import { Point } from '../../../ds-bot/src/client/point-ui.js'
import { ComposerPlus, ComposerVoice }"""),
           ("          h(ComposerPlus, { sessionId, inputActions, useRoster, useWork, actions })),",
            """          h(ComposerPlus, { sessionId, inputActions, useRoster, useWork, actions }),
          h(Point, {key:sessionId, disabled, addFiles, actions})),"""))
    import pages
    pages.frontend(client,change)
    import desks
    desks.frontend(client,change)
    import plugins
    plugins.frontend(client,change)
    import subagents
    subagents.frontend(client,change)
    change(client/'computer.js',
           ("import { t } from './i18n.js'", """import { language, t } from './i18n.js'
const integrityHint = error => /\\bUIPI\\b/i.test(String(error ?? ''))
  ? (language().startsWith('zh')
      ? 'Windows 拒绝操作高权限窗口。请人工接管或改用普通权限的测试窗口，勿提权或重复点击。'
      : 'Windows blocked access to an elevated window. Take over or use a standard window. Do not elevate or repeat the click.')
  : ''"""),
           ("title: step.error }, t('failed')", "title: step.error }, integrityHint(step.error) || t('failed')"),
           ("  return first ? compactStepText(first, 140) : ''",
            "  return integrityHint(first) || (first ? compactStepText(first, 140) : '')"))
    change(client/'local.js',
           ("import { Library }","import { ModelCheck } from './route-check-ui.js'\nimport { Library }"),
           ("    !roster.readOnly&&h(Library,{actions,roster}),",
            "    !roster.readOnly&&h(Library,{actions,roster}),\n    h(ModelCheck,{roster,actions}),"))
