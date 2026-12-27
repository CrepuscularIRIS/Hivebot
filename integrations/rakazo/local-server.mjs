import {randomUUID} from 'node:crypto'

// Probe the actual DS-Bot child over its private IPC pipe. Do not discover
// or control any other process on the saved port.
export function probeServer(host,timeout=3500){
  return new Promise(resolve=>{
    const id=randomUUID()
    let off,settled=false
    function end(result){
      if(settled)return
      settled=true
      clearTimeout(timer)
      off?.()
      resolve(result)
    }
    const timer=setTimeout(()=>end('unknown'),timeout)
    try{
      off=host.onMessage(message=>{
        if(message?.type!=='hive:server-result'||message.id!==id)return
        end(['idle','busy','readonly'].includes(message.result)?message.result:'unknown')
      })
      host.send({type:'hive:server-check',id})
    }catch{end('unknown')}
  })
}

// Both steps are bound to the same main frame, process and run. Only this
// renderer gets the confirmation, never an API caller or a paired device.
export function serverControls({current,probe=probeServer,pause,now=Date.now}){
  let approval,checking=false
  const same=(before,after)=>before&&after&&before.host===after.host&&before.frame===after.frame&&
    before.attempt===after.attempt
  return async(event,request)=>{
    const target=current(event)
    if(!target)return {error:'unavailable'}
    const {port,previous}=target
    if(request?.op==='status')return {port,previous}
    if(checking)return {error:'busy'}
    if(request?.op==='cancel'){
      approval=undefined
      return {cancelled:true}
    }
    if(!['prepare','stop'].includes(request?.op))return {error:'unknown'}
    const pending=approval
    approval=undefined
    if(request.op==='stop'&&(!same(target,pending)||pending.until<=now()||
        request.confirmation!==pending.confirmation))return {error:'expired'}
    checking=true
    try{
      const result=await probe(target.host)
      if(!same(target,current(event)))return {error:'unavailable'}
      if(result!=='idle')return {error:result}
      if(request.op==='prepare'){
        const confirmation=randomUUID()
        approval={...target,confirmation,until:now()+30000}
        return {confirmation}
      }
      if(pending.until<=now())return {error:'expired'}
      const drafts=request.drafts??[]
      if(!Array.isArray(drafts)||drafts.length>2048||drafts.some(row=>
        !row||typeof row.chatId!=='string'||typeof row.part!=='string'||typeof row.text!=='string')||
        Buffer.byteLength(JSON.stringify(drafts))>4_000_000)return {error:'draft'}
      pause(target,request.zh===true,drafts.map(({chatId,part,text})=>({chatId,part,text})))
      return {stopping:true}
    }finally{checking=false}
  }
}
