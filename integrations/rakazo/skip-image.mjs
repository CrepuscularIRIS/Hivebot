// DS-Bot persists the sender's choice alongside the owner of the conversation.
// The attachment store is content addressed. An ID alone would hide later uploads.
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const rules=()=>require('./upstream/page-kit/compiler.cjs')
const validId=id=>typeof id==='string' && /^sha256:[a-f0-9]{64}$/.test(id)
const local=source=>source?.kind==='user'&&typeof source.rpcId==='string'&&
  /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i.test(source.rpcId)
const same=(a,b)=>a.sessionId===b.sessionId&&a.seq===b.seq&&a.attachmentId===b.attachmentId
const refused=()=>{throw Error('Cannot skip this image. Reopen the message and try again.')}
export async function skipImage(rt,req,kit=rules()){
  const {id,sessionId,seq,attachmentId,group}=req
  if(typeof id!=='string'||!id||typeof sessionId!=='string'||!sessionId||!Number.isSafeInteger(seq)||seq<0||
     !validId(attachmentId)||typeof group!=='boolean')refused()
  const lease=rt.teamWriteLease()
  const lookup=()=>group?rt.roomOf(id):rt.botOf(id)
  const owner=lookup()
  function check(){
    rt.assertTeamWriteLease(lease)
    if(!owner||owner!==lookup()||owner.id!==id)refused()
    const parts=group?rt.partsOf(undefined,id):rt.partsOf(id)
    if(!parts.some(p=>p.sessionId===sessionId&&(!Number.isInteger(p.throughSeq)||seq<=p.throughSeq)))refused()
  }
  check()
  const evidence=await rt.readSessionEvidence(sessionId)
  check()
  const event=evidence?.status==='ok'&&evidence.events.find(e=>e.seq===seq)
  const source=event?.data?.source
  if(event?.type!=='user/message'||!local(source)||!Array.isArray(event.data.content))refused()
  const blocks=event.data.content.filter(b=>b.type==='image'&&b.attachment).map(b=>({
    kind:'image',artifactId:b.attachment.attachmentId
  }))
  if(!kit.skippableMessageImages({role:'user',blocks},true).some(b=>b.artifactId===attachmentId))refused()
  const entry={sessionId,seq,attachmentId,rpcId:source.rpcId}
  if(owner.hiveSkipped?.some(r=>same(r,entry)))return
  let prev,next
  await rt.save({required:true,syncRename:true,stage:()=>{
    check()
    prev=owner.hiveSkipped
    const list=prev??[]
    next=list.some(r=>same(r,entry))?list:[...list,entry]
    owner.hiveSkipped=next
    return ()=>{if(prev===undefined)delete owner.hiveSkipped
      else owner.hiveSkipped=prev}
  },beforeCommit:()=>{
    check()
    if(owner.hiveSkipped!==prev)refused()
  },commit:()=>{owner.hiveSkipped=next}})
}

// Member prompts carry both an image and DS-Bot's generated OCR / local file
// hint. Drop that companion as well. Never use a name as the identity of a skip.
function withoutReading(text,label,path){
  const start='[Image '+label
  const end='[End of image '+label+']'
  let at=0
  while((at=text.indexOf(start,at))!==-1){
    const lineEnd=text.indexOf('\n',at)
    const line=text.slice(at,lineEnd<0?undefined:lineEnd)
    const header=line.slice(start.length)
    if(path&&header.startsWith(' (read-only copy saved at ')&&!header.includes(JSON.stringify(path))){
      at+=start.length
      continue
    }
    if(!/^(?: \(read-only copy saved at .+?\))?(?: attached|, read by )/.test(header)){
      at+=start.length
      continue
    }
    const stop=header.includes(', read by ')?text.indexOf(end,at):-1
    const after=stop>=0?stop+end.length:header.includes(', read by ')?text.length:lineEnd<0?text.length:lineEnd
    return text.slice(0,at)+text.slice(after)
  }
  return text
}

export function projectImages(rt,sessionId,messages,label,path,kit){
  const owner=rt.chatOwners?.get(sessionId)??rt.pastOwners?.get(sessionId)?.botId
  const dm=owner&&rt.botOf(owner)
  let changed=false
  const result=messages.map(m=>{
    const source=m.source
    if(m.role!=='user'||!Array.isArray(m.content))return m
    const relay=source?.role==='room'&&source.kind==='bot'&&typeof source.roomId==='string'
    const privatePost=local(source)
    if(!relay&&!privatePost)return m
    const room=relay?rt.roomOf(source.roomId):null
    const skipped=(room||dm)?.hiveSkipped
    if(!skipped?.length)return m
    let index=0
    const removed=[],origins=[]
    const content=m.content.map(block=>{
      if(block?.type!=='image')return block
      const a=block.attachment
      const origin=relay?source.hiveImageOrigins?.[index++]:null
      const match=skipped.some(s=>s.attachmentId===a?.attachmentId&&(relay?
        (origin?origin===s.rpcId:source.roomMessageIdentities?.includes('rpc:'+s.rpcId)):
        s.sessionId===sessionId&&s.rpcId===source.rpcId))
      if(!match){
        if(relay)origins.push(origin)
        return block
      }
      removed.push(a)
      const name=String(a.name||'image').replace(/[\r\n]/g,' ')
      return {type:'text',text:(kit??rules()).skippedImageMarker(name)}
    })
    if(!removed.length)return m
    changed=true
    if(!relay)return {...m,content}
    for(const a of removed){
      for(const [i,b] of content.entries()){
        if(b?.type!=='text'||typeof b.text!=='string')continue
        const cleaned=withoutReading(b.text,label(a),path(a))
        if(cleaned!==b.text){content[i]={...b,text:cleaned};break}
      }
    }
    return {...m,source:{...source,hiveImageOrigins:origins},content:content.filter(b=>b.type!=='text'||b.text)}
  })
  return changed?result:messages
}
