// No provider, database or live site. Exercise the assembled main-process RPC client.
import assert from 'node:assert/strict'
import {EventEmitter} from 'node:events'
import {randomUUID} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const kit=pathToFileURL(resolve(process.argv[2],'team-kit.mjs'))
const source=readFileSync(new URL('../../../integrations/rakazo/team-session.mjs',import.meta.url),'utf8')
  .replace('../node_modules/ds-bot/src/host/upstream/page-kit/team-kit.mjs',kit.href)
  .replace('./team-templates.mjs',new URL('../../../integrations/rakazo/team-templates.mjs',import.meta.url).href)
const {dispatchTeam}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))
const sender=new EventEmitter()
const origin='https://team.example.test'
const user={id:'u',email:'tester@example.test'}
const listing={id:'sample',name:'Garden',version:1,description:'',instructions:'Write weekly notes.',
  summary:'Team reports',skills:[],routines:[],apps:[],botId:null}
const state={userId:user.id,spaceId:'home',isAdmin:false,templateSharingEnabled:true}
const writes=[],errors=[]
const reply=json=>Response.json({json})
const marker=randomUUID()
let fail, duplicate=false
const jar={async clearStorageData(){},async fetch(url,init){
  const path=new URL(url).pathname
  if(path.startsWith('/api/auth/'))return Response.json({user,success:true})
  if(!url.startsWith(origin+'/rpc/') || init.method!=='POST'||init.redirect!=='error'||
    init.headers.get('x-rakazo-space-id')!==(path==='/rpc/spaces/list'?null:'home') ||
    init.headers.get('x-rakazo-expected-user-id')!==user.id)errors.push('scope')
  if(path==='/rpc/spaces/list')return reply({current:{id:'home'},spaces:[{id:'home',name:'Garden'}]})
  if(path==='/rpc/me')return reply(state)
  if(path==='/rpc/bots/templates')return reply(duplicate?[listing,listing]:[listing])
  if(path==='/rpc/bots/createFromTemplate'){
    writes.push(JSON.parse(init.body).json)
    if(fail)return Response.json({message:marker},{status:fail})
    listing.botId='new-id'
    return reply({bot:{id:listing.botId,spaceId:'home'},created:true})
  }
  errors.push(path)
  throw Error('Unexpected RPC')
}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},{fromPartition:()=>jar})
await dispatchTeam(sender,{op:'login',id,email:user.email,password:randomUUID()})
let last
async function run(mode,extra={},error){
  last=await dispatchTeam(sender,{op:'templates',mode,id,ticket:last?.ticket,...extra})
  assert.equal(last.error,error)
  assert.ok(!JSON.stringify(last).includes(marker))
  return last.library
}
async function open(){
  const {items}=await run('open')
  return (await run('detail',{token:items[0].token})).detail
}
async function prepare(){
  await open()
  await run('review',{action:'install',name:'Review copy'})
}
await run('open',{tab:'pending'},'tplAccess')
await run('open',{spaceId:'other'},'tplAccess')
state.spaceId='other'
await run('open',{},'tplAccess')
state.spaceId='home'
duplicate=true
await run('open',{},'invalid')
duplicate=false
await run('open')
await run('detail',{token:listing.id},'tplChanged')
await open()
await run('review',{action:'approve'},'tplAccess')
for(const bad of ['user@example.test','C:\\Users\\Pat\\file','/home/pat','password=sample']){
  listing.instructions=bad
  const detail=await open()
  assert.equal(detail.problem,'tplSensitive')
  assert.equal(detail.content,undefined)
  await run('review',{action:'install',name:'Example'},'tplAccess')
}
listing.instructions='Write weekly notes.'
await open()
await run('review',{action:'install',name:'   '},'tplInput')
await prepare()
listing.version++
await run('apply',{},'tplChanged')
assert.equal(writes.length,0)
for(const [status,code] of [[409,'tplChanged'],[429,'tplLimit'],[422,'tplRejected'],[503,'network']]){
  fail=status
  await prepare()
  const ticket=last.ticket
  const before=writes.length
  await run('apply',{},code)
  await run('apply',{ticket},'tplChanged')
  assert.equal(writes.length,before+1)
}
fail=null
await prepare()
assert.equal((await run('apply',{action:'withdraw',name:'Forged',templateId:'other'})).notice,'install')
for(const input of writes)assert.deepEqual(input,{name:'Review copy',templateId:'sample',version:2})
const created=await open()
assert.ok(created.used)
assert.ok(!JSON.stringify(created).includes(listing.botId))
await run('review',{action:'install',name:'Again'},'tplAccess')
assert.equal(writes.length,5)
assert.deepEqual(errors,[])
await dispatchTeam(sender,{op:'close',id})
console.log('PASS authenticated scope, non-admin, stale version, forged token/action, sensitive text, duplicate listing and copy')
console.log('PASS 409/429/422/503, no raw error, no replay after uncertain write, reviewed name and version only')
