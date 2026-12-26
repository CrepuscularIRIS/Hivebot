// Polling owns only the MCP cursor. DSH owns timing, instructions, permissions,
// queueing and receipt history. Network I/O never holds the SQLite queue.
import {createRequire} from 'node:module'
import {createHash,randomUUID} from 'node:crypto'
import {existsSync} from 'node:fs'
import {join} from 'node:path'
import {eventSource} from './event-source.mjs'
const require=createRequire(import.meta.url)
const reject=eventCode=>{throw Object.assign(Error('Check the event trigger.'),{eventCode})}
const digest=data=>createHash('sha256').update(JSON.stringify(data)).digest('hex')
const schema='CREATE TABLE IF NOT EXISTS event_watches (id TEXT PRIMARY KEY, body TEXT NOT NULL)'
const read=(db,id)=>{
  const row=db.prepare('SELECT body FROM event_watches WHERE id=?').get(id)
  return row?JSON.parse(row.body):null
}
const write=(db,w)=>db.prepare('INSERT OR REPLACE INTO event_watches VALUES (?,?)').run(w.id,JSON.stringify(w))
function failure(error){
  if(error?.eventCode)return error.eventCode
  if([401,403].includes(error?.status)||/event access/.test(error?.message))return 'permission'
  if(/arguments/.test(error?.message))return 'arguments'
  if(error?.retryable||['AbortError','TimeoutError','TypeError'].includes(error?.name))return 'offline'
  return 'invalid'
}
function summary(w){
  if(!w)return null
  const {version,source,event,filter,status,time,delivered,count,gap}=w
  return {version,source,event,filter,status,time,delivered,count,gap}
}
export function routineEvents(rt,getService,redact,{kit,request,now=Date.now}={}){
  const api=()=>kit??require('./upstream/page-kit/compiler.cjs')
  const stop=new AbortController(),catalogs=new Map(),running=new Set()
  let ticking=false,timer
  const storage=(check,fn)=>rt.hivePageStore().withReceipts(db=>{
    check()
    if(stop.signal.aborted)reject('closed')
    db.exec(schema)
    return fn(db)
  })
  function sources(botId){return rt.hiveEventSources?.(botId)??[]}
  async function target(id,sid,check,service){
    if(!service?.submit)reject('unavailable')
    const task=(await service.catalog()).find(t=>t.id===id)
    check()
    const botId=rt.chatOwners.get(sid),bot=botId&&rt.botOf(botId)
    if(!task||!bot||rt.chatOf(botId)!==sid||rt.taskOwners?.has(sid)||rt.groupOwners?.has(sid)||
      rt.pastOwners?.has(sid)||task.target?.kind!=='session'||task.target.sessionId!==sid||
      task.mode==='script'||task.computerPromptHash||typeof task.prompt!=='string'||service!==getService())reject('unavailable')
    const mask=rt.groupVaultMask(sid)
    return {botId,active:task.status==='active',title:task.title,prompt:task.prompt,updatedAt:task.updatedAt,
      clean:text=>redact(mask?mask(text):text),
      binding:digest([id,sid,task.createdAt,task.prompt,task.title,task.target,botId,bot.model,bot.name])}
  }
  function connect(owner,serverId,check,revision){
    const source=sources(owner.botId).find(s=>s.id===serverId)
    if(!source)reject('permission')
    if(revision&&source.revision!==revision)reject('changed')
    const authorized=()=>{
      check()
      const current=sources(owner.botId).find(s=>s.id===serverId)
      if(!current||current.revision!==source.revision||stop.signal.aborted)reject('permission')
    }
    const signal=AbortSignal.any([stop.signal,AbortSignal.timeout(12000)])
    const client=eventSource(source.config,owner.clean,signal,authorized,api(),request)
    return {source,client,authorized}
  }
  async function poll(saved,check){
    const {id,sid,version,event,binding,revision}=saved
    if(running.has(id)||saved.status==='unknown')return saved
    running.add(id)
    const change=patch=>storage(check,db=>{
      const w=read(db,id)
      if(!w||w.version!==version)reject('changed')
      Object.assign(w,patch,{time:now(),due:now()+(patch.delay??60000)})
      write(db,w)
      return w
    })
    try{
      // A manual check might have committed while the ticker was waiting for
      // secrets or another bot. Never poll from a stale snapshot or removed row.
      const latest=await storage(check,db=>read(db,id))
      if(!latest||latest.version!==version||latest.status==='unknown')return latest
      saved=latest
      const service=getService()
      const current=async()=>{
        const owner=await target(id,sid,check,service)
        if(!owner.active)reject('paused')
        if(owner.binding!==binding)reject('changed')
        return owner
      }
      const owner=await current()
      await rt.prepareHiveEvents?.(owner.botId,event.serverId)
      await current()
      const {client,authorized}=connect(owner,event.serverId,check,revision)
      const result=await client.poll(event,saved.previous?.mcp,revision)
      const out=api().mcpWatchOutcome(result,saved.previous,new Date(now()),saved.filter)
      const delay=Math.max(30000,out.delayMs)
      const progress={previous:out.state,gap:out.batch.gap,delay}
      await current()
      authorized()
      if(!out.changed)return await change({...progress,status:'waiting'})
      // DSH can commit inbox data before writing its receipt. Reserve the
      // cursor before submit and stop automatic retry if the outcome is unknown.
      const text=JSON.stringify({event:event.name,gap:out.batch.gap,
        events:out.batch.events.map(({timestamp,data})=>({timestamp,data:JSON.parse(data)}))})
      await change({...progress,status:'unknown'})
      try{
        await current()
        authorized()
        await service.submit(id,{text})
      }catch(error){
        if(error?.code==='SOURCE_TASK_BUSY')return await change({previous:saved.previous,status:'busy'})
        if(error?.eventCode)return await change({previous:saved.previous,status:error.eventCode})
        return await change({status:'unknown'})
      }
      return await change({status:'delivered',delivered:now(),count:(saved.count??0)+1,delay})
    }catch(e){
      return await change({status:failure(e)})
    }
    finally{running.delete(id)}
  }
  const list=async check=>storage(check,db=>db.prepare('SELECT body FROM event_watches').all().map(row=>JSON.parse(row.body)))
  async function tick(){
    if(ticking||stop.signal.aborted||!getService()||rt.hasLoaded?.()===false||!rt.home||
        !existsSync(join(rt.home,'hive-pages.sqlite')))return
    ticking=true
    try{
      const lease=rt.teamWriteLease(),check=()=>rt.assertTeamWriteLease(lease)
      for(const w of await list(check)){
        if(now()<w.due||w.status==='unknown'||stop.signal.aborted)continue
        await rt.loadSecrets()
        check()
        await poll(w,check)
      }
    }finally{ticking=false}
  }
  async function handle(req,check){
    const {id,sessionId:sid,action,serverId}=req
    if(typeof id!=='string'||typeof sid!=='string'||!id||!sid)reject('unavailable')
    const service=getService()
    const owner=await target(id,sid,check,service)
    const saved=await storage(check,db=>read(db,id))
    if(saved&&saved.sid!==sid)reject('changed')
    if(action==='event-state')return {watch:summary(saved)}
    if((saved?.version??null)!==(req.expected??null)||running.has(id))reject('changed')
    if(action==='event-remove'){
      if(!saved||req.confirm!==true)reject('changed')
      await storage(check,db=>{
        if(read(db,id)?.version!==saved.version||running.has(id))reject('changed')
        db.prepare('DELETE FROM event_watches WHERE id=?').run(id)
      })
      return {watch:null}
    }
    if(!owner.active)reject('paused')
    if(action==='event-check'&&saved)return {watch:summary(await poll(saved,check))}
    if(action==='event-servers'){
      await rt.prepareHiveEvents?.(owner.botId)
      check()
      return {servers:sources(owner.botId).map(({id,name})=>({id,name:owner.clean(name)}))}
    }
    if(action==='event-types'){
      const {client,source}=connect(owner,serverId,check)
      const types=await client.catalog()
      for(const [key,v] of catalogs)if(v.until<=now())catalogs.delete(key)
      if(catalogs.size>=256)reject('busy')
      const token=randomUUID()
      catalogs.set(token,{id,sid,serverId,revision:source.revision,binding:owner.binding,until:now()+300000})
      return {types,token}
    }
    if(action!=='event-enable'||req.confirm!==true)reject('unavailable')
    const offer=catalogs.get(req.token)
    if(!offer||offer.until<=now()||offer.id!==id||offer.sid!==sid||offer.binding!==owner.binding||
      offer.serverId!==serverId||owner.updatedAt!==req.updatedAt)reject('changed')
    const {client,source,authorized}=connect(owner,serverId,check,offer.revision)
    const {revision}=source
    const helpers=api()
    if(typeof req.args!=='string'||req.args.length>16384||!Array.isArray(req.edits)||req.edits.length>20||
      req.edits.some(e=>typeof e?.name!=='string'||typeof e.value!=='string'||typeof e.kind!=='string'))reject('arguments')
    const args=helpers.applyMcpEventFilterEdits(req.args,req.edits)
    const parsed=helpers.McpRoutineEventSchema.safeParse({serverId,name:req.name,arguments:args.arguments})
    const filter=req.filter?helpers.RoutineEventFilterSchema.safeParse(req.filter):null
    if(args.error||!parsed.success||(filter&&!filter.success))reject('arguments')
    const event=parsed.data,configText=JSON.stringify([event.arguments,filter?.data])
    if(redact(configText)!==configText||/"[^"]*(?:password|secret|token|authorization|api[_-]?key)[^"]*"\s*:/i.test(configText))reject('arguments')
    const result=await client.poll(event,null,revision)
    const previous=helpers.mcpWatchOutcome(result,null,new Date(now()),filter?.data).state
    const actual=await target(id,sid,check,service)
    if(!actual.active||actual.binding!==offer.binding)reject('changed')
    const w={id,sid,version:randomUUID(),binding:owner.binding,revision,source:owner.clean(source.name),
      event,filter:filter?.data,previous,status:'waiting',time:now(),due:now()+Math.max(30000,result.nextPollMs),count:0}
    await storage(check,db=>{
      authorized()
      if((read(db,id)?.version??null)!==(req.expected??null)||running.has(id)||offer.until<=now())reject('changed')
      write(db,w)
      catalogs.delete(req.token)
    })
    return {watch:summary(w)}
  }
  return {
    async call(req,check){try{return await handle(req,check)}catch(e){return {error:failure(e)}}},
    tick,
    async forget(id){
      if(!rt.home||!existsSync(join(rt.home,'hive-pages.sqlite')))return
      const lease=rt.teamWriteLease()
      await storage(()=>rt.assertTeamWriteLease(lease),db=>db.prepare('DELETE FROM event_watches WHERE id=?').run(id))
    },
    start(){
      if(timer)return
      timer=setInterval(()=>{void tick().catch(()=>{})},5000)
      timer.unref()
    },
    dispose(){stop.abort();clearInterval(timer);catalogs.clear()}
  }
}
