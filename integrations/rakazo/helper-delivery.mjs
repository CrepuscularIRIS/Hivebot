// DSH explicitly refuses a regular session prompt for a child. Keep DS-Bot's
// request serialization, staging and durable confirmation around the child RPC.
const refuse=(message,code='bot/refused')=>{throw Object.assign(new Error(message),{code})}
export async function deliverHelper(rt,{parent,id,requestId,content,files,mode,timeZone,signal}){
  const permitted=()=>{
    const owner=rt.selfOf(parent)
    return typeof owner==='string'&&rt.botOf(owner)&&rt.chatOf(owner)===parent&&
      !rt.groupOwners.has(parent)&&!rt.groupOwners.has(id)&&!rt.botOf(id)&&!rt.roomOf(id)
  }
  if(typeof parent!=='string'||!parent||typeof id!=='string'||!id||id===parent||!permitted())
    refuse('Reopen the helper from its original chat.')
  if(files.length)refuse('Helpers accept text and images. Remove the file or send it in the main chat.')
  const service=rt.ctx.get('subagents')
  if(!rt.ctx.sessionController?.page||!service?.prompt)refuse('Helper messaging is unavailable on this host.')
  const scoped=AbortSignal.any([...(signal?[signal]:[]),AbortSignal.timeout(30000)])
  // Check both ends, including cold sessions whose catalog projection is not
  // cached yet. The controller also verifies the child's durable descriptor.
  const history=await rt.readSessionEvidence(parent,scoped)
  if(history.status!=='ok'||!history.events.some(({type,data})=>
    type==='subagent/catalog'&&data?.childId===id&&data.mode==='continuable'))
    refuse('This helper cannot receive follow-ups. Return to the main chat.')
  const address={kind:'subagent',parentSessionId:parent,childSessionId:id,mode:'continuable'}
  const page=await rt.ctx.sessionController.page({address,maxMessages:1},scoped)
  // page validates the address internally and returns records + cursor, no header.
  if(!Array.isArray(page?.records)||!Number.isSafeInteger(page.cursor))
    refuse('This helper is not part of this chat.')
  const hit=await rt.findAdmittedForSend({ref:id,sessionId:id,requestId,callerSupplied:true,targetOnly:true})
  scoped.throwIfAborted()
  if(!permitted()||rt.readOnly()!==undefined)refuse('The conversation changed. Reopen the helper.')
  if(hit.admitted){
    if(hit.sessionId!==id)refuse('Message belongs to a different session.')
    return {sessionId:id,requestId,alreadyAdmitted:true,durable:hit.durable===true,userMessage:hit.userMessage===true}
  }
  // DSH continuation needs the existing DM root in the live session pool
  // after restart. Wake only that verified root, without sending it a prompt.
  const owner=await rt.resolveAgent(parent,{activationTimeoutMs:10000})
  scoped.throwIfAborted()
  if(owner?.session?.header?.id!==parent||!permitted()||rt.readOnly()!==undefined)
    refuse('The original chat changed. Reopen the helper.')
  const receipt=await service.prompt({
    childSessionId:id,requestId,delivery:mode,content,...(timeZone?{clientTimeZone:timeZone}:{})
  },scoped)
  if(!receipt?.messageId)refuse('Check the helper for delivery before retrying.','bot/unavailable')
  return {sessionId:id,requestId}
}
