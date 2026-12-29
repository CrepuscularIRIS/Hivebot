// Run from the patched ds-bot source with its test/harness-resolve.mjs.
// Fake provider responses only. No driver, user profile or model service.
import assert from 'node:assert/strict'
import {mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {test} from 'node:test'

const {createRuntime}=await import(pathToFileURL(resolve('index.js')))
const {fakeContext}=await import(pathToFileURL(resolve('test/fake-ctx.js')))
const turn=()=>new Promise(resolve=>setImmediate(resolve))

test('session reset cancels pending access, preserves refusals, holds and stored grants',async t=>{
  const home=mkdtempSync(join(tmpdir(),'hive-clear-'))
  const file=join(home,'state.json')
  const stored={'/Apps/Calendar.app':{name:'Calendar',path:'/Apps/Calendar.app',grantedAt:1}}
  const id='owner'
  writeFileSync(file,JSON.stringify({
    version:1,revision:1,mainBotIds:[id],rooms:{},exchanges:[],exchangeTurns:{},questions:{},
    bots:{owner:{id,sessionId:id,createdAt:1,name:'Owner',role:'',instructions:'',
      computer:{level:'background',apps:stored}}},
  }))
  const ctx=fakeContext()
  const rt=createRuntime(ctx,{home})
  t.after(async()=>{await ctx.dispose();rmSync(home,{recursive:true,force:true,maxRetries:3})})
  await rt.load()
  await rt.computerEndpoint('set-enabled',{enabled:true})
  const gate=ctx.listeners.get('tools/pre-execute').find(fn=>fn.name==='computerGate')
  const track=ctx.listeners.get('tools/execute').find(fn=>fn.name==='computerTrack')
  const agent={id}
  const windows=['Notes','Cards','Draft','Mail'].map((name,i)=>({name,pid:80+i,path:'/Apps/'+name+'.app'}))
  await track({name:'cua_driver_native__list_windows',arguments:{},agent,callId:'list'},async()=>({windows}))
  const live=()=>rt.computerLive()
  const attempt=(pid,callId)=>gate({name:'cua_driver_native__click',arguments:{pid},callId,agent},async()=>'allowed')
  const answer=(id,answer)=>rt.computerEndpoint('app-answer',{id,answer})
  async function request(pid,label){
    const pending=attempt(pid,label)
    await turn()
    const ask=Object.values(live().asks).find(a=>a.callId===label)
    assert.ok(ask,label)
    return {pending,ask}
  }
  async function decide(pid,label,value){
    const {pending,ask}=await request(pid,label)
    assert.equal(await answer(ask.id,value),true)
    return pending
  }
  assert.equal((await decide(81,'deny','deny')).kind,'deny')
  assert.equal(await decide(80,'notes','once'),'allowed')
  assert.equal(await decide(82,'draft','once'),'allowed')
  assert.equal(live().bots.owner.temporarySessions,1)
  const {ask,pending}=await request(83,'pending')
  rt.stopChat=()=>assert.fail('must not stop the chat')
  assert.equal(await rt.hiveClearAccess(id),true)
  assert.equal((await pending).kind,'deny')
  assert.equal(await answer(ask.id,'always'),false)
  assert.equal(await rt.hiveClearAccess(id),false)
  assert.equal(live().bots.owner.temporarySessions,0)
  assert.deepEqual(live().asks,{})
  const denied=attempt(81,'retry-denied')
  await turn()
  assert.deepEqual(live().asks,{})
  assert.equal((await denied).kind,'deny')
  assert.equal(await decide(80,'new-notes','once'),'allowed')
  assert.equal((await decide(82,'new-draft','deny')).kind,'deny')
  await rt.computerEndpoint('takeover',{botId:id})
  assert.equal(await rt.hiveClearAccess(id),true)
  assert.equal(live().bots.owner.state,'user')
  assert.deepEqual(rt.botOf(id).computer.apps,stored)
  assert.deepEqual(JSON.parse(readFileSync(file,'utf8')).bots.owner.computer.apps,stored)
})
