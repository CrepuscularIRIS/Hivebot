import { CallSwitch } from './native-calls.js'
import { createElement as h, useState, useEffect, useRef } from 'react'
import { language, t } from './i18n.js'
import { MonitorIcon, ChevronRightIcon, WaveIcon } from './icons.js'
import { currentPart } from './text.js'

const l = (en, zh) => language().startsWith('zh') ? zh : en
const button = (label, onClick, props) => h('button', { type: 'button', className: 'bt-soft bt-soft-sm', onClick, ...props }, label)

export function MemberComputer({ roster, actions, bot }) {
  const [chosen, choose] = useState('')
  const selected = roster.bots.find(b => b.id === chosen) ?? bot
  if (!selected || roster.readOnly) return null
  return h('div', { className: 'hv-member', 'data-hive-member': selected.id },
    roster.bots.length > 1 ? h('select', { value: selected.id, 'aria-label': l('Choose a Bot', '选择成员'),
      onChange: e => choose(e.target.value) }, roster.bots.map(b => h('option', { key: b.id, value: b.id }, b.name))) : null,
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

export function NativePanel({ bot, roster, actions, children }) {
  const on = roster.computer?.enabled === true
  const provider = roster.computer?.provider?.state
  const ready = on && provider === 'ready'
  const hint = roster.computer?.provider?.reason === 'builtin-off'
    ? l('Enable built-in computer use in DSH, then retry.', '在 DSH 中启用内置电脑操控后重试。')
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
    h('span', { className: 'hv-provider', 'data-ready': ready && level !== 'off' },
      !on ? l('Computer use is off', '电脑操控已关闭') :
      (ready ? t('Ready') : l('Provider not ready', '驱动未就绪')) + ' · ' + t(labels[level] ?? 'Off')),
    on && !ready && hint ? h('small', { className:'hv-provider', role:'status' }, hint) : null,
    h(WindowPreview, { key: bot.id }),
    on ? children : null)
}
