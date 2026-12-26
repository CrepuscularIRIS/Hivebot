// Real Rakazo logic, DS-Bot folder and DSH session adapters are fixtures.
import assert from 'node:assert/strict'
import {mkdirSync,mkdtempSync,readFileSync,renameSync,rmSync,symlinkSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {randomUUID} from 'node:crypto'
const kit=createRequire(import.meta.url)(resolve(process.argv[2],'compiler.cjs'))
const sources=readFileSync(new URL('./sources.tsv',import.meta.url),'utf8').trim().split(/\r?\n/).slice(1).map(line=>line.split('\t'))
assert.deepEqual(sources.map(([kind])=>kind),kit.RoutineWatchSchema.shape.kind.options)
for(const [kind,status,proof,acceptance] of sources){
  assert.ok(acceptance&&['待核','部分','通过'].includes(status),kind)
  if(status==='待核')assert.equal(proof,'-')
  else assert.ok(readFileSync(new URL(proof,import.meta.url),'utf8').length)
}
console.log('PASS all',sources.length,'watch kinds mapped to the pinned schema (inventory only)')
const load=name=>import(process.argv[3]?pathToFileURL(resolve(process.argv[3],name+'.mjs')):'../../../integrations/rakazo/'+name+'.mjs')
const {routineEvents}=await load('routine-events')
const {pageLibrary}=await load('reply-pages')
const {workspace}=await load('file-watch')
const home=mkdtempSync(join(tmpdir(),'hive-watch-')),bot={id:'lead',name:'Lead'},sid='chat'
const id='event-'+randomUUID(),draft={botId:bot.id,title:'Check reports',prompt:'Summarize updates'}
const root=join(home,'project'),folder=join(root,'reports')
mkdirSync(folder,{recursive:true})
let now=Date.now(),store,host,path=root,allow=true,ack=true,revoked=false
const seen=[],check=()=>{},clean=s=>s.replaceAll('MASK-ME','***')
const native={catalog:async()=>[],submit:()=>assert.fail('unexpected timer')}
const rt={home,botOf:key=>key===bot.id?bot:null,chatOf:()=>sid,chatOwners:new Map([[sid,bot.id]]),
  groupVaultMask:()=>undefined,teamWriteLease:()=>1,assertTeamWriteLease:check,loadSecrets:async()=>{},
  hivePageStore:()=>store,workDirOf:()=>path,guarded:async()=>!allow,withSessionLease:async(sid,work)=>work(),
  resolveAgent:async()=>{if(revoked)path=home;return {session:{},followup:m=>seen.push(m),whenIdle:async()=>{}}}}
const delivery=async()=>({frame:({prompt})=>prompt,create:m=>({...m,id:randomUUID()}),flush:async()=>ack})
const start=()=>{
  store=pageLibrary(home,async()=>null,check)
  host=routineEvents(rt,()=>native,clean,{kit,request:()=>assert.fail('unexpected network'),delivery,now:()=>now})
}
const pending=(action,extra={})=>host.call({id,draft,action:'event-'+action,...extra},check)
try{
  start()
  const data='DO-NOT-READ-THE-CONTENTS'
  const put=(name,body=data)=>writeFileSync(join(folder,name),body)
  put('old.txt');put('gone.txt')
  writeFileSync(join(root,'one.txt'),data)
  writeFileSync(join(home,'private.txt'),data)
  symlinkSync(home,join(folder,'outside'),'dir')
  symlinkSync(join(home,'private.txt'),join(root,'link'),'file')
  const first=await pending('browse',{path:'.'})
  const stale={token:first.token,everyMinutes:5,paths:['reports'],confirm:true}
  path=home
  assert.equal((await pending('files',stale)).error,'folder-changed')
  path=root
  assert.equal((await pending('files',{...stale,id:'event-'+randomUUID()})).error,'changed')
  now+=300000
  assert.equal((await pending('files',stale)).error,'changed')
  assert.equal(host.local.list().length,0)
  console.log('PASS expired selection, other task and changed workspace cannot activate a watch')
  const page=await pending('browse',{path:'.'})
  assert.deepEqual(page.entries.map(e=>e.name),['reports','one.txt'],JSON.stringify(page))
  const form={paths:['reports','one.txt'],everyMinutes:5,token:page.token,confirm:true}
  for(const paths of [['/'],['..'],['./reports'],['reports/../one.txt'],['reports/outside'],['link'],['a\\b'],[],Array(21).fill('.')])
    assert.ok((await pending('files',{...form,paths})).error)
  for(const everyMinutes of [0,4,1441,5.1])assert.equal((await pending('files',{...form,everyMinutes})).error,'file-path')
  assert.ok((await pending('files',{...form,confirm:false})).error)
  assert.ok((await pending('files',{...form,draft:{...draft,prompt:'changed'}})).error)
  allow=false
  assert.equal((await pending('files',form)).error,'file-access')
  allow=true
  const enabled=await pending('files',form)
  assert.equal(enabled.watch?.files,3,JSON.stringify(enabled))
  assert.equal(enabled.watch.due,now+300000)
  assert.equal((await pending('files',form)).error,'changed')
  assert.equal(host.local.list().length,1)
  const expected=enabled.watch.version
  const call=async(action='check',extra={})=>host.call({id,sessionId:sid,expected,action:'event-'+action,...extra},check)
  assert.equal((await call('servers')).error,'unavailable')
  assert.equal((await call('check',{expected:'stale'})).error,'changed')
  assert.equal((await call('check',{sessionId:'other'})).error,'unavailable')
  assert.equal((await call('remove',{confirm:true})).error,'changed')
  assert.equal((await call()).watch.count,0)
  console.log('PASS scoped picker, no link traversal, validation, consent, baseline, quiet checks and 5-minute minimum')
  put('old.txt',data+' edited');put('new.txt');rmSync(join(folder,'gone.txt'))
  put('MASK-ME.txt')
  now+=299999
  await host.tick()
  assert.equal(seen.length,0)
  now++
  await host.tick()
  assert.equal(seen.length,1)
  const payload=seen[0].content[0].text
  for(const name of ['New:','reports/new.txt','Edited: reports/old.txt','Removed: reports/gone.txt'])assert.ok(payload.includes(name),payload)
  for(const forbidden of ['MASK-ME','private.txt',home,data])assert.ok(!payload.includes(forbidden))
  assert.equal((await call()).watch.count,1)
  console.log('PASS due with injected clock, one DSH delivery containing only redacted relative file changes')
  const active=value=>host.local.service().edit({id,action:'update',sessionId:sid,
    expectedUpdatedAt:host.local.list()[0].updatedAt,patch:{active:value}})
  if(process.argv[4]){
    await active(false)
    host.dispose();store.dispose()
    const old=name=>import(pathToFileURL(resolve(process.argv[4],name+'.mjs')))
    const {pageLibrary:library}=await old('reply-pages')
    const {routineEvents:events}=await old('routine-events')
    let network=0
    store=library(home,async()=>null,check)
    host=events(rt,()=>native,clean,{kit,request:()=>network++,delivery,now:()=>now+600000})
    assert.equal(host.local.list()[0].status,'paused')
    await host.tick()
    assert.equal(network,0)
    assert.equal(seen.length,1)
    assert.equal(host.local.service().history({id,limit:10}).records.length,1)
  }
  host.dispose();store.dispose();start()
  if(process.argv[4]){
    assert.equal(host.local.list()[0].status,'paused')
    await active(true)
    console.log('PASS rollback to event-only with paused task and receipt, no traffic, return and resume')
  }
  assert.equal((await call()).watch.count,1)
  renameSync(folder,folder+'.saved')
  assert.equal((await call()).watch.status,'file-missing')
  renameSync(folder+'.saved',folder)
  assert.equal((await call()).watch.count,1)
  put('pending.txt')
  revoked=true
  assert.equal((await call()).watch.status,'folder-changed')
  revoked=false
  assert.equal(seen.length,1)
  path=root
  assert.equal((await call()).watch.count,2)
  assert.equal(seen.length,2)
  console.log('PASS SQLite reopen, missing folder recovery, revoked workspace while resolving session and safe retry')
  const view=await workspace(rt,{botId:bot.id,clean},check)
  for(let i=0;i<=2000;i++)put('n'+i)
  const snapshot=await view.reading(kit,['reports'])
  assert.equal(snapshot.entries,undefined)
  assert.ok(snapshot.count>2000)
  assert.equal((await view.browse('reports',80)).entries.length,80)
  assert.equal((await call()).watch.count,3)
  assert.match(seen[2].content[0].text,/watched files/)
  const before=seen.length
  ack=false
  put('last.txt')
  assert.equal((await call()).watch.status,'unknown')
  assert.equal((await call()).watch.status,'unknown')
  assert.equal(seen.length,before+1)
  assert.ok(!readFileSync(join(home,'hive-pages.sqlite')).includes(data))
  console.log('PASS paging, original 2000-entry cutoff, unknown receipt stops retry, no file contents in storage')
}finally{
  host?.dispose();store?.dispose()
  rmSync(home,{recursive:true,force:true})
}
