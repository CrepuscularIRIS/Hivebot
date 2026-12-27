import test from 'node:test'
import assert from 'node:assert/strict'
import { displayEnv,lease,local } from './hive-local.mjs'
import { visible,update } from './shelf.mjs'

const demo={DISPLAY:':4.0', HIVE_CU_DISPLAY:':99',HIVE_CU_AUTH:'/tmp/xvfb-run.a123/Xauthority'}
test('only distinct authenticated local displays are selected',()=>{
  assert.deepEqual(displayEnv(demo),{DISPLAY:':99',XAUTHORITY:demo.HIVE_CU_AUTH})
  for(const display of [':4','localhost:1','0',':99.0','',undefined])
    assert.equal(displayEnv({...demo,HIVE_CU_DISPLAY:display}),null)
  assert.equal(displayEnv({...demo,HIVE_CU_AUTH:'/tmp/xvfb-run.a/../../Xauthority'}),null)
  assert.equal(displayEnv({}),null)
})
test('no action in a regular desktop session',async()=>{
  if(!process.env.HIVE_CU_DISPLAY)
    assert.deepEqual(await local({},{op:'take'}),{error:'offline'})
})
test('passive frames cannot refresh a lease. Input refreshes it, release is immediate',()=>{
  let now=1000
  const active=lease(()=>now)
  assert.equal(active('click'),false)
  assert.ok(active('take'))
  now+=59999
  assert.ok(active('frame'))
  now++
  assert.equal(active('key'),false)
  assert.ok(active('take'))
  now+=100
  assert.ok(active('drag'))
  now+=59999
  assert.ok(active('frame'))
  assert.equal(active('release'),false)
  assert.equal(active('text'),false)
})
test('legacy sidebar allows pending requests, keeps wake markers for the modern client',()=>{
  const entries=[{kind:'bot',item:{id:'a'}},{kind:'room',item:{id:'b'}}]
  const rows=update(update({},'bot:a','hour',1),'room:b','archive',1)
  assert.deepEqual(visible(entries,rows,[],2),[])
  assert.deepEqual(visible(entries,rows,[{roomId:'b'},{botId:'a'}],2),entries)
  assert.deepEqual(visible(entries,rows,[],3600001),[entries[0]])
  assert.deepEqual(update(rows,'room:b','restore',3600001),{'bot:a':3600001})
  assert.throws(()=>update(rows,'agent:c','archive'))
  assert.throws(()=>update(rows,'bot:b','delete'))
})

import { EventEmitter } from 'node:events'
import { mkdtemp,rm,symlink } from 'node:fs/promises'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
test('window ownership, release on navigation and isolated local preferences',async t=>{
  const dir=await mkdtemp(join(tmpdir(),'hive-lease-'))
  const before={...process.env}
  Object.assign(process.env,demo,{HOME:dir})
  t.after(async()=>{
    for(const key of [...Object.keys(demo),'HOME']){
      if(before[key]===undefined)delete process.env[key]
      else process.env[key]=before[key]
    }
    await rm(dir,{recursive:true})
  })
  const a=new EventEmitter(),b=new EventEmitter()
  assert.deepEqual(await local(a,{op:'click'}),{error:'expired'})
  assert.deepEqual(await local(a,{op:'take'}),{held:true})
  assert.deepEqual(await local(b,{op:'take'}),{error:'busy'})
  assert.deepEqual(await local(b,{op:'observe'}),{error:'expired'})
  assert.deepEqual(await local(a,{op:'shell'}),{error:'invalid'})
  a.emit('did-start-loading')
  assert.deepEqual(await local(b,{op:'take'}),{held:true})
  await local(b,{op:'release'})
  assert.deepEqual(await local(b,{op:'observe'}),{error:'expired'})
  assert.deepEqual(await local(b,{op:'text',text:'a'}),{error:'expired'})
  await Promise.all(['bot:1','room:2'].map(id=>local(a,{op:'changeShelf',id,action:'archive'})))
  assert.deepEqual((await local(b,{op:'shelf'})).records,{'bot:1':'archive','room:2':'archive'})
  await local(a,{op:'clips',text:'中文摘录'})
  const {items}=await local(b,{op:'clips',text:'中文摘录'})
  assert.equal(items.length,1)
  assert.equal(items[0].text,'中文摘录')
  assert.equal((await local(b,{op:'clips',text:'a'.repeat(8001)})).error,'invalid')
  assert.deepEqual(await local(a,{op:'clips',remove:items[0].id}),{items:[]})
  const saved=process.env.HIVE_SHELF_ROOT
  try {
    process.env.HIVE_SHELF_ROOT=await mkdtemp(join(dir,'daily-'))
    assert.deepEqual((await local(a,{op:'shelf'})).records,{})
    if(process.platform==='win32') {
      // A junction exercises link rejection without Developer Mode or administrator rights.
      const link=join(process.env.HIVE_SHELF_ROOT,'linked')
      await symlink(dir,link,'junction')
      process.env.HIVE_SHELF_ROOT=link
    } else await symlink(join(dir,'chat-shelf.json'),join(process.env.HIVE_SHELF_ROOT,'saved-excerpts.json'))
    assert.deepEqual(await local(b,{op:'clips'}),{error:'shelf'})
  } finally {
    if(saved===undefined) delete process.env.HIVE_SHELF_ROOT
    else process.env.HIVE_SHELF_ROOT=saved
  }
})
