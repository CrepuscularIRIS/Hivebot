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
const own=origin+'/sign-up?ref=sample88',link=origin+'/sign-up?ref=friend42'
const offer={canManage:true,trialAvailable:true,trialDays:7,referral:{url:own,rewards:0},private:'DO_NOT_SHOW'}
let org='Org',owner=true,billing=true,swap=false,fail=false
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
  if(path==='/rpc/organizations/list')return rpc({organizations:[{
    id:org,name:'Office',spaceIds:[space],role:owner?'owner':'member',canManage:owner}]})
  if(path==='/rpc/billing/status'){
    if(!billing || !owner || init.body.includes('referralCode'))violations.push('owner')
    return rpc(offer)
  }
  if(path==='/rpc/billing/claimReferral'){
    writes.push([space,JSON.parse(init.body).json])
    if(fail)throw Error('lost')
    return rpc({ok:true})
  }
  violations.push(path)
  throw Error('unexpected')
}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},{fromPartition:()=>jar})
await dispatchTeam(sender,{id,op:'login',email:user.email,password:randomUUID()})
let ticket
async function run(mode,extra={},expected){
  const result=await dispatchTeam(sender,{op:'referral',id,ticket,mode,...extra})
  if(result.ticket)ticket=result.ticket
  assert.equal(result.error,expected)
  for(const value of ['DO_NOT_SHOW','friend42',user.id,...(mode==='copy'?[]:['sample88'])])
    assert.ok(!JSON.stringify(result).includes(value))
  return result.referral
}
async function review(spaceId='a'){
  await run('open',{spaceId})
  assert.equal((await run('review',{link})).review,'nd42')
}
for(const invalid of [own,'https://other.test/sign-up?ref=a',link+'&x=1',link+'#add',origin+'/sign-up?ref=',
  origin+'/sign-up?ref='+('x'.repeat(65)),origin+'/sign-up?ref=a%2Fb',origin+'/sign-up?ref=a?ref=b']){
  await run('open')
  await run('review',{link:invalid},'refInput')
}
await run('open')
assert.equal((await run('copy')).copy,own)
offer.referral.url='https://other.test/sign-up?ref=a'
await run('open',{},'refRead')
offer.referral.url=own
await review()
owner=false
await run('apply',{},'refChanged')
assert.equal((await run('open')).name,undefined)
owner=true
billing=false
assert.equal((await run('open')).name,undefined)
billing=true
await review()
org='Changed'
await run('apply',{},'refChanged')
await review()
swap=true
await run('apply',{},'refChanged')
swap=false
await review()
offer.trialAvailable=false
await run('apply',{},'refChanged')
offer.trialAvailable=true
await review()
const stale=ticket
await run('open',{spaceId:'b'})
await run('apply',{ticket:stale},'refChanged')
assert.deepEqual(writes,[])
console.log('PASS malformed, foreign, self, non-owner, changed organization/account/terms, disabled billing and stale review')
await review('b')
const result=await run('apply',{spaceId:'a',code:'other',link:own})
assert.equal(result.submitted,true)
assert.equal(result.days,7)
assert.equal(result.rewards,0)
await run('apply',{},'refChanged')
assert.deepEqual(writes,[['b',{code:'friend42'}]])
await review()
fail=true
await run('apply',{},'network')
await run('apply',{},'refChanged')
assert.equal(writes.length,2)
assert.deepEqual(violations,[])
await dispatchTeam(sender,{op:'close',id})
console.log('PASS one reviewed code, no inferred reward or trial, isolated read, no replay after lost response, no payment routes')
