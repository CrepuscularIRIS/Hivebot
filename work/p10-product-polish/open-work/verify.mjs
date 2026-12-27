import assert from 'node:assert/strict'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {copyFileSync,mkdirSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
const root=mkdtempSync(join(tmpdir(),'work-scope-'))
const kit=resolve(process.argv[2])
const file=path=>import(pathToFileURL(path))
const {shownOpenWork}=await file(join(kit,'open-work-list.mjs'))
const list=[{status:'parked'},...Array.from({length:6},(_,i)=>({status:'open',title:'task '+i}))]
assert.deepEqual(shownOpenWork(list,false),list.slice(1,6))
assert.deepEqual(shownOpenWork(list,true),[...list.slice(1),list[0]])
console.log('PASS pinned Rakazo open-work preview and parked tail')
process.env.DS_BOT_APP='1'
async function exercise(path){
  const {openWork,openWorkContext,installOpenWork,openWorkAllowed,settleOpenWork}=await file(path)
  const bots={lead:{id:'lead'},nova:{id:'nova',name:'Nova'}}
  let conflict=false,fail=false,blocked=false,approval='rejected',attempts=0,stored=''
  const rt={state:{bots},botOf:key=>bots[key],selfOf:key=>({dm:'nova',team:'nova',past:'nova',other:'lead'})[key],
    chatOf:id=>id==='nova'?'dm':'other',groupOwners:new Map([['team',{}]]),load:async()=>{},teamTools:[],
    pluginDeniedRules:()=>({scopedDenied:new Set(blocked?['scratchpad_list']:[])}),
    requestActionApproval:async req=>{assert.equal(req.privacy,true);attempts++;return approval},
    readOnly:()=>undefined,async save(job){
      const previous=JSON.stringify(rt.state)
      const revert=job.stage()
      const staged=JSON.stringify(rt.state)
      revert()
      assert.equal(JSON.stringify(rt.state),previous)
      if(fail)throw Error('disk full')
      if(conflict)rt.state.hiveOpenWork.nova={...rt.state.hiveOpenWork.nova,revision:'external'}
      job.beforeCommit()
      job.commit()
      assert.equal(JSON.stringify(rt.state),staged)
      stored=staged
    }}
  const read=(input={includeDone:true},botId='nova')=>openWork(rt,{botId,op:'list',input})
  const mutate=(pad,op,input,botId='nova')=>openWork(rt,{botId,op,input,revision:pad.revision,mode:pad.mode})
  const active={title:'  Release notes  ',notes:'  A <tag> & B '}
  const empty=await read()
  for(const input of [{title:' '},{title:'x'.repeat(201)},{title:'x',notes:'x'.repeat(4001)},{...active,status:'later'}])
    await assert.rejects(mutate(empty,'add',input))
  fail=true
  await assert.rejects(mutate(empty,'add',active))
  assert.deepEqual(await read(),empty)
  fail=false
  let pad=await mutate(empty,'add',active)
  const itemId=pad.items[0].id
  assert.equal(pad.items[0].title,'Release notes')
  await assert.rejects(mutate(empty,'add',active))
  assert.equal(openWorkContext(rt,'dm'),'')
  pad=await mutate(pad,'add',{title:'HIDDEN',notes:'secret',status:'parked'})
  pad=await mutate(pad,'access',{enabled:true})
  assert.match(openWorkContext(rt,'dm'),/A &lt;tag&gt; &amp; B/)
  assert.match(openWorkContext(rt,'dm'),/1 parked/)
  assert.doesNotMatch(openWorkContext(rt,'dm'),/HIDDEN|secret/)
  for(const session of ['team','past','other','unknown'])assert.equal(openWorkContext(rt,session),'')
  blocked=true
  assert.equal(openWorkAllowed(rt,'dm'),false)
  blocked=false
  const other=await read({},'lead')
  assert.equal(other.items.length,0)
  await assert.rejects(mutate(other,'remove',{itemId},'lead'))
  installOpenWork(rt,x=>x,{})
  const tool=(name,args={},id='dm')=>rt.teamTools.find(t=>t.name==='scratchpad_'+name).execute(args,{agent:{id}})
  assert.equal(JSON.parse(await tool('list',{botId:'lead'})).items.length,2)
  assert.match(await tool('list',{},'team'),/Unavailable/)
  assert.match(await tool('remove',{itemId}),/Not approved/)
  assert.equal(attempts,1)
  assert.equal((await read()).items.length,2)
  approval='allowed-once'
  const agentItem=JSON.parse(await tool('add',{title:'from Bot',botId:'lead'})).item
  assert.equal(agentItem.botId,'nova')
  assert.equal(JSON.parse(await tool('update',{itemId:agentItem.id,status:'done'})).item.status,'done')
  assert.equal((await read({})).items.length,2)
  assert.equal((await read({status:'done'})).items.length,1)
  assert.ok(JSON.parse(await tool('remove',{itemId:agentItem.id})).ok)
  assert.equal(attempts,4)
  assert.deepEqual((await read({},'lead')).items,[])
  pad=await read()
  for(let n=0;n<20;n++){
    pad=await mutate(pad,'update',{itemId,status:'done'})
    assert.equal((await read({status:'open'})).items.length,0)
    pad=await mutate(pad,'update',{itemId,status:'open',notes:'中文'.repeat(1999)})
    assert.ok(Buffer.byteLength(openWorkContext(rt,'dm'))<=4096)
    assert.ok(!openWorkContext(rt,'dm').includes('�'))
    rt.state.hiveOpenWork=JSON.parse(stored).hiveOpenWork
    assert.deepEqual((await read()).items,pad.items)
  }
  // Emulate native event order: the desktop send is pending while the
  // first prompt is formatted, before the user/message hook marks the turn.
  const entry={userInput:false}
  rt.hasWorkInput=id=>id==='dm'
  rt.live=new Map([['dm',entry]])
  pad=await mutate(pad,'update',{itemId,status:'done'})
  assert.match(openWorkContext(rt,'dm'),/A user marked these tasks done/)
  entry.userInput=true
  rt.hasWorkInput=()=>false
  await settleOpenWork(rt,'dm',entry,false)
  assert.match(openWorkContext(rt,'dm'),/A user marked these tasks done/)
  await settleOpenWork(rt,'dm',entry,true)
  assert.doesNotMatch(openWorkContext(rt,'dm'),/A user marked these tasks done/)
  pad=await mutate(pad,'update',{itemId,status:'open'})
  pad=await mutate(pad,'update',{itemId,status:'done'})
  pad=await mutate(pad,'update',{itemId,status:'open'})
  assert.equal(JSON.parse(await tool('update',{itemId,status:'done'})).item.status,'done')
  assert.doesNotMatch(openWorkContext(rt,'dm'),/A user marked these tasks done/)
  pad=await read()
  console.log('PASS user completion survives cancelled turn, acknowledged only after success, reopening clears stale notice')
  bots.nova.private=true
  assert.equal(openWorkAllowed(rt,'dm'),false)
  await assert.rejects(mutate(pad,'add',active))
  bots.nova.private=false
  bots.nova.hiveArchive=true
  await assert.rejects(read())
  assert.equal(openWorkContext(rt,'dm'),'')
  delete bots.nova.hiveArchive
  rt.readOnly=()=>'locked'
  await assert.rejects(mutate(pad,'remove',{itemId}))
  rt.readOnly=()=>undefined
  conflict=true
  await assert.rejects(mutate(pad,'remove',{itemId}))
  conflict=false
  assert.equal((await read()).items.length,2)
  const originalApproval=rt.requestActionApproval
  rt.requestActionApproval=async()=>{
    await mutate(await read(),'access',{enabled:false})
    return 'allowed-once'
  }
  assert.match(await tool('remove',{itemId}),/Unavailable/)
  assert.equal((await read()).items.length,2)
  rt.requestActionApproval=originalApproval
  pad=await read()
  assert.equal(pad.enabled,false)
  console.log('PASS revocation during pending approval prevents late write')
  assert.match(await tool('list'),/Unavailable/)
  assert.equal(openWorkContext(rt,'dm'),'')
  assert.equal((await mutate(pad,'remove',{itemId})).items.length,1)
  console.log('PASS schema, storage rollback, stale edits, ownership, group exclusion, approvals, four tools, escaped 4096-byte prompt, 20 status/JSON cycles, private switch, archive, read-only, revocation')
}
try{
  const target=join(root,'upstream/page-kit')
  mkdirSync(target,{recursive:true})
  copyFileSync(join(kit,'open-work.mjs'),join(target,'open-work.mjs'))
  copyFileSync(new URL('../../../integrations/rakazo/open-work.mjs',import.meta.url),join(root,'work.mjs'))
  await exercise(join(root,'work.mjs'))
  if(process.argv[3])await exercise(resolve(process.argv[3],'open-work.mjs'))
}finally{rmSync(root,{recursive:true,force:true})}

if(process.argv[3]){
  const {install,INLINE_CHANNEL_ROUTES}=await file(resolve(process.argv[3],'channel.js'))
  const endpoint='open-work'
  assert.ok(INLINE_CHANNEL_ROUTES.includes(endpoint))
  function fixture(desktop){
    process.env.DS_BOT_APP=desktop?'1':'0'
    let phone
    const rt={ctx:{on(){},effect(){}},state:{bots:{nova:{id:'nova'}},rooms:{},agents:{}},
      chatOf:id=>id,botOf:id=>rt.state.bots[id],refresh:async()=>{},load:async()=>{},phoneServe(fn){phone=fn},readOnly:()=>undefined}
    install(rt)
    return {rt,phone}
  }
  const other=fixture(false).rt
  const {rt,phone}=fixture(true)
  for(const op of ['list','add','update','remove','access']){
    const req={op,botId:'nova'}
    assert.equal((await phone(endpoint,req)).error.code,'bot/refused')
    assert.equal((await rt.channelCall(endpoint,req,null,{validatePageAsk(){}})).error.code,'bot/refused')
    assert.equal((await other.channelCall(endpoint,req)).error.code,'bot/refused')
  }
  const local=await rt.channelCall(endpoint,{op:'list',botId:'nova'})
  assert.ok(local.ok,JSON.stringify(local))
  rt.readOnly=()=>'locked'
  assert.equal((await rt.channelCall(endpoint,{op:'access',botId:'nova'})).error.code,'bot/read-only')
  console.log('PASS installed dispatcher desktop list, read-only, phone, embedded page and non-desktop controls')
}
