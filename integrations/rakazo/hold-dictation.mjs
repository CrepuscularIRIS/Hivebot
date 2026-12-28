// Local composer preference. This never enables a microphone or a provider.
const key='hivebot.holdDictation.v1'
export function readHold(){
  try {return globalThis.localStorage.getItem(key)==='on'} catch {return false}
}
export function writeHold(on){
  try {
    if(on)globalThis.localStorage.setItem(key,'on')
    else globalThis.localStorage.removeItem(key)
    if(readHold()!==on)return false
    globalThis.dispatchEvent(new Event(key))
    return true
  } catch {return false}
}
export function followHold(listener){
  if(typeof globalThis.addEventListener!=='function')return undefined
  const refresh=()=>listener(readHold())
  globalThis.addEventListener(key,refresh)
  globalThis.addEventListener('storage',refresh)
  return ()=>{
    globalThis.removeEventListener(key,refresh)
    globalThis.removeEventListener('storage',refresh)
  }
}

// The native composer replaces the mic button with its recording bar. Track
// this pointer on its window until release, even if the button has unmounted.
export function trackHold(view,down,done,locked,now=()=>performance.now()){
  const {pointerId,clientY}=down
  const start=now()
  let active=true, handsFree=false
  const detach=()=>{
    active=false
    for(const [name,listener] of Object.entries(events))view.removeEventListener(name,listener,true)
    view.document.removeEventListener('visibilitychange',visibility)
  }
  function finish(kind){
    if(!active)return
    detach()
    done(kind)
  }
  const visibility=()=>{if(view.document.hidden)finish('cancel')}
  const events={
    pointermove:e=>{
      if(e.pointerId!==pointerId || handsFree || clientY-e.clientY<64)return
      handsFree=true
      locked()
    },
    pointerup:e=>{
      if(e.pointerId===pointerId&&!handsFree)finish(now()-start<350?'tap':'finish')
    },
    pointercancel:e=>{
      if(e.pointerId===pointerId)finish('cancel')
    },
    blur:()=>finish('cancel'),
    keydown:e=>{
      if(e.key!=='Escape')return
      e.preventDefault()
      e.stopImmediatePropagation()
      finish('cancel')
    }
  }
  for(const [name,listener] of Object.entries(events))view.addEventListener(name,listener,true)
  view.document.addEventListener('visibilitychange',visibility)
  return detach
}
