// Use the exact main process modules and ZIP reader in the assembled app.
import assert from 'node:assert/strict'
import {EventEmitter} from 'node:events'
import {createRequire} from 'node:module'
import {randomUUID} from 'node:crypto'
import {mkdtemp,readdir,readFile,rm,symlink,writeFile,stat} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const file=resolve(process.argv[2],'resources/app/src/team-session.mjs')
const {zipSync}=createRequire(file)('fflate')
const {dispatchTeam}=await import(pathToFileURL(file))
const origin='https://server.example.test'
const dir=await mkdtemp(join(tmpdir(),'hive-account-'))
const path=join(dir,'private.zip')
const user={id:randomUUID(),name:'Apple',email:'orchard@example.test'}
const session={userId:user.id,id:randomUUID()}
const key=randomUUID(),password=randomUUID(),token=randomUUID(),other=randomUUID()
const security={hasPassword:true,passwordChangeEnabled:true}
const record='spaces/a/records.jsonl'
function zip(overrides={},entries={}){
  return Buffer.from(zipSync({
    'manifest.json':Buffer.from(JSON.stringify({format:'rakazo-account-export',version:1,
      exportedAt:new Date().toISOString(),user:{email:user.email},spaces:[{id:'a'}],...overrides})),
    [record]:Buffer.from('sample record'),...entries,
  },{level:0}))
}
const archive=zip()
const corrupt=Buffer.from(archive)
const index=corrupt.indexOf('sample record')
assert.ok(index>0)
corrupt[index]^=1
async function start(){
  const sender=new EventEmitter()
  const state={events:[],archive,status:200,store:false,session:{...session},user:{...user},credential:key,
    pick:()=>path,security:{...security}}
  const violations=[]
  const jar={clearStorageData:async()=>{},async fetch(url,init){
    const route=new URL(url).pathname
    if(!url.startsWith(origin+'/') || init.redirect!=='error' || init.cache!=='no-store')violations.push('scope')
    if(route==='/api/account/export'){
      state.events.push('download')
      if(init.credentials!=='omit'||init.method!=='GET'||new URL(url).searchParams.get('token')!==token)violations.push('archive')
      return new Response(state.archive,{status:state.status,headers:{'content-type':state.mime??'application/zip'}})
    }
    if(init.headers.get('origin')!==origin || init.credentials!=='include')violations.push('auth')
    if(route.startsWith('/rpc/') && (init.headers.has('x-rakazo-space-id') ||
      init.headers.get('x-rakazo-expected-user-id')!==user.id))violations.push('header')
    const reply=Response.json
    switch(route){
      case '/api/auth/sign-in/email':return reply({user})
      case '/api/auth/sign-out':return reply({success:true})
      case '/api/auth/get-session':return reply({session:state.session,user:state.user})
      case '/api/auth/account-security':return reply(state.security)
      case '/api/auth/capabilities':return reply({passkeyRpId:'server.example.test'})
      case '/api/auth/passkey/list-user-passkeys':return reply([{id:state.credential,name:'Office',
        userId:state.owner??user.id,publicKey:other,createdAt:'2026-12-25T10:00:00Z'}])
      case '/api/auth/list-sessions':
        return reply([session,{id:other,userId:state.owner??user.id}].map(s=>({...s,
          token,createdAt:'2026-12-25T10:00:00Z',expiresAt:'2027-01-01T10:00:00Z'})))
      case '/api/auth/update-user':
        state.events.push('rename')
        if(init.body!==JSON.stringify({name:'Reviewed'}))violations.push('name')
        state.user.name=JSON.parse(init.body).name
        return reply({status:true})
      case '/api/auth/confirm-identity':
        state.events.push('proof')
        if(init.body!==JSON.stringify({password}))violations.push('password')
        if(state.reject)return reply({message:password},{status:400})
        return reply({success:true})
      case '/rpc/export/accountToken':
        state.events.push('issue')
        return reply({json:{token}})
      case '/rpc/billing/accountDeletion':return reply({json:{storeCancelRequired:state.store}})
      default:violations.push('unreviewed');throw Error('unexpected call')
    }
  }}
  const {id}=await dispatchTeam(sender,{op:'prepare',origin},{fromPartition:()=>jar},async kind=>{
    if(kind!=='account')violations.push('picker')
    return state.pick()
  })
  await dispatchTeam(sender,{id,op:'login',email:user.email,password})
  let ticket
  state.run=async(mode,fields={},error)=>{
    const result=await dispatchTeam(sender,{id,op:'profile',mode,ticket,...fields})
    if(result.ticket)ticket=result.ticket
    assert.deepEqual(violations,[])
    for(const secret of [password,key,token,other,session.id,user.id,path])
      assert.ok(!JSON.stringify(result).includes(secret))
    assert.equal(result.error,error)
    return result.profile
  }
  state.close=()=>dispatchTeam(sender,{id,op:'close'})
  return state
}
async function review(action,page='summary'){
  const s=await start()
  await s.run('open',{page})
  await s.run('review',{action,name:'Reviewed'})
  return s
}
try{
  const f=await review('rename')
  assert.equal((await f.run('apply',{action:'erase',name:'Forged'})).name,'Reviewed')
  await f.run('apply',{},'profileChanged')
  assert.deepEqual(f.events,['rename'])
  const stale=await review('rename')
  stale.session.id=other
  await stale.run('apply',{},'profileChanged')
  assert.deepEqual(stale.events,[])
  const changed=await review('revoke','sessions')
  changed.owner=other
  await changed.run('apply',{},'invalid')
  const keys=await start()
  const {items}=await keys.run('open',{page:'keys'})
  await keys.run('review',{action:'removeKey',token:items[0].token})
  keys.credential=other
  await keys.run('apply',{password},'profileChanged')
  assert.deepEqual(keys.events,[])
  const blocked=await start()
  blocked.store=true
  await blocked.run('open',{page:'delete'})
  await blocked.run('review',{action:'erase'},'profileChanged')
  const store=await review('erase','delete')
  store.store=true
  await store.run('apply',{password,ack:true,email:user.email},'profileChanged')
  for(const fields of [{email:'wrong@example.test',ack:true},{email:user.email,ack:false}]){
    const s=await review('erase','delete')
    await s.run('apply',{password,...fields},'profileInput')
    assert.deepEqual(s.events,[])
  }
  console.log('PASS scoped actions, one use, changed account/session/passkey, foreign session, store restriction, email and acknowledgment required')
  const cancel=await review('save')
  cancel.pick=()=>null
  assert.equal((await cancel.run('apply',{password})).notice,'canceled')
  assert.deepEqual(cancel.events,[])
  const switcher=await review('save')
  switcher.pick=()=>{switcher.session.id=other;return path}
  await switcher.run('apply',{password},'profileChanged')
  assert.deepEqual(switcher.events,[])
  const gone=await review('save')
  gone.pick=async()=>{await gone.close();return path}
  await gone.run('apply',{password},'closed')
  assert.deepEqual(gone.events,[])
  const rejected=await review('save')
  rejected.reject=true
  await rejected.run('apply',{password},'profileRejected')
  assert.deepEqual(rejected.events,['proof'])
  console.log('PASS cancel, account switch and close in picker never issue a token, bad password stops before download')
  for(const scenario of [
    {archive:archive.subarray(0,40)},{archive:corrupt},{mime:'text/html'},{status:410},
    {archive:zip({user:{email:'elsewhere@example.test'}})},{archive:zip({version:2})},
    {archive:zip({spaces:[{id:'missing'}]})},{archive:zip({},{'spaces/../escape':Buffer.from('x')})},
  ]){
    const s=await review('save')
    Object.assign(s,scenario)
    await s.run('apply',{password},scenario.status===410?'profileChanged':'profileArchive')
    assert.deepEqual(s.events,['proof','issue','download'])
    assert.deepEqual(await readdir(dir),[])
  }
  for(const symbolic of [false,true]){
    if(symbolic)await symlink('existing',path)
    else await writeFile(path,'keep')
    const s=await review('save')
    await s.run('apply',{password},'profileExists')
    if(!symbolic)assert.equal(await readFile(path,'utf8'),'keep')
    await rm(path)
    assert.deepEqual(await readdir(dir),[])
  }
  const success=await review('save')
  assert.equal((await success.run('apply',{password,path:'ignored'})).notice,'save')
  assert.deepEqual(await readFile(path),archive)
  assert.equal((await stat(path)).mode & 0o777,0o600)
  assert.deepEqual(await readdir(dir),['private.zip'])
  console.log('PASS private ZIP, no replacement or extraction, 410, MIME, CRC, truncation, manifest version, owner, missing space, traversal and cleanup')
}finally{await rm(dir,{recursive:true,force:true})}
