// Real Rakazo event compiler and SQLite, recording DSH session and HTTP responses.
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {randomUUID} from 'node:crypto'
const kit=createRequire(import.meta.url)(resolve(process.argv[2],'compiler.cjs'))
const load=(name,dir=process.argv[3])=>import(dir?pathToFileURL(resolve(dir,name+'.mjs')):'../../../integrations/rakazo/'+name+'.mjs')
const {routineEvents}=await load('routine-events')
const {pageLibrary}=await load('reply-pages')
const {routineMentions}=await load('routine-mentions')
const {pageRoutines}=await load('page-routines')
const home=mkdtempSync(join(tmpdir(),'hive-event-only-'))
const id='event-'+randomUUID(),bot={id:'lead',name:'Lead',model:'fixture'},sid='s'
const draft={botId:bot.id,title:'Review',prompt:'Explain'}
const serverId='mcp:test'
const source={id:serverId,name:'Demo',revision:'1',config:{url:'https://example.invalid/'}}
const seen=[],check=()=>{},clean=x=>x
let now=Date.now(),batch=[],ack=true,store,host,granted=true,polls=0,revoke=false
const native={catalog:async()=>[],submit:()=>assert.fail('a timed delivery was attempted')}
const rt={home,botOf:id=>id===bot.id?bot:null,chatOf:()=>sid,chatOwners:new Map([[sid,bot.id]]),
  groupVaultMask:()=>undefined,teamWriteLease:()=>1,assertTeamWriteLease:check,loadSecrets:async()=>{},
  hiveEventSources:()=>granted?[source]:[],hivePageStore:()=>store,withSessionLease:async(sid,work)=>work(),
  resolveAgent:async()=>{if(revoke)granted=false;return {session:{},followup:m=>seen.push(m),whenIdle:async()=>{}}}}
const delivery=async()=>({frame:({prompt})=>prompt,create:m=>({...m,id:randomUUID()}),flush:async()=>ack})
const event=eventId=>({eventId,name:'build',timestamp:new Date(now).toISOString(),data:{status:'failed'}})
async function request(url,{body}){
  const {id,method}=JSON.parse(body)
  const response=result=>Response.json({jsonrpc:'2.0',id,result})
  if(method==='server/discover')return response({capabilities:{extensions:{'io.modelcontextprotocol/events':{}}}})
  if(method==='events/list')return response({resultType:'complete',events:[
    {name:'build',title:'Build',delivery:['poll'],inputSchema:{type:'object',properties:{}}}]})
  assert.equal(method,'events/poll')
  polls++
  return response({resultType:'complete',cursor:'cursor-'+polls,events:batch,hasMore:false})
}
const start=()=>{
  store=pageLibrary(home,async()=>null,check)
  host=routineEvents(rt,()=>native,clean,{kit,request,delivery,now:()=>now})
}
const pending=(action,extra={})=>host.call({id,draft,action:'event-'+action,serverId,...extra},check)
try{
  start()
  const {token}=await pending('types')
  assert.ok(token)
  const form={token,name:'build',confirm:true,args:'{}',edits:[]}
  assert.equal((await pending('enable',{...form,draft:{...draft,prompt:'tampered'}})).error,'changed')
  assert.equal((await pending('enable',{...form,confirm:false})).error,'unavailable')
  assert.equal(host.local.list().length,0)
  batch=[event('old')]
  const initial=await pending('enable',form)
  assert.ok(initial.watch,JSON.stringify(initial))
  assert.equal((await pending('enable',form)).error,'changed')
  const task=host.local.list()[0],expected=initial.watch.version
  const call=action=>host.call({action:'event-'+action,expected,id,sessionId:sid,confirm:true},check)
  assert.equal(task.scheduledAt,undefined)
  assert.equal((await call('remove')).error,'changed')
  assert.equal(seen.length,0)
  console.log('PASS one confirmed task, no DSH timer, stale / altered form rejected, no old event or detached trigger')
  const service=host.local.service()
  const patch=active=>service.edit({action:'update',patch:{active},id,expectedUpdatedAt:host.local.list()[0].updatedAt})
  patch(false)
  now+=90000
  await host.tick()
  assert.equal(polls,1)
  patch(true)
  batch=[event('new'),event('new')]
  revoke=true
  assert.equal((await call('check')).watch.status,'permission')
  assert.equal(seen.length,0)
  granted=true;revoke=false
  assert.equal((await call('check')).watch.status,'delivered')
  assert.equal(seen.length,1)
  assert.equal(seen[0].source.kind,'schedule')
  assert.match(seen[0].content[0].text,/source_input_json/)
  assert.equal(service.history({id,limit:3}).records[0].messageId,seen[0].id)
  console.log('PASS disabled watch made no call, grant rechecked after restoring agent, same event recovered once')
  const mention=routineMentions(rt,host.local.service,clean,kit)
  const chat=bot.id
  const {rows}=await mention({action:'mention-list',chat},check)
  assert.equal(rows[0].id,id)
  const items=[{id,revision:rows[0].revision}]
  const {clientNonce}=await mention({action:'mention-preview',chat,items},check)
  for(let n=0;n<2;n++)assert.equal((await mention({action:'mention-run',chat,items,clientNonce,confirm:true},check)).sent,1)
  assert.equal(seen.length,2)
  const page={id:'page',selected:1,version:1,botId:chat}
  await store.withReceipts(db=>db.prepare('INSERT INTO pages VALUES (?,?,0,?)').run(page.id,1,now))
  const handler=pageRoutines(rt,host.local.service,async()=>host.local.list()[0])
  const invoke=req=>store.withReceipts(db=>handler(db,page,{routineId:id,pageId:page.id,expected:1,version:1,...req},check,clean))
  const offer=await invoke({op:'routine-preview'})
  for(let n=0;n<2;n++)await invoke({op:'routine-run',clientNonce:offer.clientNonce,revision:offer.revision,confirm:true})
  assert.equal(seen.length,3)
  assert.equal(seen[2].content[0].text,draft.prompt)
  console.log('PASS mention and page confirmations independently replayed, one send each, manual prompts carry no source')
  host.dispose();store.dispose()
  if(process.argv[4]){
    const {pageLibrary:old}=await load('reply-pages',process.argv[4])
    const {routineEvents:oldEvents}=await load('routine-events',process.argv[4])
    store=old(home,async()=>null,check)
    const oldHost=oldEvents(rt,()=>native,clean,{kit,request,now:()=>now+100000})
    const before=polls
    await oldHost.tick()
    assert.equal(polls,before)
    assert.equal(seen.length,3)
    oldHost.dispose();store.dispose()
    console.log('PASS previous desktop opened the profile without a timer, poll or delivery')
  }
  start()
  assert.equal((await call('check')).watch.count,1)
  assert.equal(host.local.service().history({id,limit:10}).records.length,3)
  batch=[event('lost')]
  ack=false
  assert.equal((await call('check')).watch.status,'unknown')
  const before=polls
  now+=100000
  await host.tick()
  assert.equal((await call('check')).watch.status,'unknown')
  assert.equal(polls,before)
  assert.equal(seen.length,4)
  assert.equal(host.local.service().history({id,limit:10}).records.length,3)
  console.log('PASS reopen retained receipts, unacknowledged session blocks automatic and manual resend')
}finally{
  host?.dispose();store?.dispose()
  rmSync(home,{recursive:true,force:true})
}
