// Only the desktop channel can invoke these operations. The opaque viewer
// supplies an id, never the prompt, target, revision or consent.
import {createHash,randomUUID} from 'node:crypto'

export const pageRunSchema='CREATE TABLE IF NOT EXISTS page_runs ('+
  'nonce TEXT PRIMARY KEY, page TEXT NOT NULL REFERENCES pages ON DELETE CASCADE, version INTEGER NOT NULL,'+
  'bot TEXT NOT NULL, routine TEXT NOT NULL, revision TEXT NOT NULL, sent INTEGER NOT NULL);'

const reject=()=>{throw Error('This task is unavailable for this page. Check Scheduled tasks.')}
const stale=()=>{throw Error('The page or task changed. Reopen the page and review it again.')}
const uncertain=()=>{throw Error('Delivery is unconfirmed. Check the task history before running again.')}
const fields=new Set(['op','pageId','version','expected','routineId','revision','clientNonce','confirm'])
export const fingerprint=(sid,bot,task)=>createHash('sha256').update(JSON.stringify([
  sid,bot.id,bot.name,bot.model,task.id,task.updatedAt,task.status,task.title,task.prompt,
  task.target,task.kind,task.time,task.timeZone,task.weekdays,task.expression,task.everySeconds,task.scheduledAt,
  task.rrule,task.createdAt,task.involvedSessionIds
])).digest('hex')

// pageLibrary serializes calls and fences every change with the team write
// lease. Reserve before crossing into DSH. An uncertain dispatch must never
// be converted into another model turn by a retry, even after a restart.
export function pageRoutines(rt,getService,teamTask,now=Date.now){
  const offers=new Map()
  return async(db,page,req,check,redact)=>{
    if(!page.botId||page.groupId||page.shared||page.managed||page.id!==req.pageId||
      page.selected!==req.version||req.expected!==req.version||Object.keys(req).some(k=>!fields.has(k)))reject()
    const {op,routineId:id,clientNonce:nonce,revision}=req
    if(!['routine-preview','routine-run','routine-dismiss'].includes(op)||typeof id!=='string'||!/^[-\w]{1,128}$/.test(id))reject()
    for(const [key,offer] of offers)if(offer.until<=now())offers.delete(key)
    if(op!=='routine-preview'&&(typeof nonce!=='string'||!/^[\da-f-]{36}$/.test(nonce)))reject()
    if(op==='routine-dismiss'){
      if(offers.get(nonce)?.page===page.id)offers.delete(nonce)
      return {ok:true}
    }
    const bot=rt.botOf(page.botId)
    const sid=bot&&rt.chatOf(bot.id)
    const service=getService()
    const owned=()=>sid&&rt.botOf(page.botId)?.id===page.botId&&rt.chatOf(page.botId)===sid&&
      rt.chatOwners.get(sid)===page.botId&&!rt.taskOwners?.has(sid)&&!rt.groupOwners?.has(sid)&&
      !rt.pastOwners?.has(sid)&&service&&service===getService()
    if(!owned())reject()
    const task=await teamTask(id,sid)
    check()
    if(!owned()||!task||task.id!==id||task.target?.kind!=='session'||task.target.sessionId!==sid||
      task.mode==='script'||task.computerPromptHash||typeof task.prompt!=='string')reject()
    const botNow=rt.botOf(page.botId)
    const current=fingerprint(sid,botNow,task)
    if(op==='routine-run'){
      if(req.confirm!==true||typeof revision!=='string'||!/^[a-f0-9]{64}$/.test(revision))reject()
      const prior=db.prepare('SELECT * FROM page_runs WHERE nonce=?').get(nonce)
      if(prior){
        if(prior.page!==page.id||prior.bot!==page.botId||prior.version!==req.version||
          prior.revision!==revision||prior.routine!==id)reject()
        if(!prior.sent)uncertain()
        return {delivered:true}
      }
    }
    if(page.version!==page.selected||task.status!=='active')stale()
    if(op==='routine-preview'){
      if(offers.size>=256)reject()
      const token=randomUUID()
      offers.set(token,{page:page.id,version:page.version,revision:current,until:now()+300000})
      const mask=rt.groupVaultMask(sid)
      const safe=value=>redact(mask?mask(value):value)
      return {name:safe(task.title),bot:safe(botNow.name),prompt:safe(task.prompt),revision:current,clientNonce:token}
    }
    const offer=offers.get(nonce)
    offers.delete(nonce)
    if(!offer||offer.page!==page.id||offer.version!==page.version||offer.revision!==current||revision!==current)stale()
    check()
    db.prepare('INSERT INTO page_runs VALUES (?,?,?,?,?,?,0)').run(nonce,page.id,page.version,page.botId,id,revision)
    let result
    try{result=await service.run({id})}catch{uncertain()}
    check()
    if(result?.code==='schedule_execution_pending')throw Error('Already running or recently delivered. Check deliveries.')
    if(result?.code||result?.id!==id)uncertain()
    db.prepare('UPDATE page_runs SET sent=1 WHERE nonce=?').run(nonce)
    return {delivered:true}
  }
}
