// Node test of the exact client bundle. No network, account or Electron needed.
import assert from 'node:assert/strict'
import { EventEmitter } from 'node:events'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const kit=pathToFileURL(resolve(process.argv[2],'team-kit.mjs'))
const src=readFileSync(new URL('../../../integrations/rakazo/team-session.mjs',import.meta.url),'utf8')
  .replace('../node_modules/ds-bot/src/host/upstream/page-kit/team-kit.mjs',kit.href)
const {dispatchTeam}=await import(
  'data:text/javascript;base64,'+Buffer.from(src).toString('base64'))
const origin='https://team.example.org'
const link=origin+'/app/dashboard?space=studio'
const user={id:'actor',email:'actor@example.test'}
const sender=new EventEmitter()
const json=o=>Response.json(o)
let mode='normal', body, requests=0
const session={fromPartition(){return {
  async clearStorageData(){},
  async fetch(url,init){
    assert.equal(init.redirect,'error')
    assert.equal(init.credentials,'include')
    assert.equal(init.headers.get('origin'),origin)
    assert.equal(new URL(url).origin,origin)
    switch(new URL(url).pathname){
      case '/api/auth/sign-in/email':return json({user})
      case '/api/auth/get-session':return json({user})
      case '/api/auth/sign-out':return json({success:true})
    }
    requests++
    assert.equal(init.headers.get('x-rakazo-expected-user-id'),user.id)
    assert.equal(init.headers.get('x-rakazo-space-id'),'studio')
    body=JSON.parse(init.body).json
    if(mode==='expired')return new Response(null,{status:401})
    if(mode==='forbidden')return new Response(null,{status:403})
    if(url.endsWith('/dashboard/list')){
      const item={threadId:'t',messageId:'msg',botId:'qa',botName:'Finch',groupId:null,status:'pending',
        title:'private',kind:'ask',block:{kind:'ask',text:'private',input:'secret'}}
      return json({json:{items:[item],pendingCount:1,bots:[{id:'qa',name:'Finch'}]}})
    }
    assert.equal(url,origin+'/rpc/threads/replies')
    return json({json:{
      messages:[{threadId:mode==='wrong'?'other':'t',role:'bot',seq:body.before?5:6,
        blocks:[{kind:'text',text:'Public'},{kind:'ask',input:'secret',text:'private'}]}],
      runIds:['r1','r1'],nextCursor:mode==='cursor'?40:body.before?null:6,
    }})
  }
}}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},session)
const run=(op,data={})=>dispatchTeam(sender,{id,op,...data},session)
assert.deepEqual(await run('login',{email:user.email,password:'fixture'}),{email:user.email})
for (const bad of [link+'#fragment',link+'&space=two',link.replace('team.','other.'),link.replace('dashboard','c/1'),origin+'/app/dashboard']){
  assert.equal((await run('dashboard',{link:bad})).error,'link')
}
assert.equal((await run('dashboard',{link,status:'all'})).error,'invalid')
assert.equal(requests,0)
async function open(){
  const result=await run('dashboard',{link})
  assert.deepEqual(body,{status:'pending',limit:50})
  assert.ok(!JSON.stringify(result).includes('private'))
  return result.items[0].token
}
const old=await open()
assert.equal((await run('answer',{token:old})).error,'link')
assert.equal(requests,1)
const token=await open()
const chain=()=>run('replies',{token})
const result=await chain()
assert.deepEqual(body,{botId:'qa',messageId:'msg'})
assert.deepEqual(result,{messages:[{seq:6,role:'bot',text:'Public'}],more:true,runs:1})
assert.equal((await run('replies',{token,older:true,before:99})).more,false)
assert.deepEqual(body,{botId:'qa',messageId:'msg',before:6})
assert.equal((await run('replies',{token,older:true})).error,'stale')
await open()
const count=requests
assert.equal((await chain()).error,'stale')
assert.equal(requests,count)
for (const [test,expected] of [['wrong','invalid'],['cursor','invalid'],['forbidden','unavailable'],['expired','auth']]){
  mode='normal'
  const next=await open()
  mode=test
  assert.equal((await run('replies',{token:next})).error,expected)
  assert.equal((await run('replies',{token:next})).error,test==='expired'?'closed':'stale')
}
console.log('PASS origin, scope, target, secret card, read-only, pagination, stale tokens, unrelated thread, 403 and 401')
