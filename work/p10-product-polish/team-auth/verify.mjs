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
const {dispatchTeam}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))
const origin='https://team.example.test'
const user={id:'tester',email:'member@example.test'}
const caps={passwordAuth:true,passwordReset:true,resetUrl:origin+'/reset-password'}
const password=randomUUID(),token=randomUUID()
const fields={name:'Researcher',email:user.email,password}
async function start(){
  const sender=new EventEmitter()
  const requests=[]
  let server={...caps},mode='',release,clear=0
  const jar={async clearStorageData(){clear++},async fetch(url,init){
    const path=new URL(url).pathname.slice('/api/auth/'.length)
    if(!url.startsWith(origin+'/api/auth/')||init.headers.get('origin')!==origin || init.redirect!=='error')requests.push('scope')
    const body=init.body?JSON.parse(init.body):null
    if(path==='capabilities'){
      if(body||init.method!=='GET')requests.push('read')
      if(mode==='wait')await new Promise(res=>release=res)
      return Response.json(server)
    }
    if(path==='get-session')return Response.json({user:mode==='swapped'?{...user,id:'other'}:user})
    if(path==='sign-out')return Response.json({success:true})
    requests.push({path,body})
    if(mode==='lost')throw Error(password)
    if(typeof mode==='number')return Response.json({message:password},{status:mode})
    if(path==='request-password-reset')return Response.json({status:true})
    if(path==='sign-up/email')return Response.json({user,token:mode==='pending'?null:token})
    throw Error('unexpected')
  }}
  const {id}=await dispatchTeam(sender,{op:'prepare',origin},{fromPartition:()=>jar})
  let ticket
  async function run(op,data={}){
    const value=await dispatchTeam(sender,{op,id,ticket,...data})
    assert.ok(![password,token].some(s=>JSON.stringify(value).includes(s)))
    if(value.options)ticket=value.options.ticket
    return value
  }
  return {run,server,requests,mode:m=>mode=m,resume:()=>release(),cleared:()=>clear}
}
for(const disabled of [{passwordAuth:false},{firstAccountSetup:true},{registrationOpen:false}]){
  const f=await start()
  Object.assign(f.server,disabled)
  assert.equal((await f.run('accountOptions')).options.register,false)
  assert.equal((await f.run('register',fields)).error,'entryRead')
  assert.deepEqual(f.requests,[])
}
for(const url of ['https://other.example.test/reset-password',origin+'/reset-password?redirect=evil',null]){
  const f=await start()
  f.server.resetUrl=url
  assert.equal((await f.run('accountOptions')).options.recover,false)
  assert.equal((await f.run('recover',fields)).error,'entryRead')
  assert.deepEqual(f.requests,[])
}
{
  const f=await start()
  await f.run('accountOptions')
  f.server.registrationOpen=false
  assert.equal((await f.run('register',fields)).error,'entryRead')
  f.server.registrationOpen=true
  assert.equal((await f.run('register',fields)).error,'entryRead')
  await f.run('accountOptions')
  assert.equal((await f.run('recover',{...fields,redirectTo:'https://other.test'})).notice,'recovery')
  assert.equal((await f.run('recover',fields)).error,'entryRead')
  assert.deepEqual(f.requests,[{path:'request-password-reset',body:{email:user.email,redirectTo:caps.resetUrl}}])
}
for(const [mode,code] of [[429,'entryRate'],[400,'entryRejected'],[503,'entryUnknown'],['lost','network'],['swapped','entryUnknown'],['pending',null],['ok',null]]){
  const f=await start()
  f.mode(mode)
  await f.run('accountOptions')
  const result=await f.run('register',{...fields,role:'owner'})
  if(code)assert.deepEqual(result,{closed:true,error:code})
  else if(mode==='pending')assert.deepEqual(result,{notice:'verification'})
  else assert.deepEqual(result,{email:user.email})
  assert.equal(f.cleared(),mode==='ok'?0:1)
  assert.deepEqual(f.requests,[{path:'sign-up/email',body:fields}])
}
{
  const f=await start()
  await f.run('accountOptions')
  f.mode('wait')
  const submit=f.run('register',fields)
  await f.run('close')
  f.resume()
  assert.equal((await submit).error,'closed')
  assert.deepEqual(f.requests,[])
}
console.log('PASS server-scoped capabilities, registration closed, password disabled, first setup, changed policy, foreign reset URL rejected')
console.log('PASS no password in recovery, no renderer redirect/role, one-use ticket, mismatch, 400/429/503/lost, no response secrets, close during recheck')
