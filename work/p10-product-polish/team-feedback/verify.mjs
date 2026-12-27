// Exercise only the packaged session bridge. No subscription provider is used.
import assert from 'node:assert/strict'
import {EventEmitter} from 'node:events'
import {randomUUID} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const {dispatchTeam}=await import(pathToFileURL(resolve(process.argv[2],'resources/app/src/team-session.mjs')))
const origin='https://example.test'
const user={id:randomUUID(),email:'reader@example.test'}
const sender=new EventEmitter()
const spaces=[{id:'a',name:'Apple'},{id:'b',name:'Pear'}]
let billing=true,swap=false,fail=0
const writes=[],violations=[]
const jar={clearStorageData:async()=>{},async fetch(url,init){
  if(!url.startsWith(origin+'/') || init.redirect!=='error' || init.headers.get('origin')!==origin)
    violations.push('origin')
  const reply=Response.json
  const rpc=json=>reply({json})
  const path=new URL(url).pathname
  if(path==='/api/auth/sign-in/email'||path==='/api/auth/get-session')return reply({user})
  if(path==='/api/auth/sign-out')return reply({success:true})
  if(init.headers.get('x-rakazo-expected-user-id')!==user.id)violations.push('identity')
  if(path==='/rpc/spaces/list')return rpc({current:spaces[0],spaces})
  const space=init.headers.get('x-rakazo-space-id')
  if(!['a','b'].includes(space))violations.push('space')
  if(path==='/rpc/me')return rpc({userId:swap?'other':user.id,spaceId:space,billingEnabled:billing})
  if(path==='/rpc/feedback/submit'){
    writes.push([space,JSON.parse(init.body).json])
    if(fail==='lost')throw Error('DO_NOT_SHOW')
    if(fail==='empty')return rpc({id:''})
    if(fail)return new Response('DO_NOT_SHOW',{status:fail})
    return rpc({id:'DO_NOT_SHOW'})
  }
  violations.push(path)
  throw Error('unexpected')
}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},{fromPartition:()=>jar})
await dispatchTeam(sender,{id,op:'login',email:user.email,password:randomUUID()})
let ticket
async function run(mode,extra={},expected){
  const result=await dispatchTeam(sender,{op:'feedback',id,ticket,mode,...extra})
  if(result.ticket)ticket=result.ticket
  assert.equal(result.error,expected,mode+' returned '+result.error)
  for(const value of ['DO_NOT_SHOW',user.id,user.email])
    assert.ok(!JSON.stringify(result).includes(value))
  return result.feedback
}
const original={kind:'bug',description:'line 1\n说明'}
async function review(){
  await run('open',{spaceId:'b'})
  assert.deepEqual((await run('review',{...original,description:' '+original.description+'  '})).review,original)
}
billing=false
assert.equal((await run('open')).enabled,false)
await run('review',original,'feedbackChanged')
billing=true
for(const invalid of [{kind:'other'},{description:' '},{description:'x'.repeat(2001)},{description:'x\x00'},{description:42}]){
  await run('open')
  await run('review',{...original,...invalid},'feedbackInput')
}
await review()
assert.deepEqual((await run('edit')).draft,original)
await run('apply',{},'feedbackChanged')
await review()
swap=true
await run('apply',{},'feedbackChanged')
swap=false
await review()
billing=false
await run('apply',{},'feedbackChanged')
billing=true
await review()
spaces[1].name='Different'
await run('apply',{},'feedbackChanged')
await review()
const stale=ticket
await run('open')
await run('apply',{ticket:stale},'feedbackChanged')
await review()
const clock=Date.now
Date.now=()=>clock()+181000
try{await run('apply',{},'feedbackChanged')}finally{Date.now=clock}
assert.deepEqual(writes,[])
console.log('PASS disabled service, invalid input, edit, user, capability, space rename, stale and expired review rejected before submission')
await review()
assert.equal((await run('apply',{kind:'feedback',description:'changed',spaceId:'a'})).sent,true)
await run('apply',{},'feedbackChanged')
assert.deepEqual(writes,[['b',original]])
await run('open')
const max={kind:'feedback',description:'x'.repeat(2000)}
await run('review',max)
await run('apply')
assert.deepEqual(writes[1],['a',max])
console.log('PASS one confirmed scoped bug with reviewed text only, plus 2000-character suggestion')
for(const [fault,error] of [[403,'feedbackRefused'],[429,'feedbackLimit'],[500,'feedbackUnknown'],['empty','feedbackUnknown'],['lost','network']]){
  fail=fault
  const count=writes.length
  await review()
  const used=ticket
  await run('apply',{},error)
  await run('apply',{ticket:used},'feedbackChanged')
  assert.equal(writes.length,count+1)
}
assert.deepEqual(violations,[])
await dispatchTeam(sender,{id,op:'close'})
console.log('PASS refusal, quota, server error, empty receipt and lost response. No replay, leaked identifiers or other routes')
