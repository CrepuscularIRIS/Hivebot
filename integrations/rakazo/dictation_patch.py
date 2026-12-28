"""Use DS-Bot's recorder, provider, permission and draft paths."""
import shutil
from pathlib import Path


def apply(client, change):
    shutil.copy(Path(__file__).with_name('hold-dictation.mjs'), client)
    change(client / 'services-settings.js',
           ("import { hostText, t } from './i18n.js'", """import { hostText, t, language } from './i18n.js'
import { readHold, writeHold, followHold } from './hold-dictation.mjs'

function HoldSetting({Row,Switch,readOnly}) {
  const zh=language().startsWith('zh')
  const label=zh?'按住说话':'Hold to dictate'
  const [on,setOn]=useState(readHold)
  const [failed,setFailed]=useState(false)
  useEffect(()=>followHold(setOn),[])
  return h(Row,{label,hint:failed
    ? (zh?'无法保存，请检查本地存储。':'Could not save. Check local storage.')
    : (zh?'按住麦克风说话，松开转写到草稿。上滑锁定，Esc 取消。':'Hold the mic and release to add to the draft. Slide up to lock. Esc cancels.')},
    h(Switch,{label,on,disabled:readOnly,onChange:value=>setFailed(!writeHold(value))}))
}"""),
           ("      h(Row, { label: t('Speech recognition')", """      h(HoldSetting,{Row,Switch,readOnly}),
      h(Row, { label: t('Speech recognition')"""))
    change(client / 'composer.js',
           ("      if (browserDictationUsable()) {\n        dictation.start()", "      if (!hold && browserDictationUsable()) {\n        dictation.start()"),
           ("          if (browserDictationUsable()) {\n            dictation.start()", "          if (!hold && browserDictationUsable()) {\n            dictation.start()"),
           ("import { t } from './i18n.js'", """import { t, language } from './i18n.js'
import { readHold, followHold, trackHold } from './hold-dictation.mjs'"""),
           ('  const hostGen = useRef(0)', """  const hostGen = useRef(0)
  const [hold,setHold]=useState(readHold)
  const [gesture,setGesture]=useState('')
  const tracker=useRef(undefined)
  const zh=language().startsWith('zh')
  const holdTitle=zh?'按住说话':'Hold to dictate'
  useEffect(()=>followHold(setHold),[])
  const dropHold=()=>{
    tracker.current?.()
    tracker.current=undefined
    if(mounted.current)setGesture('')
  }"""),
           ('  const cancelHostDictation = () => {', """  const cancelHostDictation = () => {
    dropHold()"""),
           ('  const finishHostDictation = (limitReached = false) => {', """  // Never insert a late result into another chat. Invalidate pending
  // catalog and permission requests even before the recording bar is visible.
  useLayoutEffect(()=>()=>cancelHostDictation(),[sessionId,hold])
  const finishHostDictation = (limitReached = false) => {
    dropHold()"""),
           ('          const at = inputActions.captureInsertion()\n          const area', """          const at = hold ? null : inputActions.captureInsertion()
          const area"""),
           ("          const beforeChar = at && at.start > 0 ? value[at.start - 1] ?? '' : ''", """          const beforeChar = hold ? value.at(-1) ?? '' : at && at.start > 0 ? value[at.start - 1] ?? '' : ''"""),
           ('        if (mounted.current) setHostBusy(false)', '        if (mounted.current && !ctl.signal.aborted) setHostBusy(false)'),
           ("      .finally(() => { if (mounted.current && hostGen.current === gen) setHostBusy(false) })", """      .finally(() => {
        if (!mounted.current || hostGen.current!==gen)return
        if(!hostCapture.current)dropHold()
        setHostBusy(false)
      })
    return true
  }
  const startHold = event => {
    if(event.button!==0 || event.isPrimary===false || disabled || hostBusy || tracker.current)return
    event.preventDefault()
    if(!toggleMic())return
    setGesture('held')
    tracker.current=trackHold(window,event,kind=>{
      if(kind==='finish' && hostCapture.current)return finishHostDictation()
      cancelHostDictation()
      if(kind==='tap')actions.notice?.(zh?'按住麦克风说话，松开转写到草稿。':'Hold the mic, then release to add to your draft.')
      if(kind==='finish')actions.notice?.(zh?'麦克风尚未就绪，请重试。':'Microphone was not ready. Try again.')
    },()=>setGesture('locked'))"""),
           ("        h('span', { className: 'bt-rec-time' }, formatDictationTime(elapsedSec)),", """        hold && h('span',{className:'hv-dictation-hint'},gesture==='held'?
          (zh?'↑ 锁定':'↑ Lock'):(zh?'已锁定':'Locked')),
        h('span', { className: 'bt-rec-time' }, formatDictationTime(elapsedSec)),"""),
           ("          onMouseDown: keepComposerFocus, onClick: toggleMic,", """          ...(hold?{
            title:hostBusy?t('Transcribing…'):holdTitle,
            'aria-label':hostBusy?t('Transcribing…'):holdTitle,
            style:{touchAction:'none'},
            onPointerDown:startHold,
            onContextMenu:event=>event.preventDefault(),
            onClick:event=>{if(event.detail===0)toggleMic()},
          }:{onMouseDown:keepComposerFocus,onClick:toggleMic}),"""))
    change(client / 'styles.js',
           ('.bt-rec-time{font-size:', """.hv-dictation-hint{font-size:11.5px;font-weight:500;color:var(--bt-ink-2);white-space:nowrap}
.bt-rec-time{font-size:"""))
