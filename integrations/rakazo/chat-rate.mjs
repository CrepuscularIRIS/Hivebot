import {speechRatePreference as pref,nextSpeechRate} from './upstream/attachments.mjs'

// Same preference for read-aloud and voice notes. Works in memory when
// local storage is unavailable. Never starts playback or enables auto-read.
const listeners=new Set()
let rate=1
try{rate=pref.parse(globalThis.localStorage?.getItem(pref.key)??null)}catch{}
export const currentRate=()=>rate
export function subscribeRate(fn){
  listeners.add(fn)
  return ()=>listeners.delete(fn)
}
function change(rateValue){
  if(rate===rateValue)return
  rate=rateValue
  for(const fn of listeners)fn()
}
globalThis.addEventListener?.('storage',e=>{
  if(e.key===pref.key||e.key===null)change(pref.parse(e.newValue))
})
export function advanceRate(){
  change(nextSpeechRate(rate))
  try{
    const saved=pref.serialize(rate)
    if(saved===null)globalThis.localStorage?.removeItem(pref.key)
    else globalThis.localStorage?.setItem(pref.key,saved)
  }catch{}
}
export function bindAudioRate(audio){
  const apply=()=>{audio.defaultPlaybackRate=rate;audio.playbackRate=rate}
  apply()
  return subscribeRate(apply)
}
