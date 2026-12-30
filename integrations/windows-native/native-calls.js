import {VoiceInput} from './local-speech.js'
import { createElement as h, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { createPortal } from 'react-dom'
import { language } from './i18n.js'
import { useNotifyPrefs } from './notification-watcher.js'
import { callKey, candidates, finish, followupId, nextCall } from './call-state.mjs'

const l = (en, zh) => language().startsWith('zh') ? zh : en
const storageKey = 'hivebot.calls.v1'
const listeners = new Set()
const subscribe = listener => { listeners.add(listener); return () => listeners.delete(listener) }
const read = () => {
  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey))
    if (Array.isArray(saved?.history) && Array.isArray(saved?.enabled))
      return {enabled:Object.fromEntries(saved.enabled), history:saved.history.slice(0,40), ringing:null}
  } catch {}
  return { enabled:{}, ringing:null, history:[] }
}
let data = read()
const useLog = () => useSyncExternalStore(subscribe, () => data)
const update = next => {
  if (next === data) return
  data = { ...data, ...next }
  try { sessionStorage.setItem(storageKey, JSON.stringify({enabled:Object.entries(data.enabled),history:data.history})) } catch {}
  for (const listener of listeners) listener()
}

export function willRing(id, roster, prefs) {
  const now = Date.now()
  const next = nextCall(data, candidates(roster,data.enabled,prefs,now), null, now)
  return next.ringing?.botId === id
}

export function CallSwitch({ bot, actions, children }) {
  const state = useLog()
  const prefs = useNotifyPrefs()
  const muted = !prefs.enabled || prefs.muted[bot.id]
  const labels = {
    accepted:l('Answered','已接听'),declined:l('Declined','已拒接'),missed:l('Missed','未接'),
    busy:l('Busy','通话中错过'),closed:l('Withdrawn','已撤回'),opened:l('Voice opened','已打开语音'),
    inCall:l('In-call question','通话中提问'),
  }
  const rows = state.history.filter(x=>x.botId===bot.id)
  return h('div',{className:'hv-call-config'},
    h('div',{className:'hv-voice-row'},children,!state.ringing&&h(VoiceInput,{actions})),
    h('label',null,h('input',{ type:'checkbox', 'data-hive-ring':bot.id,
      checked:!!state.enabled[bot.id],onChange:e=>update({enabled:{...data.enabled,[bot.id]:e.target.checked?Date.now():0}}) }),
      l('Call me for new questions','有新提问时呼叫我')),
    muted ? h('small',null,l('Notifications muted','当前已静音')) : null,
    h('small',null,l('Direct chats · this session only','仅私聊 · 仅本次运行')),
    rows.length ? h('details',null,h('summary',null,l('Call history','来电记录')+' · '+rows.length),
      rows.map(row=>h('button',{type:'button',key:callKey(row),className:'bt-soft bt-soft-sm',onClick:()=>actions.openSession(bot.id)},
        labels[row.result]+' · '+new Date(row.time).toLocaleTimeString())),
      h('button',{type:'button',className:'bt-soft bt-soft-sm', onClick:()=>update({history:data.history.filter(x=>x.botId!==bot.id),
        enabled:{...data.enabled,[bot.id]:data.enabled[bot.id]?Date.now():0}})},l('Clear history','清除记录'))) : null)
}

export function Incoming({ roster, actions, voice }) {
  const state = useLog()
  const prefs = useNotifyPrefs()
  const call = state.ringing
  const live = useRef(null)
  live.current = {roster, prefs, voice}
  useEffect(() => {
    if (!roster.ready) return
    const check = () => {
      const now = Date.now()
      update(nextCall(data, candidates(roster,data.enabled,prefs,now), voice, now))
    }
    check()
    if (!call) return
    const timeout = setTimeout(check, Math.max(0,call.until-Date.now()+1))
    return () => clearTimeout(timeout)
  }, [roster, prefs, voice, state])
  useEffect(() => {
    if (!call || voice || !roster.ready) return
    // Keep the OS notification owned by DS Bot. The short attention signal
    // stays inside the focused window, never opens an audio input.
    let audio
    const signal = () => {
      if (!document.hasFocus() || Date.now() >= call.until || call !== data.ringing) return
      try {
        audio ??= new AudioContext()
        const tone=audio.createOscillator(), gain=audio.createGain(), at=audio.currentTime
        tone.frequency.value=520
        gain.gain.setValueAtTime(0,at)
        gain.gain.linearRampToValueAtTime(0.045,at+0.02)
        gain.gain.linearRampToValueAtTime(0,at+0.22)
        tone.connect(gain).connect(audio.destination)
        tone.start(at)
        tone.stop(at+0.25)
      } catch {}
    }
    signal()
    const timer=setInterval(signal,5500)
    return () => {clearInterval(timer);audio?.close().catch(()=>{})}
  }, [call,voice,roster.ready])
  if (!call || voice || !roster.ready || roster.readOnly) return null
  const bot=roster.byId[call.botId]
  const q=roster.questions?.[call.part]
  if (!bot || q?.id!==call.ref) return null
  const decide = answer => {
    if (call!==data.ringing) return
    const current=live.current, now=Date.now()
    const verified=nextCall(data,candidates(current.roster,data.enabled,current.prefs,now), current.voice,now)
    if (verified.ringing!==call) return update(verified)
    update(finish(data,answer?'accepted':'declined'))
    if (answer) {
      actions.openSession(bot.id)
      actions.openVoice(call.part,call.ref)
    }
  }
  return createPortal(h('aside',{className:'hv-ring',role:'region','aria-label':l('Incoming voice call','语音来电')},
    h('strong',{role:'status'},bot.name+' · '+l('Incoming voice call','语音来电')),
    h('p',null,String(q.question).slice(0,240)),
    h('small',null,q.allowCustom === true ?
      l('Answer uses your microphone. Review the transcript before sending.',
        '接听会使用麦克风，识别后的文字由你确认再提交。') :
      l('Answer to choose an option. Your microphone will stay off.',
        '接听后可选择原问题的选项，不会打开麦克风。')),
    h('div',null,h('button',{type:'button',className:'bt-soft','data-call':'decline',onClick:()=>decide(false)},l('Decline','拒接')),
    h('button',{type:'button',className:'bt-soft','data-call':'answer',onClick:()=>decide(true)},l('Answer','接听')))),document.body)
}

