// DSH observes the window separately from the action. Charge exactly one
// successful visual action between two identical, authorized observations.
// No new captures, no retained pixels, no text or key values in logs or state.
import {createHash} from 'node:crypto'

const driverActions=new Set(['click','right_click','double_click','drag','scroll','press_key','hotkey','bring_to_front'])
const cuaActions=new Set(['click','mouseMove','drag','scroll','pressKey','activate'])
const limit=3
const digest=value=>createHash('sha256').update(value).digest('hex')
const canonical=(_,v)=>v && typeof v==='object' && !Array.isArray(v)
  ? Object.fromEntries(Object.entries(v).sort(([a],[b])=>a<b?-1:a>b?1:0)) : v

// DSH 0.3.0-rc.5 local saveImage returns a content-addressed reference.
// Never fetch attachments, compare opaque handles, or infer equality from size.
function fingerprint(shot){
  const id=shot?.attachmentId
  if(typeof id==='string' && /^sha256:[a-f0-9]{64}$/.test(id) &&
    /^image\/(png|jpeg|webp|gif)$/.test(shot.mediaType))return id
}

export function visualLoop(now=()=>performance.now()){
  const scopes=new Map()
  return function begin(call,args,scope){
    const driver=call.provider==='cua-driver'
    const data=driver?args:args?.params
    const target=driver?data?.pid:data?.appHandle
    if(target==null || (!driver && call.provider!=='cua'))return
    const windowId=driver?data.window_id:data.windowId
    const key=digest(JSON.stringify([scope,call.provider,target,windowId]))
    const observation=driver?call.method==='get_window_state':['getState','screenshot'].includes(call.method)
    const visual=(driver?driverActions:cuaActions).has(call.method)
    if(!observation && !visual){
      if(call.kind!=='observe')scopes.delete(key)
      return
    }
    const previous=scopes.get(key)
    const old=previous && !previous.busy && now()-previous.at<60_000?previous:{}
    const action=visual?digest(JSON.stringify([call.method,data],canonical)):undefined
    if(visual && old.count>=limit && action===old.last && !old.pending){
      return {blocked:'Three identical actions left the window unchanged. Check the target or try another action.'}
    }
    // An overlapping or failed request invalidates the observation pair.
    const token={busy:true}
    scopes.delete(key)
    if(scopes.size>=128)scopes.delete(scopes.keys().next().value)
    scopes.set(key,token)
    return {finish(ok,shot){
      if(scopes.get(key)!==token)return
      scopes.delete(key)
      if(!ok)return
      if(visual){
        if(old.frame && !old.pending)scopes.set(key,{...old,pending:action,at:now()})
        return
      }
      const frame=fingerprint(shot)
      if(!frame)return
      if(frame!==old.frame)scopes.set(key,{frame,count:0,at:now()})
      else if(!old.pending)scopes.set(key,old)
      else scopes.set(key,{frame,last:old.pending,count:old.pending===old.last?old.count+1:1,at:now()})
    }}
  }
}
