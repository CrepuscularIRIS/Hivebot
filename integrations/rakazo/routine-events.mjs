// DSH owns timed tasks. Event-only prompts live with the cursor and use
// DSH Session delivery directly. No network I/O holds the SQLite queue.
import {eventTasks,draftTask,eventId,schema,read,write} from './event-only.mjs'
import {createRequire} from 'node:module'
import {createHash,randomUUID} from 'node:crypto'
import {existsSync} from 'node:fs'
import {join} from 'node:path'
import {workspace,watchConfig} from './file-watch.mjs'
import {outputWatch} from './source-watch.mjs'
import {webChecks} from './web-watch.mjs'
import {eventSource} from './event-source.mjs'
const require=createRequire(import.meta.url)
const reject=eventCode=>{throw Object.assign(Error('Check the event trigger.'),{eventCode})}
const digest=data=>createHash('sha256').update(JSON.stringify(data)).digest('hex')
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
  return {version,source,event,filter,status,time,delivered,count,gap,
    ...(['web','output'].includes(w.task?.trigger)?{paused:w.task.status==='paused',updatedAt:w.task.updatedAt,stock:w.previous?.restock?.availability,detail:w.detail,lastChange:w.lastChange,due:w.due}:{}),
    ...(w.task?.trigger==='files'?{files:w.files,detail:w.detail,lastChange:w.lastChange,due:w.due}:{})}
}
export function routineEvents(rt,getService,redact,{kit,request,delivery,reader,http,now=Date.now}={}){
  const api=()=>kit??require('./upstream/page-kit/compiler.cjs')
  const stop=new AbortController(),catalogs=new Map(),running=new Set()
  const output=()=>outputWatch(rt,api(),reader??require('./upstream/page-kit/web.cjs'),connect,stop.signal,now)
  const web=()=>webChecks(api(),{reader,http,signal:stop.signal})
  const local=eventTasks(rt,getService,running,redact,delivery,now)
  let ticking=false,timer
  const storage=(check,fn)=>rt.hivePageStore().withReceipts(db=>{
    check()
    if(stop.signal.aborted)reject('closed')
    db.exec(schema)
    return fn(db)
  })
  function sources(botId){return rt.hiveEventSources?.(botId)??[]}
  async function target(id,sid,check,service,draft){
    if(!service?.submit)reject('unavailable')
    const task=draft??(eventId(id)?local.list():await service.catalog()).find(t=>t.id===id)
    check()
    const botId=rt.chatOwners.get(sid),bot=botId&&rt.botOf(botId)
    if(!task||!bot||rt.chatOf(botId)!==sid||rt.taskOwners?.has(sid)||rt.groupOwners?.has(sid)||
      rt.pastOwners?.has(sid)||task.target?.kind!=='session'||task.target.sessionId!==sid||
      task.mode==='script'||task.computerPromptHash||typeof task.prompt!=='string'||service!==getService())reject('unavailable')
    const mask=rt.groupVaultMask(sid)
    return {botId,active:task.status==='active',title:task.title,prompt:task.prompt,updatedAt:task.updatedAt,
      clean:text=>redact(mask?mask(text):text),
      binding:digest([id,sid,task.kind==='event'?null:task.createdAt,task.prompt,task.title,task.target,botId,bot.model,bot.name])}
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
    const files=saved.task?.trigger==='files',online=saved.task?.trigger==='web',result=saved.task?.trigger==='output'
    if(running.has(id)||saved.status==='unknown')return saved
    running.add(id)
    const change=patch=>storage(check,db=>{
      const w=read(db,id)
      if(!w||w.version!==version||w.task?.updatedAt!==saved.task?.updatedAt)reject('changed')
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
      let authorized,progress,text,changed
      if(result){
        const engine=output()
        const guard=()=>{
          check()
          const task=local.list().find(row=>row.id===id)
          if(task?.updatedAt!==saved.task.updatedAt||task.status!=='active')reject('changed')
        }
        const plan=await engine.prepare(owner,sid,event,guard,saved.pin)
        await current()
        const out=await engine.inspect(plan,saved.previous)
        authorized=plan.authorized
        changed=out.changed
        progress={previous:out.state,retrying:false,delay:event.everyMinutes*60000}
        if(changed){
          const detail=owner.clean(out.state.detail??'The checked output changed.')
          progress.detail=detail
          progress.lastChange=now()
          text=JSON.stringify({event:event.kind,detail})
        }
      }else if(online){
        authorized=()=>{check();stop.signal.throwIfAborted()}
        authorized()
        const out=await web().inspect(event,saved.previous,new Date(now()),id,owner.clean)
        changed=out.changed
        progress={previous:out.state,delay:event.everyMinutes*60000}
        if(changed){
          progress.detail=out.detail
          progress.lastChange=now()
          text=JSON.stringify({event:event.kind,detail:out.detail})
        }
      }else if(files){
        const folder=await workspace(rt,owner,()=>{check();stop.signal.throwIfAborted()},revision)
        authorized=folder.authorized
        const reading=await folder.reading(api(),event.paths)
        const out=api().compareReading(saved.previous,reading,new Date(now()))
        changed=out.changed
        progress={previous:out.state,files:reading.count,delay:event.everyMinutes*60000}
        if(changed){
          const detail=owner.clean(out.state.detail??'The watched files changed.')
          progress.previous.detail=detail
          progress.detail=detail
          progress.lastChange=now()
          text=JSON.stringify({event:'files',detail})
        }
      }else{
        await rt.prepareHiveEvents?.(owner.botId,event.serverId)
        await current()
        const conn=connect(owner,event.serverId,check,revision)
        authorized=conn.authorized
        const result=await conn.client.poll(event,saved.previous?.mcp,revision)
        const out=api().mcpWatchOutcome(result,saved.previous,new Date(now()),saved.filter)
        changed=out.changed
        progress={previous:out.state,gap:out.batch.gap,delay:Math.max(30000,out.delayMs)}
        if(changed)text=JSON.stringify({event:event.name,gap:out.batch.gap,
          events:out.batch.events.map(({timestamp,data})=>({timestamp,data:JSON.parse(data)}))})
      }
      await current()
      authorized()
      if(!changed)return await change({...progress,status:'waiting'})
      // DSH can commit inbox data before writing its receipt. Reserve the
      // cursor before submit and stop automatic retry if the outcome is unknown.
      await change({...progress,status:'unknown'})
      try{
        await current()
        authorized()
        if(saved.task)await local.send(id,text,authorized)
        else await service.submit(id,{text})
      }catch(error){
        if(error?.code==='SOURCE_TASK_BUSY')return await change({previous:saved.previous,status:'busy'})
        if(error?.eventCode)return await change({previous:saved.previous,status:error.eventCode})
        return await change({status:'unknown'})
      }
      return await change({status:'delivered',delivered:now(),count:(saved.count??0)+1,delay:progress.delay})
    }catch(e){
      const status=failure(e)
      if(result){
        const delay=event.everyMinutes*60000
        if(event.kind==='tool'&&['output-call','offline'].includes(status)&&!saved.retrying)
          return await change({status:'output-retry',retrying:true,delay})
        return await change({status,retrying:false,delay,
          task:{...saved.task,status:'paused',updatedAt:new Date(Math.max(now(),Date.parse(saved.task.updatedAt)+1)).toISOString()}})
      }
      if(online&&status.startsWith('web-')&&status!=='web-retry'){
        // Persistent failures stop outbound traffic. A resumed unreadable
        // product gets three new attempts, as in the upstream comparator.
        return await change({status,previous:{...saved.previous,outcome:'failed'},
          task:{...saved.task,status:'paused',updatedAt:new Date(Math.max(now(),Date.parse(saved.task.updatedAt)+1)).toISOString()}})
      }
      return await change({status,...(files||online?{delay:event.everyMinutes*60000}:{})})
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
        if(w.task?.status==='paused'||now()<w.due||w.status==='unknown'||stop.signal.aborted)continue
        await rt.loadSecrets()
        check()
        await poll(w,check)
      }
    }finally{ticking=false}
  }
  async function handle(req,check){
    const {id,action,serverId}=req
    const draft=req.draft?draftTask(rt,id,req.draft,redact):null
    const sid=draft?.target.sessionId??req.sessionId
    if(draft&&!['event-state','event-servers','event-types','event-enable','event-browse','event-files','event-web-review','event-web','event-output-servers','event-output-list','event-output-review','event-output'].includes(action))reject('unavailable')
    if(typeof id!=='string'||typeof sid!=='string'||!id||!sid)reject('unavailable')
    const service=getService()
    const owner=await target(id,sid,check,service,draft)
    const saved=await storage(check,db=>read(db,id))
    if(saved&&(draft||saved.sid!==sid))reject('changed')
    if(action==='event-state')return {watch:summary(saved)}
    // Rakazo does not allow a watch alongside crons. Older Hivebot profiles
    // may manage an existing link, but removing it cannot create a new one.
    if(!draft&&!saved)reject('unavailable')
    if((saved?.version??null)!==(req.expected??null)||running.has(id)||local.pending.has(id))reject('changed')
    if(action==='event-remove'){
      if(!saved||saved.task||req.confirm!==true)reject('changed')
      await storage(check,db=>{
        if(read(db,id)?.version!==saved.version||running.has(id))reject('changed')
        db.prepare('DELETE FROM event_watches WHERE id=?').run(id)
      })
      return {watch:null}
    }
    const result=['event-output-servers','event-output-list','event-output-review','event-output'].includes(action)
    const online=action==='event-web-review'||action==='event-web'||result
    if(!owner.active&&!online)reject('paused')
    if(action==='event-check'&&saved)return {watch:summary(await poll(saved,check))}
    const files=action==='event-files'||action==='event-browse'
    if(!draft&&(files!==(saved.task?.trigger==='files')||result!==(saved.task?.trigger==='output')||
      (online&&!result)!==(saved.task?.trigger==='web')))reject('unavailable')
    if(action==='event-output-servers'){
      await rt.prepareHiveEvents?.(owner.botId)
      check()
      return {servers:sources(owner.botId).map(({id,name})=>({id,name:owner.clean(name)}))}
    }
    if(action==='event-output-list'){
      const {choices}=await output().tools(owner,sid,serverId,check)
      return {tools:choices.map(({name,fields})=>({name,fields}))}
    }
    if(action==='event-output-review'){
      const {event,pin,label}=await output().prepare(owner,sid,req.event,check)
      for(const [key,v] of catalogs)if(v.until<=now())catalogs.delete(key)
      if(catalogs.size>=256)reject('busy')
      const token=randomUUID()
      catalogs.set(token,{id,sid,online:true,result:true,pin,revision:digest(event),binding:owner.binding,
        version:saved?.version,updatedAt:owner.updatedAt,until:now()+300000})
      return {event,label,token}
    }
    if(action==='event-web-review'){
      const client=web(),event=client.config(req.event,owner.clean)
      for(const [key,v] of catalogs)if(v.until<=now())catalogs.delete(key)
      if(catalogs.size>=256)reject('busy')
      const token=randomUUID()
      catalogs.set(token,{id,sid,online:true,revision:digest(event),binding:owner.binding,
        version:saved?.version,updatedAt:owner.updatedAt,until:now()+300000})
      return {event,site:client.site(event.url),token}
    }
    if(action==='event-browse'){
      const folder=await workspace(rt,owner,check)
      const result=await folder.browse(req.path,req.offset)
      if(req.token&&catalogs.get(req.token)?.revision!==folder.revision)reject('folder-changed')
      for(const [key,v] of catalogs)if(v.until<=now())catalogs.delete(key)
      if(catalogs.size>=256)reject('busy')
      const token=randomUUID()
      catalogs.set(token,{id,sid,files:true,revision:folder.revision,binding:owner.binding,until:now()+300000})
      if(req.token)catalogs.delete(req.token)
      return {...result,token}
    }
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
    if((action!=='event-enable'&&!files&&!online)||req.confirm!==true)reject('unavailable')
    const offer=catalogs.get(req.token)
    if(!offer||!!offer.result!==result||!!offer.online!==online||!!offer.files!==files||offer.until<=now()||offer.id!==id||offer.sid!==sid||offer.binding!==owner.binding||
      offer.serverId!==serverId||owner.updatedAt!==req.updatedAt)reject('changed')
    const helpers=api()
    let w,authorized
    if(result){
      if(offer.used||offer.version!==saved?.version||offer.updatedAt!==owner.updatedAt||offer.revision!==digest(req.event))reject('changed')
      offer.used=true
      const engine=output()
      const plan=await engine.prepare(owner,sid,req.event,check,offer.pin)
      const actual=await target(id,sid,check,service,draft)
      if(actual.updatedAt!==owner.updatedAt||actual.binding!==offer.binding||offer.until<=now())reject('changed')
      const {event,pin,label}=plan
      authorized=plan.authorized
      const {state:previous}=await engine.inspect(plan,null)
      w={id,sid,version:randomUUID(),binding:owner.binding,event,pin,source:label,previous,status:'waiting',
        time:now(),due:now()+event.everyMinutes*60000,count:0}
    }else if(online){
      const client=web(),event=client.config(req.event,owner.clean)
      if(offer.revision!==digest(event)||offer.updatedAt!==owner.updatedAt||offer.version!==saved?.version||offer.used)reject('changed')
      // Consume the precise review before performing even the baseline GET.
      offer.used=true
      authorized=()=>{check();stop.signal.throwIfAborted()}
      authorized()
      const {state:previous}=await client.inspect(event,null,new Date(now()),id,owner.clean)
      w={id,sid,version:randomUUID(),binding:owner.binding,event,previous,status:'waiting',
        time:now(),due:now()+event.everyMinutes*60000,count:0}
    }else if(files){
      const event=watchConfig(helpers,req.paths,req.everyMinutes,owner.clean)
      const folder=await workspace(rt,owner,check,offer.revision)
      authorized=folder.authorized
      const reading=await folder.reading(helpers,event.paths)
      const previous=helpers.compareReading(null,reading,new Date(now())).state
      w={id,sid,version:randomUUID(),binding:owner.binding,revision:folder.revision,event,previous,
        status:'waiting',time:now(),due:now()+event.everyMinutes*60000,count:0,files:reading.count}
    }else{
      const conn=connect(owner,serverId,check,offer.revision)
      const {client,source}=conn
      authorized=conn.authorized
      const {revision}=source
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
      w={id,sid,version:randomUUID(),binding:owner.binding,revision,source:owner.clean(source.name),
        event,filter:filter?.data,previous,status:'waiting',time:now(),due:now()+Math.max(30000,result.nextPollMs),count:0}
    }
    const actual=await target(id,sid,check,service,draft?draftTask(rt,id,req.draft,redact):null)
    if((!actual.active&&!online)||actual.binding!==offer.binding)reject('changed')
    await storage(check,db=>{
      authorized()
      const prev=read(db,id)
      if((prev?.version??null)!==(req.expected??null)||running.has(id)||local.pending.has(id)||
        prev?.task?.updatedAt!==saved?.task?.updatedAt||offer.until<=now())reject('changed')
      if(draft){
        const stamp=new Date(now()).toISOString()
        w.task={...draft,createdAt:stamp,updatedAt:stamp,...(files?{trigger:'files'}:online?{trigger:result?'output':'web'}:{})}
      }else if(prev?.task){
        w.task={...prev.task,...(online?{status:'active'}:{}),updatedAt:new Date(Math.max(now(),Date.parse(prev.task.updatedAt)+1)).toISOString()}
        w.records=prev.records
        w.pruned=prev.pruned
      }
      write(db,w)
      catalogs.delete(req.token)
    })
    return {watch:summary(w)}
  }
  return {
    async call(req,check){try{return await handle(req,check)}catch(e){return {error:failure(e)}}},
    tick,local,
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
