// Real pinned comparison, approval and item schemas, real SQLite. Simulate
// MCP descriptions, scoped per-agent execution and DSH receipts here.
import assert from 'node:assert/strict'
import {mkdtempSync,readFileSync,rmSync,mkdirSync,renameSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {randomUUID} from 'node:crypto'
const require=createRequire(import.meta.url)
const kit=require(resolve(process.argv[2],'compiler.cjs')),reader=require(resolve(process.argv[2],'web.cjs'))
const load=(name,dir=process.argv[3])=>import(dir?pathToFileURL(resolve(dir,name+'.mjs')):'../../../integrations/rakazo/'+name+'.mjs')
const {routineEvents}=await load('routine-events')
const {pageLibrary}=await load('reply-pages')
const {toolName}=await load('source-watch')
const home=mkdtempSync(join(tmpdir(),'output-watch-')),root=join(home,'workspace')
mkdirSync(root)
const sid='private',bot={id:'alpha',name:'Lead'},draft={botId:bot.id,title:'Release',prompt:'Watch the release'}
const id='event-'+randomUUID(),serverId='mcp:release',tool='list_releases',serverName='dsbp-release'
const source={id:serverId,name:'Release feed',revision:'one',config:{url:'https://example.com/mcp',serverName,secrets:['MASK-ME']}}
const event={kind:'tool',serverId,tool,args:{project:'hive',since:'{{today-2d}}'},zone:'America/New_York',
  track:['id','status'],filter:{where:{status:['ready']}},everyMinutes:5}
const row=(name,annotations={readOnlyHint:true})=>({name,annotations,inputSchema:{type:'object',required:['project']}})
const descriptor=row(tool)
const tools=[descriptor,row('get_private',{}),row('remove_old'),row('get_and_delete'),row('list_bad',{readOnlyHint:true,destructiveHint:true}),
  row('read_hidden'),{...row('list_batch'),batch:true},{...row('get_approval'),explicitApproval:true},row('query')]
const seen=[],calls=[],clean=s=>s.replaceAll('REDACT-ME','***'),check=()=>{}
let store,host,allowed=true,now=Date.parse('2026-12-28T04:58Z'),status='initial',error=false,revoked=false,ack=true,visible=true,deny=false
const native={catalog:async()=>[],submit:()=>assert.fail('unexpected timer')}
async function request(url,opts){
  const rpc=JSON.parse(opts.body)
  assert.equal(rpc.method,'tools/list','direct calls to tools/call must never be made by this adapter')
  const result=rpc.params.cursor?{tools:tools.slice(1)}:{tools:[descriptor],nextCursor:'two'}
  return Response.json({jsonrpc:'2.0',id:rpc.id,result})
}
const rt={home,botOf:key=>key===bot.id?bot:null,chatOf:()=>sid,chatOwners:new Map([[sid,bot.id]]),
  groupVaultMask:()=>undefined,teamWriteLease:()=>1,assertTeamWriteLease:check,loadSecrets:async()=>{},
  hivePageStore:()=>store,workDirOf:()=>root,guarded:async()=>false,withSessionLease:async(sid,work)=>work(),
  resolveAgent:async()=>({session:{},followup:m=>seen.push(m),whenIdle:async()=>{}}),
  hiveEventSources:()=>allowed?[source]:[],
  hiveWatchRunner:async(session,req,signal,guard)=>{
    assert.equal(session,sid)
    guard()
    if(req.command){
      if(deny)throw Error('Policy refused')
      return
    }
    if(req.list)return visible?tools.filter(t=>t.name!=='read_hidden').map(t=>toolName(serverName,t.name)):[]
    assert.equal(req.name,toolName(serverName,tool))
    assert.equal(req.args.project,'hive')
    calls.push(req)
    if(error)throw Error('internal MASK-ME details')
    if(revoked)allowed=false
    return {structuredContent:{items:[{id:'release',name:'Desktop MASK-ME',status,token:'DO-NOT-SEND'}]}}
  }}
const delivery=async()=>({frame:({prompt})=>prompt,create:m=>({...m,id:randomUUID()}),flush:async()=>ack})
function start(){
  store=pageLibrary(home,async()=>null,check)
  host=routineEvents(rt,()=>native,clean,{kit,request,delivery,reader,now:()=>now})
}
let expected
const task=()=>host.local.list()[0]
const post=(action,req={})=>host.call({id,action:'event-'+action,...(expected?{sessionId:sid,expected,updatedAt:task()?.updatedAt}:{draft}),...req},check)
const review=async input=>{
  const offer=await post('output-review',{event:input})
  assert.ok(offer.token,JSON.stringify(offer))
  return {event:offer.event,token:offer.token,confirm:true}
}
const enable=async input=>{
  const init=await post('output',await review(input))
  assert.equal(init.watch?.count,0,JSON.stringify(init))
  expected=init.watch.version
}
const state=async()=> (await post('state')).watch
const tick=async()=>{now+=300000;await host.tick();return state()}
const active=value=>host.local.service().edit({id,action:'update',sessionId:sid,expectedUpdatedAt:task().updatedAt,patch:{active:value}})
try{
  start()
  const result=await post('output-list',{serverId})
  assert.deepEqual(result.tools?.map(t=>t.name),[tool],JSON.stringify(result))
  for(const name of tools.slice(1).map(t=>t.name))assert.ok((await post('output-review',{event:{...event,tool:name}})).error)
  for(const args of [{}, {project:'MASK-ME'},JSON.parse('{"__proto__":{}}')]){
    assert.ok((await post('output-review',{event:{...event,args}})).error)
  }
  const pending=await review(event)
  for(const patch of [{confirm:false},{event:{...pending.event,everyMinutes:10}},{id:'event-'+randomUUID()}]){
    assert.ok((await post('output',{...pending,...patch})).error)
  }
  descriptor.description='different'
  assert.equal((await post('output',pending)).error,'output-changed')
  delete descriptor.description
  assert.equal(calls.length,0)
  assert.equal(task(),undefined)
  console.log('PASS paginated tool discovery, hidden, missing hint, compound, explicit approval, batch, mutating and swapped tools rejected')
  await enable(event)
  assert.equal(calls[0].args.since,'2026-12-25')
  now+=299999;await host.tick()
  assert.equal(calls.length,1)
  now++;status='testing';await host.tick()
  assert.equal(calls[1].args.since,'2026-12-26')
  assert.equal(seen.length,0)
  status='ready'
  assert.equal((await tick()).count,1)
  assert.match(seen[0].content[0].text,/Desktop/)
  assert.doesNotMatch(seen[0].content[0].text,/MASK-ME|DO-NOT-SEND/)
  await active(false)
  const before=calls.length
  await tick()
  assert.equal(calls.length,before)
  host.dispose();store.dispose()
  if(process.argv[4]){
    const old=await load('routine-events',process.argv[4]),oldPages=await load('reply-pages',process.argv[4])
    store=oldPages.pageLibrary(home,async()=>null,check)
    host=old.routineEvents(rt,()=>native,clean,{kit,request,delivery,reader,now:()=>now})
    assert.equal(task().status,'paused')
    await host.tick()
    assert.equal(host.local.service().history({id,limit:10}).records.length,1)
    assert.equal(calls.length,before)
    host.dispose();store.dispose()
    console.log('PASS paused output task rolled back to web-watch build with receipt and no execution')
  }
  start();await active(true)
  assert.equal((await tick()).count,1)
  assert.equal(seen.length,1)
  console.log('PASS real upstream conditional tracking, time zone and relative dates across midnight, no duplicate after SQLite reopen')
  let count=calls.length
  visible=false
  assert.equal((await tick()).status,'output-changed')
  assert.equal(task().status,'paused')
  visible=true;await active(true)
  source.revision='two'
  assert.equal((await tick()).status,'changed')
  assert.equal(calls.length,count)
  source.revision='one';await active(true)
  revoked=true
  assert.equal((await tick()).status,'permission')
  assert.equal(task().status,'paused')
  assert.equal(seen.length,1)
  revoked=false;allowed=true;await active(true)
  error=true
  assert.equal((await tick()).status,'output-retry')
  assert.equal(task().status,'active')
  assert.equal((await tick()).status,'output-call')
  assert.equal(task().status,'paused')
  console.log('PASS hidden after consent, source change, mid-check revocation, one retry then visible pause')
  if(process.env.HIVE_SANDBOX_TEST==='1'){
    const command={kind:'command',command:'cat status.txt',everyMinutes:5}
    const put=s=>writeFileSync(join(root,'status.txt'),s)
    put('quiet')
    deny=true
    assert.equal((await post('output',await review(command))).error,'output-policy')
    deny=false
    await enable(command)
    put('ready REDACT-ME')
    assert.equal((await tick()).count,1)
    assert.match(seen.at(-1).content[0].text,/ready \*\*\*/)
    renameSync(root,root+'-old');mkdirSync(root)
    assert.equal((await tick()).status,'folder-changed')
    assert.equal(task().status,'paused')
    assert.equal(seen.length,2)
    console.log('PASS policy denial before command, raw output comparison and masking, replaced working directory paused')
  }
  assert.ok(!readFileSync(join(home,'hive-pages.sqlite')).includes('DO-NOT-SEND'))
}finally{
  host?.dispose();store?.dispose();rmSync(home,{recursive:true,force:true})
}
