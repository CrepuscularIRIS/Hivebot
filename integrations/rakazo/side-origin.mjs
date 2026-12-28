// Receipt identity is scoped to a single private chat part. Never copy message text.
import { valid, same } from '../shared/message-pins.mjs'
import { verifyMessage } from './message-pins-host.mjs'

const inflight=new WeakMap()

export async function startAtMessage(rt, botId, list, request, create, commit) {
  if (!request || typeof request.nonce!=='string')throw Error('Invalid side chat')
  let pending=inflight.get(list)
  if (!pending) {
    pending=new Map()
    inflight.set(list,pending)
  }
  const other=pending.get(request.nonce)
  if (other) {
    if (!same(other.request,request))throw Error('The side chat belongs to another message.')
    return other.result
  }
  const result=start(rt,botId,list,request,create,commit)
  pending.set(request.nonce,{request,result})
  try{return await result}
  finally{pending.delete(request.nonce)}
}

async function start(rt, botId, list, request, create, commit) {
  const {sessionId, role, messageId, nonce}=request ?? {}
  const anchor={sessionId, role, messageId}
  const bot=rt.botOf(botId)
  const current=()=>bot && !bot.hiveArchive && !bot.hidden && rt.botOf(botId)===bot &&
    !rt.readOnly?.() && rt.chatOf(botId)===sessionId && !rt.roomOf(sessionId)
  if (!current() || !valid(anchor,false) || typeof nonce!=='string' ||
      !/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/.test(nonce))
    throw Error('This chat changed. Reopen it and try again.')
  if (!await verifyMessage(rt,null,anchor) || !current())
    throw Error('This message is no longer available.')
  const existing=list.find(item=>item.hiveOrigin?.nonce===nonce)
  if (existing) {
    if (!same(existing.hiveOrigin,anchor)) throw Error('The side chat belongs to another message.')
    return {chatId:existing.id}
  }
  const chat={...create(botId),hiveOrigin:{...anchor,nonce}}
  list.push(chat)
  try {
    await commit()
  } catch(error) {
    const at=list.indexOf(chat)
    if(at>=0)list.splice(at,1)
    throw error
  }
  return {chatId:chat.id}
}
