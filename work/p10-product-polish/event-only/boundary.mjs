// Exercise the installed DS-Bot endpoint and real local store. Only the host
// services are fixtures. No desktop, model, plugins or outside accounts.
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {randomUUID} from 'node:crypto'
const load=name=>import(pathToFileURL(resolve(process.argv[2],name)))
const {install}=await load('schedules.js')
const {pageLibrary}=await load('reply-pages.mjs')
const {schema,write}=await load('event-only.mjs')
const home=mkdtempSync(join(tmpdir(),'hive-schedule-scope-'))
const store=pageLibrary(home,async()=>null,()=>{})
const id='event-'+randomUUID(),bot={id:'lead',name:'Lead'},sid='s'
const task={id,botId:bot.id,title:'Local task',prompt:'LOCAL-ONLY',target:{kind:'session',sessionId:sid},kind:'event',status:'active'}
const native={edit:async()=>{},catalog:async()=>[],create:async()=>{}}
const ctx={get:name=>name==='schedule'?native:undefined,effect:()=>{},on:()=>{}}
const rt={home,ctx,state:{},teamTools:[],loadSecrets:async()=>{},chatOwners:new Map([[sid,bot.id]]),
  botOf:key=>key===bot.id?bot:undefined,roomOf:()=>undefined,chatOf:()=>sid,readOnly:()=>undefined,
  groupVaultMask:()=>undefined,hivePageStore:()=>store,teamWriteLease:()=>1,assertTeamWriteLease:()=>{}}
process.env.DS_BOT_APP='1'
try{
  install(rt)
  store.withEventRows(db=>{db.exec(schema);write(db,{id,sid,task})})
  const remote={remote:true}
  const local=await rt.scheduleEndpoint('schedules',{}, {remote:false})
  assert.equal(local.tasks[0].id,id)
  const hidden=await rt.scheduleEndpoint('schedules',{},remote)
  assert.deepEqual(hidden.tasks,[])
  for(const action of ['schedule-delete','schedule-pause'])
    await assert.rejects(async()=>rt.scheduleEndpoint(action,{id,sessionId:sid},remote))
  const created=await rt.scheduleEndpoint('schedule-create',{target:bot.id,title:'Test',prompt:'Check',
    when:{kind:'daily',time:'09:00',timeZone:'UTC'}},remote)
  console.log('Remote timer create response, local rows:',created.tasks.filter(t=>t.id===id).length)
  assert.deepEqual(created.tasks,[])
  assert.deepEqual((await rt.scheduleEndpoint('schedule-enable',{},remote)).tasks,[])
  assert.equal((await rt.scheduleEndpoint('schedules',{})).tasks[0].status,'active')
  console.log('PASS local event task hidden from remote list, create and enable responses, remote pause and delete refused')
}finally{
  store.dispose()
  rmSync(home,{recursive:true,force:true})
}
