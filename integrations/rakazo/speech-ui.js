import {createElement as h,useEffect,useLayoutEffect,useRef,useSyncExternalStore} from 'react'
import {language} from './i18n.js'
import {WaveIcon,StopIcon} from './icons.js'
import {createSpeechPlayer, replyVoice, splitSpeech} from './speech-playback.js'
import {desktopPins} from './sidebar-groups.mjs'
import {maskSecrets} from '../shared/secret-mask.js'
import {channel, speechText, newReply} from './hive-speech.mjs'

const player=channel()
const zh=()=>language().startsWith('zh')
const label=(en,cn)=>zh()?cn:en
const stopLabel=()=>label('Stop reading aloud','停止朗读')
const current=()=>player.key()
let serial=0
function localRequest(text,signal) {
  const id=++serial
  const send=globalThis.dsBotApp.localSpeech
  const stop=()=>{void send({id,stop:true}).catch(()=>{})}
  signal.addEventListener('abort',stop,{once:true})
  return send({id,text}).finally(()=>signal.removeEventListener('abort',stop))
}

async function systemVoice(text,signal) {
  const service=globalThis.speechSynthesis
  const voices=service?.getVoices().filter(v=>v.localService) ?? []
  if (!voices.length) return 'failed'
  for (const part of splitSpeech(text,180)) {
    if (signal.aborted) return 'aborted'
    const result=await new Promise(resolve=>{
      const utterance=new SpeechSynthesisUtterance(part)
      const locale=/\p{Script=Han}/u.test(part)?'zh':'en'
      utterance.voice=voices.find(v=>v.lang.startsWith(locale)) ?? voices[0]
      utterance.lang=utterance.voice.lang
      const finish=outcome=>{
        clearTimeout(timer)
        signal.removeEventListener('abort',cancel)
        utterance.onend=utterance.onerror=null
        resolve(outcome)
      }
      const cancel=()=>{finish('aborted');service.cancel()}
      const timer=setTimeout(()=>{finish('failed');service.cancel()},60000)
      signal.addEventListener('abort',cancel,{once:true})
      utterance.onend=()=>finish('done')
      utterance.onerror=()=>finish('failed')
      service.speak(utterance)
    })
    if (result!=='done') return result
  }
  return 'done'
}

const selectedVoice=actions=>replyVoice(actions.pinStore?.getSnapshot().prefs)
function read(actions,key,input,auto=false) {
  const text=speechText(maskSecrets(input),zh())
  if (!text) return actions.notice(label('No readable text','没有可朗读的文字'))
  // Enabling local auto-read never authorizes sending new replies to a service.
  const cloud=auto ? null : selectedVoice(actions)
  void player.start(key,async signal=>{
    const local=globalThis.dsBotApp?.localSpeech
    if (!cloud && !local) return systemVoice(text,signal)
    const clips=createSpeechPlayer((part,voice,cancel)=>cloud
      ? actions.synthesizeSpeech({text:part,voice},cancel)
      : localRequest(part,cancel))
    signal.addEventListener('abort',()=>clips.stop(),{once:true})
    return clips.say(text,cloud)
  },()=>actions.notice(cloud
    ? label('Check your DeepSeek voice settings and connection.','请检查 DeepSeek 语音设置和网络连接。')
    : label('Cannot play local speech. Check system voices and audio output.','本机朗读失败，请检查本机语音和音频输出。'),
    {action:{label:label('Voice settings','语音设置'),run:()=>actions.openSettings('deepseek-services')}}))
}

export function useSpeech(actions,sessionId,messageId,text) {
  const key=sessionId+'/'+messageId
  const speaking=useSyncExternalStore(player.subscribe,()=>current()===key,()=>false)
  const held=useSyncExternalStore(player.subscribe,player.busy,()=>false)
  if (!desktopPins() || !messageId || !sessionId || !text?.trim()) return {}
  return {speaking,stop:speaking ? h('button',{type:'button',className:'bt-tool hv-speech-stop',
    title:stopLabel(),'aria-label':stopLabel(),onClick:player.stop},h(StopIcon)) : null,
    option:close=>!speaking && h('button',{type:'button',role:'menuitem',disabled:held,
      onClick:()=>{close(true);read(actions,key,text)}},h(WaveIcon),
      selectedVoice(actions) ? label('Read aloud · DeepSeek','朗读 · DeepSeek') : label('Read aloud','朗读'))}
}

export function SpeechStatus({sessionId,held}) {
  const active=useSyncExternalStore(player.subscribe,current,()=>null)
  useLayoutEffect(()=>{
    player.hold(held)
    return ()=>{player.stop(); player.hold(false)}
  },[held,sessionId])
  return active ? h('button',{type:'button',className:'bt-icon-btn bt-head-search hv-speaking',
    title:stopLabel(),'aria-label':stopLabel(),onClick:player.stop},h(WaveIcon),h(StopIcon)) : null
}

export function autoOption(bot,actions,readOnly) {
  if (!bot || readOnly || !desktopPins()) return null
  const on=bot.hiveReadReplies===true
  const title=on ? label('Turn off automatic reading','关闭自动朗读') :
    label('Read new replies aloud locally','自动在本机朗读新回复')
  return [title,WaveIcon,async()=>{
    await actions.autoRead(bot.id,!on)
    if (on) player.stop()
    actions.notice(on ? label('Automatic reading off','已关闭自动朗读') :
      label('New replies will be read locally while this chat is visible.','查看此会话时，将在本机朗读新回复。'))
  }]
}

export function useAutoRead(sessionId,bot,actions,facts,events) {
  const cursor=useRef({})
  useEffect(()=>{
    if (!desktopPins()) return
    const fresh=newReply(cursor.current,sessionId,facts,bot?.hiveReadReplies===true,
      !player.busy() && !document.hidden,Date.now())
    if (!fresh) return
    const end=facts.turns.get(fresh.turn).end.seq
    const event=events.findLast(e=>e.type==='assistant/message' && e.seq<end)
    if (!event || !Number.isSafeInteger(event.seq)) return
    const key=sessionId+'/event:'+event.seq
    if (key!==current()) read(actions,key,fresh.text,true)
  },[sessionId,bot?.hiveReadReplies,actions,facts,events])
}
