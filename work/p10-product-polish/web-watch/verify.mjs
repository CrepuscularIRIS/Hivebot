// Installed or source DS-Bot adapter with a real SQLite store and pinned network
// rules. Only the resolver, HTTP responses, clock and session are fixtures.
import assert from 'node:assert/strict'
import {mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {randomUUID} from 'node:crypto'
const require=createRequire(import.meta.url)
const kit=require(resolve(process.argv[2],'compiler.cjs'))
const reader=require(resolve(process.argv[2],'web.cjs'))
const load=(name,dir=process.argv[3])=>import(dir?pathToFileURL(resolve(dir,name+'.mjs')):'../../../integrations/rakazo/'+name+'.mjs')
const {routineEvents}=await load('routine-events')
const {pageLibrary}=await load('reply-pages')
const {webChecks}=await load('web-watch')
const home=mkdtempSync(join(tmpdir(),'web-watch-')),bot={id:'lead',name:'Lead'},sid='chat'
const id='event-'+randomUUID(),draft={botId:bot.id,title:'News',prompt:'Tell me when the release changes'}
const seen=[],check=()=>{},clean=s=>s.replaceAll('MASK-ME','***')
let now=Date.now(),store,host,ack=true,requests=0,urls=[],lookups=0
let response=()=>new Response('ok'),addresses=[{address:'203.0.113.10',family:4}]
const http={
  resolveHostname:async()=>{lookups++;return addresses},
  fetch:async(url,init)=>{
    requests++;urls.push(url)
    assert.equal(init.method,'GET')
    assert.ok(init.dispatcher)
    assert.equal(init.redirect,'manual')
    for(const header of ['authorization','cookie','proxy-authorization'])assert.equal(new Headers(init.headers).has(header),false)
    return response(url)
  }
}
const client=webChecks(kit,{reader,http})
const source={kind:'http',url:'https://store.example.com/orders',everyMinutes:5}
const stock={...source,kind:'restock',variant:'Blue'}
const native={catalog:async()=>[],submit:()=>assert.fail('unexpected timer')}
const rt={home,botOf:key=>key===bot.id?bot:null,chatOf:()=>sid,chatOwners:new Map([[sid,bot.id]]),
  groupVaultMask:()=>undefined,teamWriteLease:()=>1,assertTeamWriteLease:check,loadSecrets:async()=>{},
  hivePageStore:()=>store,withSessionLease:async(sid,work)=>work(),
  resolveAgent:async()=>({session:{},followup:m=>seen.push(m),whenIdle:async()=>{}})}
const delivery=async()=>({frame:({prompt})=>prompt,create:m=>({...m,id:randomUUID()}),flush:async()=>ack})
const start=()=>{
  store=pageLibrary(home,async()=>null,check)
  host=routineEvents(rt,()=>native,clean,{kit,reader,http,delivery,now:()=>now})
}
const read=(event=source,prior=null)=>client.inspect(event,prior,new Date(now),id,clean)
const post=(action,args={})=>host.call({id,action:'event-'+action,...args},check)
const task=()=>host.local.list()[0]
const active=value=>host.local.service().edit({id,action:'update',sessionId:sid,expectedUpdatedAt:task().updatedAt,patch:{active:value}})
const request=(event,expected)=>expected?{expected,event,sessionId:sid,updatedAt:task().updatedAt}:{draft,event}
const review=async(event,expected)=>{
  const req=request(event,expected),offer=await post('web-review',req)
  assert.ok(offer.token,JSON.stringify(offer))
  return {...req,token:offer.token,confirm:true}
}
const enable=async(event,expected)=>{
  const result=await post('web',await review(event,expected))
  assert.equal(result.watch?.count,0,JSON.stringify(result))
  return result.watch.version
}
const status=async()=> (await post('state',{sessionId:sid})).watch
const product=availability=>Response.json({
  '@type':'Product',name:'Shirt MASK-ME',internal:'DO-NOT-PUBLISH',offers:{name:'Blue',availability:'https://schema.org/'+availability}
})
try{
  start()
  for(const url of ['http://example.com/','https://localhost','https://[::1]','https://127.1/','https://10.1.1.1/',
      'https://user:pass@example.com/','https://site.example:9090/','https://site.example/#x','https://example.com/?t%6fken=abc']){
    assert.equal((await post('web-review',{draft,event:{...source,url}})).error,'web-input',url)
  }
  for(const patch of [{headers:{}},{kind:'command'},{track:[]},{everyMinutes:4},{everyMinutes:1441},{variant:'not stock'}]){
    assert.equal((await post('web-review',{draft,event:{...source,...patch}})).error,'web-input')
  }
  const offer=await review(source)
  for(const patch of [{confirm:false},{event:stock},{event:{...source,url:source.url+'?x=1'}},{draft:{...draft,title:'new'}}]){
    assert.ok((await post('web',{...offer,...patch})).error)
  }
  now+=300000
  assert.equal((await post('web',offer)).error,'changed')
  assert.equal(requests+lookups,0)
  assert.equal(task(),undefined)
  console.log('PASS review makes no network calls, exact target, cadence, consent and expiry')
  addresses.push({address:'10.0.0.4',family:4})
  await assert.rejects(read(),{eventCode:'web-denied'})
  assert.equal(requests,0)
  addresses.pop()
  for(const code of [408,429,503,403,301]){
    response=()=>new Response('',{status:code})
    await assert.rejects(read(),{eventCode:code===403?'web-status':code===301?'web-redirect':'web-retry'})
  }
  response=()=>new Response('x'.repeat(1000001))
  await assert.rejects(read(),{eventCode:'web-size'})
  response=()=>new Response('['.repeat(68)+'0'+']'.repeat(68))
  await assert.rejects(read(),{eventCode:'web-json'})
  const redirect=url=>new Response(null,{status:302,headers:{location:url}})
  for(const link of ['https://other.example.org/x','http://store.example.com/','https://store.example.com:8443/']){
    response=()=>redirect(link)
    const before=requests
    await assert.rejects(read(stock))
    assert.equal(requests,before+1)
  }
  response=()=>redirect('https://tenant2.github.io/')
  const before=requests
  await assert.rejects(read({...stock,url:'https://tenant1.github.io/'}))
  assert.equal(requests,before+1)
  response=url=>url===source.url?redirect('https://shop.example.com/blue'):product('InStock')
  assert.equal((await read(stock)).state.restock.availability,'available')
  assert.equal(urls.at(-1),'https://shop.example.com/blue')
  console.log('PASS DNS with private answer refused, 408/429/503 retry, redirects restricted, shared tenants separated, JSON and 1 MB limits')
  response=()=>Response.json({status:'pending',id:'release',private:'DO-NOT-PUBLISH'})
  const event={...source,track:['id','status']}
  const consent=await review(event)
  const enabled=await post('web',consent)
  let expected=enabled.watch.version
  const initial=requests
  assert.ok((await post('web',consent)).error)
  assert.equal((await post('files',{expected,sessionId:sid})).error,'unavailable')
  now+=299999;await host.tick()
  assert.equal(requests,initial)
  response=()=>Response.json({id:'release',status:'pending',private:'different'})
  now++;await host.tick()
  assert.equal(requests,initial+1)
  assert.equal(seen.length,0)
  response=()=>new Response('',{status:503})
  now+=300000;await host.tick()
  assert.equal((await status()).status,'web-retry')
  assert.equal(task().status,'active')
  response=()=>Response.json({id:'release',status:'ready',private:'DO-NOT-PUBLISH'})
  now+=300000;await host.tick()
  assert.equal(seen.length,1)
  assert.match(seen[0].content[0].text,/HTTPS content changed/)
  assert.doesNotMatch(seen[0].content[0].text,/ready|orders|example.com|DO-NOT-PUBLISH/)
  assert.equal((await status()).count,1)
  await active(false)
  host.dispose();store.dispose()
  if(process.argv[4]){
    const old=await load('routine-events',process.argv[4])
    const oldPages=await load('reply-pages',process.argv[4])
    store=oldPages.pageLibrary(home,async()=>null,check)
    host=old.routineEvents(rt,()=>native,clean,{kit,delivery,now:()=>now+600000})
    assert.equal(task().status,'paused')
    await host.tick()
    assert.equal(host.local.service().history({id,limit:10}).records.length,1)
    host.dispose();store.dispose()
    console.log('PASS paused watch and chat receipt survived rollback to file-watch build')
  }
  start()
  const total=requests
  now+=300000;await host.tick()
  assert.equal(requests,total)
  await active(true);await host.tick()
  assert.equal(seen.length,1)
  console.log('PASS tracked JSON ignores unrelated updates, 503 retry preserves baseline, one receipt, paused silence, restart quiet')
  response=()=>new Response('invalid JSON')
  now+=300000;await host.tick()
  assert.equal(task().status,'paused')
  assert.equal((await status()).status,'web-json')
  response=()=>new Response('unknown')
  expected=await enable(stock,expected)
  assert.equal(task().status,'active')
  const poll=async()=> (await post('check',{sessionId:sid,expected})).watch
  assert.equal((await poll()).stock,'unknown')
  assert.equal((await poll()).status,'web-stock')
  assert.equal(task().status,'paused')
  const paused=requests
  now+=600000;await host.tick()
  assert.equal(requests,paused)
  response=()=>product('OutOfStock')
  await active(true)
  assert.equal((await poll()).stock,'unavailable')
  response=()=>new Response('unknown')
  assert.equal((await poll()).stock,'unknown')
  response=()=>product('InStock')
  assert.equal((await poll()).count,1)
  assert.equal((await poll()).count,1)
  assert.equal(seen.length,2)
  assert.match(seen[1].content[0].text,/Shirt \*\*\*/)
  assert.doesNotMatch(seen[1].content[0].text,/MASK-ME|DO-NOT-PUBLISH|orders/)
  assert.equal(host.local.service().history({id,limit:10}).records.length,2)
  console.log('PASS invalid JSON paused, confirmed stock reconfiguration, third unknown paused, unavailable to unknown to available fires once')
  response=()=>product('OutOfStock')
  await poll()
  response=()=>product('InStock')
  ack=false
  assert.equal((await poll()).status,'unknown')
  const count=requests
  await poll();now+=300000;await host.tick()
  assert.equal(requests,count)
  assert.equal(seen.length,3)
  assert.ok(!readFileSync(join(home,'hive-pages.sqlite')).includes('DO-NOT-PUBLISH'))
  console.log('PASS second restock re-armed, uncertain delivery halted both checks, no raw body in storage')
}finally{
  host?.dispose();store?.dispose()
  rmSync(home,{recursive:true,force:true})
}
