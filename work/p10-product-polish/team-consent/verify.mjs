// Exercise the packaged main process and its actual oRPC encoder with a controlled transport.
import assert from 'node:assert/strict'
import {EventEmitter} from 'node:events'
import {randomUUID} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const {dispatchTeam}=await import(pathToFileURL(resolve(process.argv[2],'resources/app/src/team-session.mjs')))
const origin='https://server.example.test'
const user={id:randomUUID(),email:'tester@example.test'}
const version='2026-11-12'
const key=randomUUID()
const recipient={key,name:'Test provider',detail:'',use:'model',allowed:false}
const sender=new EventEmitter()
const spaces=[{id:'a',name:'Orchard'},{id:'b',name:'Lab'}]
const make=()=>({recipients:[{...recipient}],scope:randomUUID(),version})
const rows={a:make(),b:make()}
const writes=[],violations=[]
let swap=false,drop=false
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
  const row=rows[space]
  if(!row)violations.push('space')
  if(path==='/rpc/me')return rpc({userId:swap?'other':user.id,spaceId:space})
  if(path==='/rpc/aiConsent/status')return rpc(row)
  writes.push([space,path,JSON.parse(init.body).json])
  if(!drop){
    row.recipients[0].allowed=path.endsWith('/allow')
    row.scope=randomUUID()
  }
  return rpc(row)
}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},{fromPartition:()=>jar})
await dispatchTeam(sender,{id,op:'login',email:user.email,password:randomUUID()})
let ticket
async function run(mode,extra={},expected){
  const result=await dispatchTeam(sender,{op:'sharing',id,ticket,mode,...extra})
  assert.equal(result.error,expected)
  for(const hidden of [key,user.id,rows.a.scope,rows.b.scope,'hidden.test'])
    assert.ok(!JSON.stringify(result).includes(hidden))
  if(result.ticket)ticket=result.ticket
  return result.sharing
}
async function review(action='allow',spaceId='a',error){
  const view=await run('open',{spaceId})
  const token=view.recipients[0].token
  return run('review',{action,token},error)
}
await review('decline','a','sharingChanged')
await run('apply',{},'sharingChanged')
await review()
rows.a.recipients[0].detail='New destination'
await run('apply',{},'sharingChanged')
await review()
rows.a.scope=randomUUID()
await run('apply',{},'sharingChanged')
await review()
swap=true
await run('apply',{},'sharingChanged')
swap=false
await review()
const stale=ticket
await run('open',{spaceId:'b'})
await run('apply',{ticket:stale},'sharingChanged')
rows.a.version='future'
await run('open',{},'sharingRead')
rows.a.version=version
rows.a.recipients.push({...recipient})
await run('open',{},'sharingRead')
rows.a.recipients.pop()
assert.equal(writes.length,0)
console.log('PASS no writes after required decline, replay, changed detail/scope/user/space, unknown version or duplicate key')
rows.b.recipients[0].privacyUrl='https://hidden.test/privacy?token=bad'
const before=rows.b.scope
await review('allow','b')
const allowed=await run('apply',{spaceId:'a',key:'wrong',action:'reset'})
assert.equal(allowed.recipients[0].allowed,true)
assert.equal(rows.a.recipients[0].allowed,false)
assert.deepEqual(writes,[['b','/rpc/aiConsent/allow',{scope:before,version,keys:[key]}]])
await run('apply',{},'sharingChanged')
await review('revoke','b')
await run('apply')
assert.equal(rows.b.recipients[0].allowed,false)
drop=true
await review()
await run('apply',{},'sharingUnknown')
assert.equal(writes.length,3)
assert.deepEqual(violations,[])
await dispatchTeam(sender,{op:'close',id})
console.log('PASS one reviewed key in selected space, header binding, hidden scope and URL query, revoke and stale readback')
