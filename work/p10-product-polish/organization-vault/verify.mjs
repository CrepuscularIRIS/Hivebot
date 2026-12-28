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
  .replace('./team-organization.mjs',new URL('../../../integrations/rakazo/team-organization.mjs',import.meta.url).href)
const {dispatchTeam}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))
const sender=new EventEmitter()
const origin='https://team.example.test'
const user={id:'u',email:'owner@example.test'}
const item={id:'a',name:'Atlas',origin:'https://example.test',hasSession:false,botIds:['b']}
const secret=randomUUID()
const input={url:item.origin+'/login',username:randomUUID(),password:secret,
  usernameLabel:'Username',passwordLabel:'Password',submitLabel:'Login',successHeading:'Welcome'}
const writes=[],errors=[]
let mode='',release
const response=json=>Response.json({json})
const jar={clearStorageData:async()=>{},fetch:async(url,init)=>{
  const path=new URL(url).pathname
  if(path.startsWith('/api/auth/'))return Response.json({user,success:true})
  const isVault=path.startsWith('/rpc/organizations/vault/')
  const op=path.split('/').pop()
  if(!url.startsWith(origin+'/rpc/organizations/') || init.method!=='POST'||init.redirect!=='error' ||
     init.headers.get('x-rakazo-space-id')!==(isVault?'home':null)||
     init.headers.get('x-rakazo-expected-user-id')!==user.id)errors.push('scope')
  if(op!=='signIn' && init.body.includes(secret))errors.push('leak')
  const manager=mode!=='demote'
  const role=manager?'owner':'member'
  const active=mode==='moved'?'other':'home'
  if(!isVault && op==='list' && path.endsWith('organizations/list'))return response({activeOrganizationId:'org',
    organizations:[{id:'org',name:'Lab',role,canManage:manager,spaceIds:[active],
      defaultSpaceId:active,pausedSpaceIds:mode==='paused'?[active]:[]}]})
  if(!isVault && op==='list')return response({members:[
    {userId:user.id,name:'Pat',email:user.email,role,manageable:false,roleChangeable:false}
  ],allowedDomains:[],invitations:[],canManage:manager})
  if(op==='settings'){
    if(mode==='hold')await new Promise(resolve=>release=resolve)
    return response({signInAvailable:mode!=='offline',
      agents:[{id:'b',name:'Helper',internal:secret},{id:'c',name:'Helper'}],
      logins:[{...item,sessionCipher:secret,botIds:mode==='change'?['c']:item.botIds}]})
  }
  if(op==='list')return response([item])
  const body=JSON.parse(init.body).json
  writes.push(op)
  if(mode==='lost')throw Error(secret)
  if(mode==='conflict')return Response.json({message:secret},{status:409})
  if(mode==='busy')return Response.json({message:secret},{status:429})
  if(mode==='declined')return Response.json({message:secret},{status:400})
  if(op==='signIn'){
    if(JSON.stringify(Object.keys(body).sort())!==JSON.stringify([...Object.keys(input),'loginId'].sort())
      || body.password!==secret || body.loginId!==item.id)errors.push('fields')
    item.hasSession=true
    return response({...item,unexpected:secret})
  }
  if(op==='setAgents'){
    if(body.expectedBotIds.join()!=='b'||body.botIds.join()!=='c')errors.push('grants')
    item.botIds=body.botIds
    return response(item)
  }
  errors.push('unexpected write')
  throw Error('bad input')
}}
const session={fromPartition:()=>jar}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},session)
const run=async(op,extra={})=>{
  const result=await dispatchTeam(sender,{op,id,...extra},session)
  assert(!JSON.stringify(result).includes(secret))
  return result
}
await run('login',{email:user.email,password:randomUUID()})
const open=async()=>run('openVault',{ticket:(await run('organizations')).ticket,space:'other'})
const review=async(action,extra={})=>run('reviewVault',{ticket:(await open()).ticket,action,loginId:item.id,...extra})
const confirm=(review,extra={})=>run('applyVault',{ticket:review.ticket,...extra})
for(mode of ['paused','demote'])assert.equal((await open()).error,'orgAccess')
mode='offline'
assert.equal((await review('signIn')).error,'vaultDisabled')
mode=''
for(const botIds of [['other'],['b','b'],['b'],null]){
  assert.ok((await review('setAgents',{botIds})).error)
}
for(const url of ['http://example.test','https://example.test:8443','https://example.test.evil.org',
  'https://name:pwd@example.test','https://other.example.test','https://example.test@evil.org',
  'https://example.test\\@evil.org','javascript:void(0)']){
  const step=await review('signIn')
  assert.equal((await confirm(step,{...input,url})).error,'vaultSite')
}
for(const change of ['moved','paused','demote','change']){
  const step=await review('remove')
  mode=change
  assert.ok((await confirm(step)).error)
  mode=''
}
assert.equal(writes.length,0)
const same=await open()
const refresh=await run('refreshVault',{ticket:same.ticket,poll:true})
assert.equal(refresh.ticket,same.ticket)
mode='change'
assert.notEqual((await run('refreshVault',{ticket:same.ticket,poll:true})).ticket,same.ticket)
mode=''
const sign=await review('signIn')
const saved=await confirm(sign,{...input,loginId:'other',steps:['bad'],space:'foreign'})
assert.equal(saved.vault.logins[0].hasSession,true)
assert.ok((await confirm(sign,input)).error)
const grant=await review('setAgents',{botIds:['c']})
assert.deepEqual((await confirm(grant,{botIds:['b']})).vault.logins[0].botIds,['c'])
assert.deepEqual(writes,['signIn','setAgents'])
for(const [failure,code] of [['lost','network'],['conflict','vaultChanged'],['busy','vaultBusy'],['declined','vaultRejected']]){
  const step=await review('signIn')
  mode=failure
  assert.equal((await confirm(step,input)).error,code)
  mode=''
  assert.ok((await confirm(step,input)).error)
}
const pending=await review('signIn')
mode='hold'
const flight=confirm(pending,input)
await new Promise(resolve=>setImmediate(resolve))
assert.equal((await confirm(pending,input)).error,'busy')
assert.deepEqual(await run('close'),{revoked:true})
release()
assert.ok((await flight).error)
assert.equal(writes.length,6)
assert.deepEqual(errors,[])
console.log('PASS disabled provider, foreign site, role and space change, paused space, invalid bot, changed grants')
console.log('PASS exact fields, no secret echo, expectedBotIds, review binding, 400/409/429, no retry, close during preflight')
