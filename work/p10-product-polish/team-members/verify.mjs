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
const link=origin+'/invite/'+'a'.repeat(43)
const owner={userId:'A',email:'alice@example.test',role:'owner',name:'Alice'}
const guest={userId:'B',email:'bob@example.test',role:'member',name:'Bob',guest:true}
const addable={userId:'C',name:'Claude',email:'claude@example.test'}
const person={id:'A',email:owner.email}
const sender=new EventEmitter()
const requests=[],violations=[]
let mode='',members=[owner,guest],attempts=0,release
function json(value){return Response.json({json:value})}
const session={fromPartition(){return {
  async clearStorageData(){},
  async fetch(url,init){
    const path=new URL(url).pathname
    if(path.startsWith('/api/auth/'))return Response.json({user:person,success:true})
    const body=JSON.parse(init.body).json
    const unscoped=['/rpc/spaces/list','/rpc/spaces/invites/preview','/rpc/spaces/invites/accept'].includes(path)
    if(init.headers.get('x-rakazo-space-id')!==(unscoped?null:'studio') ||
       init.headers.get('x-rakazo-expected-user-id')!==person.id || init.redirect!=='error' ||
       new URL(url).origin!==origin || init.headers.get('origin')!==origin ||
       path.includes('/invite/') || init.method!=='POST')violations.push(path)
    requests.push(path)
    if(mode==='revoke')return new Response(null,{status:403})
    if(mode==='logout')return new Response(null,{status:401})
    if(path==='/rpc/spaces/list')
      return json({spaces:[{id:'studio',name:'Studio',bots:['hidden']}],current:{id:'studio'}})
    if(path==='/rpc/spaces/members/list'){
      if(mode==='wait')await new Promise(r=>release=r)
      if(body.spaceId!=='studio')violations.push('scope')
      return json({spaceName:'Studio',members,canManage:mode!=='fake',openInvites:mode==='limit'?20:1,
        addable:[addable],enrollOrganizationMembers:false,organizationName:'Org'})
    }
    if(path==='/rpc/spacePolicy/get')
      return json({canEdit:true,model:null,membersCreateBots:true,allowedTools:['app:hidden'],tools:['hidden']})
    if(path==='/rpc/spaceSettings/overrides')return json(['models'])
    if(path==='/rpc/spaces/invites/preview'){
      if(body.token!=='a'.repeat(43))violations.push('token')
      if(mode==='expired')return new Response('hidden',{status:404})
      return json({spaceId:'studio',spaceName:'Studio',inviterName:mode==='changed'?'Eve':'Bob',alreadyMember:false})
    }
    attempts++
    if(path==='/rpc/spaces/invites/create'){
      if(JSON.stringify(body)!=='{"spaceId":"studio"}')violations.push('unexpected email')
      if(mode==='lost')throw new Error('hidden')
      return json({url:link.replace('team.','other.'),expiresAt:new Date().toISOString()})
    }
    violations.push(path)
    return new Response(null,{status:400})
  }
}}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},session)
const run=(op,data={})=>dispatchTeam(sender,{id,op,...data},session)
await run('login',{email:person.email,password:'temporary'})
const preview=()=>run('previewInvite',{link})
const read=()=>run('spaces')
const change=(ticket,action,userId)=>run('manageSpace',{ticket,action,userId,email:'nobody@example.test'})
for(const bad of [link+'#',link+'?',link+'/',link+'x',link.slice(0,-1),link.replace('team.','other.'),
    link.replace('https:','http:'),link.replace('team.', 'me@team.'),link.replace('/invite','/foo/../invite'),
    link.replace('/invite','/%69nvite'),link.replace('/invite','/invite\\'),link+'\n']){
  assert.deepEqual(await run('previewInvite',{link:bad}),{error:'inviteLink'})
}
assert.equal(requests.length,0)
const first=await preview()
assert.ok(!JSON.stringify(first).includes('a'.repeat(43)))
assert.equal((await run('joinSpace',{ticket:'forged'})).error,'spaceChanged')
assert.equal((await run('joinSpace',{ticket:first.ticket})).error,'spaceChanged')
const fresh=await preview()
mode='changed'
assert.equal((await run('joinSpace',{ticket:fresh.ticket})).error,'spaceChanged')
mode='expired'
assert.deepEqual(await preview(),{error:'inviteGone'})
mode=''
const abandoned=await preview()
await run('exitSpaces')
assert.equal((await run('joinSpace',{ticket:abandoned.ticket})).error,'spaceChanged')
const view=await run('spaces',{rules:true})
assert.deepEqual(view.rules,{model:null,toolCount:1,membersCreateBots:true,overrides:['models']})
assert.ok(!JSON.stringify(view).includes('hidden'))
const n=requests.length
const poll=await run('spaces',{spaceId:'studio',poll:true})
assert.equal(poll.ticket,view.ticket)
assert.deepEqual(requests.slice(n),['/rpc/spaces/members/list'])
for(const [action,target] of [['remove','A'],['remove','X'],['add','B'],['add','X'],['leave'],['enroll'],['erase']]){
  const {ticket}=await read()
  assert.ok((await change(ticket,action,target)).error)
}
assert.equal((await run('spaces',{spaceId:'unknown'})).error,'spaceAccess')
const stale=await read()
members=[owner,{...guest,email:'other@example.test'}]
assert.equal((await change(stale.ticket,'remove','B')).error,'spaceChanged')
mode='fake'
assert.deepEqual(await read(),{error:'spaceAccess'})
mode='limit'
assert.equal((await change((await read()).ticket,'create')).error,'inviteLimit')
mode=''
const token=(await read()).ticket
mode='revoke'
assert.deepEqual(await change(token,'remove','B'),{error:'spaceAccess'})
mode=''
assert.equal((await change(token,'remove','B')).error,'spaceChanged')
assert.equal(attempts,0)
assert.equal((await change((await read()).ticket,'create')).error,'invalid')
mode='lost'
const current=(await read()).ticket
assert.deepEqual(await change(current,'create'),{error:'network'})
assert.equal((await change(current,'create')).error,'spaceChanged')
assert.equal(attempts,2)
mode=''
const final=(await read()).ticket
mode='wait'
const inflight=change(final,'remove','B')
await new Promise(resolve=>setImmediate(resolve))
assert.deepEqual(await read(),{error:'busy'})
assert.deepEqual(await run('close'),{revoked:true})
release()
assert.ok((await inflight).error)
assert.deepEqual(await read(),{error:'closed'})
assert.equal(attempts,2)
assert.deepEqual(violations,[])
console.log('PASS malformed and cross-origin invite rejection, preview binding, no token echo, no mail, rule projection')
console.log('PASS scoped polling, stale roster, owner and role checks, 20-link cap, revoke, ambiguous write, busy and close')
