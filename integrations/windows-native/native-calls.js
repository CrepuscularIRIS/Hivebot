import { createElement as h, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { createPortal } from 'react-dom'
import { language } from './i18n.js'
import { useNotifyPrefs } from './notification-watcher.js'
import { candidates, finish, nextCall } from './call-state.mjs'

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

export function CallSwitch({ bot, actions }) {
  const state = useLog()
  const prefs = useNotifyPrefs()
  const muted = !prefs.enabled || prefs.muted[bot.id]
  const labels = {
    accepted:l('Answered','已接听'),declined:l('Declined','已拒接'),missed:l('Missed','未接'),
    busy:l('Busy','通话中错过'),closed:l('Withdrawn','已撤回'),opened:l('Voice opened','已打开语音'),
  }
  const rows = state.history.filter(x=>x.botId===bot.id)
  return h('div',{className:'hv-call-config'},
    h('label',null,h('input',{ type:'checkbox', 'data-hive-ring':bot.id,
      checked:!!state.enabled[bot.id],onChange:e=>update({enabled:{...data.enabled,[bot.id]:e.target.checked?Date.now():0}}) }),
      l('Call me for new questions','有新提问时呼叫我')),
    muted ? h('small',null,l('Notifications muted','当前已静音')) : null,
    h('small',null,l('Direct chats · this session only','仅私聊 · 仅本次运行')),
    rows.length ? h('details',null,h('summary',null,l('Call history','来电记录')+' · '+rows.length),
      rows.map(row=>h('button',{type:'button',key:row.ref,className:'bt-soft bt-soft-sm',onClick:()=>actions.openSession(bot.id)},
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
      actions.openVoice(call.part)
    }
  }
  return createPortal(h('aside',{className:'hv-ring',role:'region','aria-label':l('Incoming voice call','语音来电')},
    h('strong',{role:'status'},bot.name+' · '+l('Incoming voice call','语音来电')),
    h('p',null,String(q.question).slice(0,240)),
    h('small',null,l('Answer opens voice chat with your microphone. The question remains yours to answer.',
      '接听将使用麦克风打开语音聊天，不会自动回答或批准请求。')),
    h('div',null,h('button',{type:'button',className:'bt-soft','data-call':'decline',onClick:()=>decide(false)},l('Decline','拒接')),
    h('button',{type:'button',className:'bt-soft','data-call':'answer',onClick:()=>decide(true)},l('Answer','接听')))),document.body)
}
