// The host resolves the clicked chat. Never accept client-provided rows, cursors,
// paths or conversation titles. Keep Rakazo's renderer and its response limits.
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
function failure(code){throw Object.assign(Error('Chat export unavailable.'),{exportCode:code})}
const changed=()=>failure('changed')
const size=value=>Buffer.byteLength(JSON.stringify(value))
const safeDate=time=>{
  const d=new Date(time??NaN)
  return Number.isFinite(d.getTime())?d.toISOString():''
}
function blocksOf(row,clean){
  const blocks=[]
  if(typeof row.text==='string'&&row.text.trim())blocks.push({kind:'text',text:clean(row.text)})
  for(const key of ['imageRefs','fileRefs','files']){
    if(!Array.isArray(row[key]))continue
    for(const attachment of row[key]){
      const base=typeof attachment?.name==='string'?attachment.name.split(/[\\/]/).pop():''
      const name=clean(base.replace(/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/gu,' ').trim())
      if(name)blocks.push({kind:key==='imageRefs'?'image':'file',name})
    }
  }
  return blocks
}
export async function exportConversation(rt,req,redact,signal,kit=require('./upstream/page-kit/compiler.cjs')){
  const {id,group,sessionId}=req
  if(typeof id!=='string'||!id||typeof group!=='boolean'||!sessionId||typeof sessionId!=='string')changed()
  const lookup=()=>group?rt.roomOf(id):rt.botOf(id)
  const item=lookup()
  if(!item||item.id!==id)changed()
  const parts=()=>group?rt.partsOf(undefined,id):rt.partsOf(id)
  const snapshot=parts()
  const current=()=>group?rt.sessionOfRoom(item):rt.chatOf(id)
  if(snapshot.at(-1)?.sessionId!==sessionId)changed()
  const lease=rt.teamWriteLease()
  const title=item.name
  const generation=group?rt.roomLedgerGen?.(id):undefined
  const check=()=>{
    signal?.throwIfAborted()
    rt.assertTeamWriteLease(lease)
    if(lookup()!==item||current()!==sessionId||title!==item.name||
       group&&generation!==rt.roomLedgerGen?.(id))changed()
  }
  check()
  const clean=(sid,text)=>redact(rt.redactGroupVault?.(sid,text)??text)
  const label=clean(sessionId,title)
  const pages=[],seen=new Set(),senders=new Map()
  let cursor,count=0,bytes=0
  do{
    const part=snapshot[cursor?.part??snapshot.length-1]
    if(!part)changed()
    const result=group?await rt.hiveExportRoom(id,cursor):await rt.chatPage(id,cursor,false)
    check()
    if(!Array.isArray(result?.items)||(group?result.roomId!==id:result.sessionId!==sessionId))changed()
    const messages=[]
    for(const row of result.items){
      if(!['bot','user'].includes(row.kind)||row.live||row.pending)continue
      // Group projection can cross empty parts. DM cursors always address one part.
      const sid=row.sessionId??part.sessionId
      if(group?!snapshot.some(p=>p.sessionId===sid):sid!==part.sessionId)changed()
      if(!group&&rt.state.exchangeTurns?.[sid]?.includes(row.turn))continue
      const blocks=blocksOf(row,text=>clean(sid,text))
      if(!blocks.length)continue
      const user=row.kind==='user'
      const name=user?(req.zh===true?'我':'You'):group?clean(sid,row.name||rt.botOf(row.botId)?.name||'—'):label
      const createdAt=safeDate(row.time)
      if(!createdAt)failure('history')
      const last=messages.at(-1)
      if(!group&&!user&&Number.isInteger(row.seq)&&last?.role==='assistant'&&last.seq===row.seq){
        last.blocks.push(...blocks)
      }else{
        if(++count>kit.EXPORT_MAX_MESSAGES)failure('long')
        if(!user)senders.set(name,name)
        messages.push({seq:row.seq,role:user?'user':'assistant',...(user?{author:{name}}:{botId:name}),createdAt,blocks})
      }
      bytes+=size(blocks)+size(name)
      if(bytes>kit.MAX_RPC_RESPONSE_BYTES*2)failure('long')
    }
    pages.push(messages)
    cursor=result.cursor
    if(cursor){
      const key=JSON.stringify(cursor)
      if(seen.has(key)||seen.size>=kit.EXPORT_MAX_MESSAGES)failure('history')
      seen.add(key)
    }
  }while(cursor)
  check()
  const now=parts()
  if(now.length!==snapshot.length||now.some((p,i)=>p.sessionId!==snapshot[i].sessionId||p.throughSeq!==snapshot[i].throughSeq))changed()
  const file={fileName:kit.chatExportFileName(label),
    markdown:kit.chatMarkdown(label,pages.reverse().flat(),name=>senders.get(name))}
  if(size({json:file})>kit.MAX_RPC_RESPONSE_BYTES)failure('long')
  return file
}
