// Only desktop picks become tasks. Text, pasted links and model output are never parsed.
import {createRequire} from 'node:module'
import {createHash,randomUUID} from 'node:crypto'
import {fingerprint} from './page-routines.mjs'
import {rules} from './routines.mjs'
const require=createRequire(import.meta.url)
const stale=()=>{throw Error('Review task selections again.')}
const batchKey=(origin,items)=>createHash('sha256').update(JSON.stringify([origin,items])).digest('hex')
const validId=id=>typeof id==='string'&&/^[-\w]{1,128}$/.test(id)

function selected(items){
  if(!Array.isArray(items)||!items.length||items.length>64)stale()
  const refs=new Map()
  for(const item of items){
    if(!item||Object.keys(item).length!==2||!validId(item.id)||typeof item.revision!=='string'||
      !/^[\da-f]{64}$/.test(item.revision)||(refs.has(item.id)&&refs.get(item.id)!==item.revision))stale()
    refs.set(item.id,item.revision)
  }
  return [...refs]
}

export function routineMentions(rt,getService,redact,kit,now=Date.now){
  const offers=new Map()
  function owner(task){
    const sid=task.target?.sessionId
    const id=sid&&rt.chatOwners.get(sid)
    const bot=id&&rt.botOf(id)
    if(!bot||rt.chatOf(id)!==sid||rt.taskOwners?.has(sid)||rt.groupOwners?.has(sid)||rt.pastOwners?.has(sid)||
      !validId(task.id)||task.target.kind!=='session'||task.mode==='script'||task.computerPromptHash||
      task.status!=='active'||typeof task.prompt!=='string')return
    const mask=rt.groupVaultMask(sid)
    const safe=s=>redact(mask?mask(s):s)
    return {id:task.id,botId:id,botName:safe(bot.name),name:safe(task.title),revision:fingerprint(sid,bot,task),
      prompt:()=>safe(task.prompt),crons:rules(task),next:task.scheduledAt}
  }

  return async(req,check)=>{
    const {action,chat,clientNonce:nonce}=req
    if(!validId(chat)||!['mention-list','mention-preview','mention-dismiss','mention-run','mention-status'].includes(action)||
      Object.keys(req).some(k=>!['action','chat','clientNonce','confirm','items'].includes(k)))stale()
    const origin=()=>rt.botOf(chat)?rt.chatOf(chat):rt.roomOf(chat)&&!rt.roomHasImOrigin?.(chat)?rt.sessionOfRoom(rt.roomOf(chat)):null
    const sid=origin(),service=getService()
    if(!sid)stale()
    for(const [key,o] of offers)if(o.until<=now())offers.delete(key)
    if(action==='mention-dismiss'){
      if(offers.get(nonce)?.sid===sid)offers.delete(nonce)
      return {ok:true}
    }
    const guard=()=>{
      check()
      if(service!==getService()||sid!==origin())stale()
    }
    if(!service?.catalog&&action==='mention-list')return {rows:[]}
    guard()
    const lookup=async()=>{
      const catalog=await service.catalog()
      guard()
      const entries=new Map()
      for(const task of catalog){
        const row=owner(task)
        if(row)entries.set(row.id,row)
      }
      return entries
    }
    if(action==='mention-list'){
      const entries=await lookup()
      const api=kit??require('./upstream/page-kit/compiler.cjs')
      const options=api.buildComposerMentionOptions({bots:[],groups:[],connectors:[],query:'',routines:[...entries.values()]})
      return {rows:options.map(({id,name,subtitle})=>{
        const row=entries.get(id)
        return {id,name,revision:row.revision,bot:row.botName,botId:row.botId,next:row.next,subtitle}
      })}
    }

    const refs=selected(req.items),key=batchKey([chat,sid],refs)
    const resolve=(entries,[id,revision])=>{
      const row=entries.get(id)
      if(!row||row.revision!==revision){
        // Only preflight errors reach the renderer. The loop after reservation
        // maps later changes to a stopped batch with an exact sent count.
        throw Object.assign(Error('Review task selections again.'),{
          code:'bot/stale',details:{taskPicksRejected:true}
        })
      }
      return row
    }
    if(action==='mention-preview'){
      const entries=await lookup()
      const rows=refs.map(ref=>{
        const row=resolve(entries,ref)
        return {id:row.id,bot:row.botName,name:row.name,prompt:row.prompt()}
      })
      if(offers.size>=256)stale()
      const clientNonce=randomUUID()
      offers.set(clientNonce,{sid,key,until:now()+300000})
      return {rows,clientNonce}
    }
    const status=action==='mention-status'
    if((status?req.confirm!==undefined:req.confirm!==true)||typeof nonce!=='string'||!/^[\da-f-]{36}$/.test(nonce))stale()
    return rt.hivePageStore().withReceipts(async db=>{
      guard()
      // Never extend a replay. A crash during a DSH call leaves an explicit unknown.
      db.exec('CREATE TABLE IF NOT EXISTS mention_runs (nonce TEXT PRIMARY KEY, batch TEXT NOT NULL, sent INTEGER NOT NULL, state TEXT NOT NULL)')
      const prior=db.prepare('SELECT * FROM mention_runs WHERE nonce=?').get(nonce)
      if(prior){
        if(prior.batch!==key)stale()
        return {sent:prior.sent,state:prior.state}
      }
      // Read the exact prior batch inside the same queue. A lookup can never
      // redeem an outstanding offer, including if the original packet was lost.
      if(status)return {sent:0,state:'missing'}
      const offer=offers.get(nonce)
      offers.delete(nonce)
      if(!offer||offer.key!==key||offer.until<=now())stale()
      const entries=await lookup()
      for(const ref of refs)resolve(entries,ref)
      if(offer.until<=now())stale()
      db.prepare("INSERT INTO mention_runs VALUES (?,?,0,'unknown')").run(nonce,key)
      const save=db.prepare('UPDATE mention_runs SET sent=?,state=? WHERE nonce=?')
      let sent=0
      for(const ref of refs){
        if(sent){
          try{resolve(await lookup(),ref)}catch{
            guard()
            save.run(sent,'stopped',nonce)
            return {sent,state:'stopped'}
          }
        }
        guard()
        let result
        try{result=await service.run({id:ref[0]})}catch{return {sent,state:'unknown'}}
        guard()
        if(result?.code==='schedule_execution_pending'){
          save.run(sent,'pending',nonce)
          return {sent,state:'pending'}
        }
        if(result?.code||result?.id!==ref[0])return {sent,state:'unknown'}
        save.run(++sent,sent===refs.length?'delivered':'unknown',nonce)
      }
      return {sent,state:'delivered'}
    })
  }
}