// Host question IDs survive redraws and are checked again by answer-question.
// Don't associate an in-flight recording with whichever card is newest.
export function useCallAnswer({ incoming, sessionId, roster, actions, phase, setPhase, turn,
  waiting, reply, transcribeCtl, stopSpeech, setHeard, setNote }) {
  const [ref, setRef] = useState(incoming)
  const [pending, setPending] = useState(false)
  const [manual, setManual] = useState(false)
  const sending = useRef(false)
  const current = roster.questions?.[sessionId]
  const joined = useRef({since:Date.now(),ref:incoming ?? current?.id})
  const followup = !ref && !pending && followupId(roster, sessionId, joined.current, Date.now())
  const question = ref && roster.ready && !roster.readOnly && current?.id === ref ? current : null
  const review = !!followup || (!!ref && (manual || !question || question.allowCustom !== true || phase === 'review'))
  useEffect(() => {
    if (!followup) return
    // Never reuse a partial dictation or the prior answer for a new card.
    joined.current = {since:current.askedAt,ref:followup}
    waiting.current = null
    stopSpeech()
    setHeard('')
    setNote('')
    setRef(followup)
    typeInstead()
  }, [followup])
  // A keyboard/choices response never starts the next recording by itself.
  const hold = !ref && manual
  useEffect(() => {
    if (!hold || followup) return
    if (phase === 'listening') setPhase('paused')
    if (phase === 'paused' || phase === 'setup') setManual(false)
  }, [hold,phase,followup])

  function typeInstead() {
    turn.current++
    transcribeCtl.current?.abort()
    setManual(true)
    setPhase('review')
  }

  useEffect(() => {
    if (!ref || question || sending.current) return
    turn.current++
    transcribeCtl.current?.abort()
    setHeard('')
    setPhase('review')
  }, [ref,question])

  async function send({selected = [], custom = ''}) {
    if (!question || sending.current || (custom && !question.allowCustom)) return
    sending.current = true
    if (question.allowCustom !== true) setManual(true)
    setPending(true)
    const own = ++turn.current
    transcribeCtl.current?.abort()
    waiting.current = reply.current.split('|')[0]
    try {
      await actions.answerQuestion(sessionId, ref, {selected, custom})
      if (turn.current !== own) return
      setRef(null)
      setHeard(custom || selected.join(', '))
      setPhase('thinking')
    } catch {
      if (turn.current !== own) return
      waiting.current = null
      setNote(l('Check the original question in chat before trying again.', '请先回到聊天核对问题状态，再决定是否重试。'))
    } finally {
      sending.current = false
      setPending(false)
    }
  }
  return {ref,question,review,pending,send,typeInstead,hold}
}

export function CallAnswer({ call, heard, QuestionView }) {
  if (!call.ref) return null
  const q = call.question
  return h('div',{className:'hv-answer', 'data-call-review':call.review},
    !q ? h('small',{role:'status'},call.pending ? l('Sending…','正在提交…') :
      l('This question is no longer available. End the call to check the chat.','原问题已不可用，请挂断后查看聊天。')) :
    call.review ? [
      h('small',{key:'hint'},q.allowCustom ?
        l('Review your answer before sending. End the call to leave it unanswered.', '请核对后提交。直接挂断可保留原问题。') :
        l('Choose from the original options. The microphone is off.', '请从原问题的选项中选择，麦克风已关闭。')),
      h(QuestionView, {key:q.id,question:q,busy:call.pending,onAnswer:call.send,
        ownAnswer:q.allowCustom===true,initialOwn:q.allowCustom ? heard : '',inlineOwn:true,enterToSend:false})
    ] : [h('strong',{key:'q'},q.question),h('small',{key:'tip'},
      l('You can edit the transcript before sending.', '识别结束后可以修改，确认后才会提交。')),
      h('button',{key:'type',type:'button',className:'bt-soft bt-soft-sm',onClick:call.typeInstead},
        l('Use keyboard or options','用键盘或选项回答'))])
}
