// Exercised on CI against the pinned Rakazo build. Real profile SQLite and
// protocol serialization, injected response stream, clock and recording DSH.
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
const kit=createRequire(import.meta.url)(resolve(process.argv[2],'compiler.cjs'))
const load=(name,dir=process.argv[3])=>import(dir?pathToFileURL(resolve(dir,name+'.mjs')):'../../../integrations/rakazo/'+name+'.mjs')
const {routineEvents}=await load('routine-events')
const {pageLibrary}=await load('reply-pages')
const home=mkdtempSync(join(tmpdir(),'hive-events-'))
const bot={id:'nova',name:'Nova',model:'test'}
const task={id:'a',target:{kind:'session',sessionId:'s'},title:'Review',prompt:'Notify me',status:'active',updatedAt:'now'}
const source={id:'mcp:builds',name:'Builds',revision:'rev1',config:{url:'https://events.invalid/api',headers:{authorization:'Bearer TEST-HEADER-VALUE'}}}
let store,host,granted=true,now=10,scenario='initial',requests=0,version,last
const sends=[]
const rt={home,botOf:id=>id===bot.id?bot:null,chatOf:()=> 's',chatOwners:new Map([['s',bot.id]]),
  groupVaultMask:()=>undefined,teamWriteLease:()=>1,assertTeamWriteLease:()=>{},loadSecrets:async()=>{},
  hiveEventSources:()=>granted?[source]:[],hivePageStore:()=>store}
const service={catalog:async()=>[task],async submit(id,{text}){
  assert.equal(id,task.id)
  if(scenario==='busy')throw Object.assign(Error(),{code:'SOURCE_TASK_BUSY'})
  sends.push(text)
  if(scenario==='lost')throw Error('lost receipt')
}}
const type={name:'build',title:'Build finished',delivery:['poll'],inputSchema:{type:'object',
  required:['project'],properties:{project:{type:'string','x-mcp-header':'project'},ok:{type:'boolean'},count:{type:'integer'}}}}
const event=(id,status)=>({name:'build',eventId:id,timestamp:'2026-12-26T00:00:00Z',
  data:{status,token:'not-for-model',log:'TEST-HEADER-VALUE'}})
