import {randomUUID} from 'node:crypto'
import {pageLink} from './upstream/page-reference.mjs'
import {buttonPage,question} from './page-buttons.mjs'

const timeout=600000
const working={kind:'working'}
const failed=reason=>({kind:'failed',reason})

// Match the user's actual DSH request, never the newest text in a chat.
// Ambiguous coalesced turns stay in the chat rather than leaking another result.
export function settled(events,requestId){
  let turn,match,prior
  for(const e of events){
    const data=e.data??{}
    if(e.type==='turn/start'){
      if(match)return failed('ambiguous')
      turn=data.turn
      prior=false
    }
    if(e.type==='user/message' && data.source?.kind==='user'){
      if(match)return failed('ambiguous')
      if(data.source.rpcId===requestId){
        if(prior || !Number.isInteger(turn)||!Number.isInteger(e.seq))return failed('ambiguous')
        match={turn,seq:e.seq}
      }
      prior=true
    }
    if(e.type==='turn/end'){
      if(match){
        if((data.turn??turn)!==match.turn)return failed('ambiguous')
        if(data.reason?.kind && data.reason.kind!=='completed')return failed('stopped')
        return {kind:'settled',...match}
      }
      turn=undefined
    }
  }
  return working
}

export function answer(rows,matched,entry,redact){
  const {turn,seq}=matched
  let candidates=rows
  if(entry.groupId){
    const index=rows.findIndex(x=>x.sessionId===entry.sessionId && x.kind==='user' &&
      x.requestId===entry.requestId && x.turn===turn)
    if(index<0)return failed('ambiguous')
    candidates=rows.slice(index+1).filter(x=>x.botId===entry.botId &&
      x.sessionId===entry.sessionId && x.messageId?.startsWith('line:'))
  }else candidates=rows.filter(x=>x.seq>seq)
  const text=candidates.filter(x=>x.kind==='bot' && x.turn===turn && !x.live && typeof x.text==='string')
    .map(x=>x.text).join('\n\n').trim()
  if(!text)return failed('empty')
  return {kind:'answer',text:redact(text).slice(0,20000)}
}

export function pageAsks(rt,mentionsIn,mask,now=Date.now,kit=null){
  const pending=new Map()
  function target(page,text){
    const bot=rt.botOf(page.botId)
    const room=page.groupId?rt.roomOf(page.groupId):null
    if(!page.botId || bot?.id!==page.botId || (page.groupId && (room?.id!==page.groupId || !room.members.includes(bot.id)||rt.roomHasImOrigin?.(room.id))))
      throw Error('Page chat unavailable.')
    const sessionId=room?rt.sessionOfRoom(room):rt.chatOf(bot.id)
    if(!sessionId || rt.taskOwners?.has(sessionId))throw Error('Page chat unavailable.')
    const message='> '+pageLink(page)+'\n\n'+(room?'@'+bot.name+' ':'')+text
    if(room){
      const {all,found}=mentionsIn(message,room.members.map(id=>rt.botOf(id)).filter(Boolean))
      if(all||found.length!==1||found[0].id!==bot.id)throw Error('Mention only the bot that made this page.')
    }
    return {sessionId,message,botId:bot.id,bot:bot.name,model:bot.model??null,
      groupId:room?.id??null,group:room?.name??null,members:room?.members.slice()??[]}
  }
  const read=pageId=>rt.hivePageStore().request({op:'get',pageId},rt.teamWriteLease())
  async function recheck(entry){
    const page=await read(entry.pageId)
    if(page.version!==entry.version || JSON.stringify(target(page,entry.text))!==entry.binding)
      throw Error('Page or chat changed. Reopen the page.')
  }
  async function status(entry){
    if(now()-entry.sent>=timeout)return failed('timeout')
    const {sessionId,requestId,groupId}=entry
    // Async group_relay can settle its parent while the named member still
    // works. Do not mistake that early turn/end or an interim post for an answer.
    if(groupId && (rt.roomActive?.(groupId)||rt.isRoomMemberActive?.(groupId,entry.botId)))return working
    const evidence=await rt.readSessionEvidence(sessionId)
    if(evidence?.status!=='ok')return working
    const match=settled(evidence.events,requestId)
    if(match.kind!=='settled')return match
    if(rt.state.exchangeTurns?.[sessionId]?.includes(match.turn))return failed('ambiguous')
    const rows=groupId?(await rt.mobileEndpoint('room-chat',{roomId:groupId})).items:
      rt.displayItems(sessionId,evidence.events)
    const result=answer(rows,match,entry,mask)
    if(groupId && result.reason==='empty'){
      // The room session may yield before its member's ledger row is published.
      entry.firstEmpty??=now()
      if(now()-entry.firstEmpty<3000)return working
    }
    await recheck(entry)
    return result
  }
  return async req=>{
    const {op,pageId,clientNonce}=req
    for(const [id,e] of pending)if(now()-(e.sent??e.created)>timeout+60000)pending.delete(id)
    if(op==='ask-preview'){
      const page=await read(pageId)
      const text=question(req.text)
      const allowed=req.frameQuestion===undefined?
        Number.isInteger(req.index) && buttonPage(page)?.some(b=>b.index===req.index && b.text===text):
        kit?.canAsk(page,req)
      if(page.version!==req.expected || !allowed)throw Error('Reopen a current page with an Ask button.')
      const to=target(page,text)
      if(pending.size>=128)throw Error('Too many recent questions. Try again later.')
      const key=randomUUID()
      pending.set(key,{...to,binding:JSON.stringify(to),text,pageId,version:page.version,
        requestId:'page-ask:'+key,created:now()})
      return {clientNonce:key,bot:to.bot,group:to.group,model:typeof to.model==='string'?to.model:null,text}
    }
    const entry=pending.get(clientNonce)
    if(!entry || entry.pageId!==pageId)throw Error('Question expired. Open the page again.')
    if(op==='ask-dismiss'){
      pending.delete(clientNonce)
      return true
    }
    if(op==='ask-send'){
      if(req.consent!==true)throw Error('Review the recipient and approve sending.')
      if(!entry.delivery){
        entry.sent=now()
        entry.delivery=(async()=>{
          await recheck(entry)
          if(!pending.has(clientNonce))throw Error('Question cancelled.')
          const result=await rt.channelCall('send',{sessionId:entry.sessionId,text:entry.message,
            requestId:entry.requestId,mode:'queue',fresh:true},undefined,{validatePageAsk:()=>recheck(entry)})
          return result.ok?working:failed('delivery')
        })()
      }
      return entry.delivery
    }
    if(op!=='ask-status'||!entry.delivery)throw Error('Question was not sent.')
    const initial=await entry.delivery
    if(initial.kind==='failed')return initial
    await recheck(entry)
    if(entry.result)return entry.result
    const result=await status(entry)
    if(result.kind!=='working')entry.result=result
    return result
  }
}
