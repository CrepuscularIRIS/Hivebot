import {valid} from '../shared/message-pins.mjs'
import {maskSecrets} from '../shared/secret-mask.js'
import {isVisibleRoute} from './room-message.js'

export async function replyContent(rt,{owner,sessionId,messageId}){
  const room=rt.roomOf(owner)
  const entry=room??rt.botOf(owner)
  const check=()=>{
    const parts=room?entry?.parts:entry?.segments
    if(!entry || (room?rt.roomOf(owner):rt.botOf(owner))!==entry ||
      !valid({sessionId,messageId,role:'response'},!!room) ||
      (sessionId!==(room?rt.sessionOfRoom(entry):rt.chatOf(owner)) && !parts?.some(p=>p.sessionId===sessionId)))
      throw Error('Invalid reply.')
  }
  check()
  const seq=Number(messageId.split(':')[1])
  if(room){
    let cursor
    const seen=new Set()
    do{
      const page=await rt.mobileEndpoint('room-chat',{roomId:room.id,cursor})
      check()
      const item=page.items.find(row=>row.kind==='bot' && !row.live && row.sessionId===sessionId && row.messageId===messageId)
      if(item){
        const line=room.log?.find(row=>row.seq===seq)
        if(line?.kind!==undefined || !line?.botId || !isVisibleRoute(line.route)) break
        return maskSecrets(item.text)
      }
      cursor=page.cursor
      if(!cursor||seen.has(JSON.stringify(cursor)))break
      seen.add(JSON.stringify(cursor))
    }while(seen.size<80)
  }else{
    const read=await rt.readSessionEvidence(sessionId)
    check()
    if(read?.status!=='ok')throw Error('Chat unavailable. Try again.')
    const event=read.events.find(e=>e.seq===seq)
    if(event?.type==='assistant/message' && !rt.taskOwners?.has(sessionId)){
      // DS's projection filters internal exchanges, hidden tools and silent turns.
      const items=rt.displayItems(sessionId,read.events)
      const blocks=items.filter(row=>row.kind==='bot' && row.seq===seq &&
        !(rt.state.exchangeTurns?.[sessionId]??[]).includes(row.turn))
      if(blocks.length)return maskSecrets(blocks.map(row=>row.text).join('\n\n'))
    }
  }
  throw Error('No visible reply here. Reopen the chat.')
}