let batch=[event('old','failed')]
async function request(url,{headers,body,redirect}){
  requests++
  assert.equal(redirect,'error')
  assert.equal(headers.get('authorization'),'Bearer TEST-HEADER-VALUE')
  const {id,method,params}=JSON.parse(body)
  assert.equal(headers.get('mcp-method'),method)
  if(scenario==='offline')return new Response(null,{status:503})
  if(scenario==='auth')return new Response(null,{status:401})
  if(scenario==='large')return new Response('x'.repeat(262145))
  if(scenario==='invalid')return Response.json({jsonrpc:'2.0',id:999,result:{}})
  const reply=result=>Response.json({jsonrpc:'2.0',id,result})
  if(method==='server/discover')return reply({capabilities:{extensions:{'io.modelcontextprotocol/events':{}}}})
  if(method==='events/list'){
    if(!params.cursor)return reply({resultType:'complete',events:[{...type,name:'push',delivery:['push']}],nextCursor:'page2'})
    const result={resultType:'complete',events:[type]}
    return new Response('data: '+JSON.stringify({jsonrpc:'2.0',id,result})+'\n\n',{headers:{'content-type':'text/event-stream'}})
  }
  assert.equal(method,'events/poll')
  assert.equal(params.maxEvents,10)
  assert.equal(params.maxAgeMs,172800000)
  assert.deepEqual(params.arguments,{project:'demo',count:2,ok:false})
  assert.equal(headers.get('mcp-param-project'),'demo')
  if(scenario==='revoked')granted=false
  last=params.cursor
  return reply({resultType:'complete',cursor:'cursor-'+scenario,events:batch,hasMore:false})
}
const start=()=>{
  store=pageLibrary(home,async()=>null,()=>{})
  host=routineEvents(rt,()=>service,text=>text,{kit,request,now:()=>now})
}
const call=(action,args={})=>host.call({id:'a',sessionId:'s',action:'event-'+action,expected:version,...args},()=>{})
try{
  start()
  if(host.local){
    // Post-#114: only profiles with a previously attached watcher can
    // reconfigure it. Recreate that persisted shape before testing upgrade.
    for(const key of ['servers','types','enable'])
      assert.equal((await call(key)).error,'unavailable')
    version='before-upgrade'
    const {schema,write}=await load('event-only')
    await store.withReceipts(db=>{
      db.exec(schema)
      write(db,{id:'a',sid:'s',version,status:'waiting',event:{serverId:source.id,name:'build',arguments:{project:'demo'}}})
    })
    console.log('PASS new timer/watch pairing refused, testing previously saved link')
  }
  assert.deepEqual((await call('servers')).servers,[{id:source.id,name:source.name}])
  assert.equal(requests,0)
  const serverId=source.id
  for(const [fault,code] of [['auth','permission'],['offline','offline'],['large','invalid'],['invalid','invalid']]){
    scenario=fault
    assert.equal((await call('types',{serverId})).error,code,fault)
  }
  scenario='initial'
  const catalog=await call('types',{serverId})
  assert.deepEqual(catalog.types?.map(r=>r.name),['build'],JSON.stringify(catalog))
  const config={serverId,token:catalog.token,updatedAt:'now',confirm:true,name:'build',args:'{"project":"demo"}',
    edits:[{kind:'integer',name:'count',value:'2'},{kind:'boolean',name:'ok',value:'false'}],filter:{where:{status:['failed']}}}
  assert.equal((await call('enable',{...config,confirm:false})).error,'unavailable')
  assert.equal((await call('enable',{...config,args:'{"token":"invalid"}'})).error,'arguments')
  const enabled=await call('enable',config)
  assert.ok(enabled.watch,JSON.stringify(enabled))
  version=enabled.watch.version
  assert.equal(sends.length,0)
  console.log('PASS original protocol, JSON + SSE pages, header routing, typed arguments, 401, 503, oversized and wrong ID')
  scenario='quiet'
  batch=[...batch,event('skip','success')]
  assert.equal((await call('check')).watch.status,'waiting')
  assert.equal(last,'cursor-initial')
  assert.equal(sends.length,0)
  scenario='revoked'
  batch=[event('new','failed'),event('new','failed')]
  assert.equal((await call('check')).watch.status,'permission')
  const before=requests
  await call('check')
  assert.equal(requests,before)
  granted=true
  scenario='busy'
  assert.equal((await call('check')).watch.status,'busy')
  assert.equal(last,'cursor-quiet')
  assert.equal(sends.length,0)
  scenario='deliver'
  now+=90000
  await host.tick()
  assert.equal(last,'cursor-quiet')
  assert.equal(sends.length,1)
  assert.equal(JSON.parse(sends[0]).events.length,1)
  assert.doesNotMatch(sends[0],/not-for-model|TEST-HEADER-VALUE|cursor-|eventId/)
  console.log('PASS baseline, filter, revoke mid-poll, no access while off, busy retry, automatic redacted delivery')
  host.dispose();store.dispose()
  if(process.argv[4]){
    const {pageLibrary:old}=await load('reply-pages',process.argv[4])
    const prior=old(home,async()=>null,()=>{})
    await prior.request({op:'list'})
    prior.dispose()
    console.log('PASS preceding desktop reopens the same SQLite profile')
  }
  start()
  assert.equal((await call('check')).watch.count,1)
  assert.equal(last,'cursor-deliver')
  task.prompt='Changed'
  assert.equal((await call('check')).watch.status,'changed')
  task.prompt='Notify me'
  source.revision='rev2'
  assert.equal((await call('check')).watch.status,'changed')
  source.revision='rev1'
  scenario='lost'
  batch=[event('last','failed')]
  assert.equal((await call('check')).watch.status,'unknown')
  assert.equal((await call('check')).watch.status,'unknown')
  now+=120000
  await host.tick()
  assert.equal(sends.length,2)
  assert.equal((await call('remove',{confirm:true})).watch,null)
  if(host.local)assert.equal((await call('servers')).error,'unavailable')
  console.log('PASS cold replay, changed task or source, unknown receipt blocks automatic and manual retry, removal')
}finally{
  host.dispose();store.dispose()
  rmSync(home,{recursive:true,force:true})
}
