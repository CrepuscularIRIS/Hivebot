// Node test of the exact client bundle. No network, account or Electron needed.
import assert from 'node:assert/strict'
import { EventEmitter } from 'node:events'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const kit=pathToFileURL(resolve(process.argv[2],'team-kit.mjs'))
const src=readFileSync(new URL('../../../integrations/rakazo/team-session.mjs',import.meta.url),'utf8')
  .replace('../node_modules/ds-bot/src/host/upstream/page-kit/team-kit.mjs',kit.href)
  .replace('./team-organization.mjs',new URL('../../../integrations/rakazo/team-organization.mjs',import.meta.url).href)
const {dispatchTeam}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'))
const sender=new EventEmitter()
const origin='https://team.example.org'
const uuid='a'.repeat(8)+'-bbbb-4ccc-8ddd-'+'e'.repeat(12)
const link=origin+'/join/'+uuid
const user={id:'one',email:'owner@example.test'}
const requests=[],writes=[],bad=[]
const answer=value=>Response.json({json:value})
let mode='',release
const session={fromPartition(){return {
  async clearStorageData(){},
  async fetch(url,init){
    const path=new URL(url).pathname
    if(path.startsWith('/api/auth/'))return Response.json({user,success:true})
    const body=JSON.parse(init.body).json
    if(init.headers.get('x-rakazo-space-id')!==(path.endsWith('/integrations')?'s1':null) || init.headers.get('x-rakazo-expected-user-id')!==user.id ||
       init.headers.get('origin')!==origin || init.method!=='POST' || init.redirect!=='error' ||
       !url.startsWith(origin+'/rpc/organizations/'))bad.push(path)
    requests.push(path)
    if(mode==='revoked')return new Response('hidden',{status:403})
    if(path.endsWith('/organizations/list'))return answer({activeOrganizationId:'root',organizations:[
      {id:'root',defaultSpaceId:mode==='outside'?'s2':'s1',pausedSpaceIds:mode==='paused'?['s1']:[],
       policy:{allowGuests:mode!=='policy',allowPersonalMcp:true,allowCustomApis:true,allowPersonalPlugins:true,
         allowPersonalModels:false,allowNeverAsk:false,allowPermanentApprovals:false,ignored:'hidden'},name:'Lab',role:'owner',canManage:true,spaceIds:['s1']},
      {id:'two',name:'Lab',role:'member',canManage:false,spaceIds:['s2']},
    ]})
    if(path.endsWith('/integrations'))return answer([{kind:'mcp',name:null,connectedMembers:2,shared:1,token:'hidden'}])
    if(path.endsWith('/members/list')){
      const manage=body.organizationId==='root'
      if(mode==='wait')await new Promise(r=>release=r)
      const sample={calls:requests.length,tokens:7,missingTokens:1,unpriced:1,estimatedUsd:0.06,measuredUsd:0.15,
        settledUsd:0.1,reservedUsd:0.01,budgetCents:0,editable:false,internal:'hidden'}
      const me={monthlyUsage:sample,userId:user.id,email:user.email,name:'Kai',role:manage?'owner':'member',
        manageable:false,roleChangeable:false,image:'hidden'}
      const member={userId:'target',name:'Pat',email:'pat@example.test',role:'member',manageable:true,
        roleChangeable:true,monthlyUsage:{editable:true,budgetCents:mode==='quota'?31:0,measuredUsd:7}}
      return answer({members:manage?[me,member]:[me],canManage:manage,
        allowedDomains:mode==='domain'?['example.test']:[],
        invitations:[{id:uuid,email:'pat@example.test',url:mode==='foreign'?link.replace('team','other'):link,
          expiresAt:'2030-11-01T14:00:00Z'}]})
    }
    if(path.endsWith('/preview')){
      if(body.invitationId!==uuid)bad.push('invitationId')
      if(mode==='unverified')return Response.json({json:{code:'EMAIL_NOT_VERIFIED',message:'hidden'}},{status:403})
      return answer({organizationName:mode==='rename'?'Edited':'Lab',inviterName:'Kai',email:'hidden'})
    }
    writes.push({path,body})
    if(mode==='lost')throw new Error('hidden')
    if(mode==='rate')return new Response(null,{status:429})
    if(mode==='badBatch')return answer({failed:['foreign@example.test'],manual:[]})
    if(path.endsWith('/invitations/create'))return answer({emailed:true,url:link})
    return answer({ok:true})
  },
}}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},session)
const run=(op,extra={})=>dispatchTeam(sender,{id,op,...extra},session)
await run('login',{email:user.email,password:'fixture'})
const list=(organizationId='root')=>run('organizations',{organizationId})
const review=async(action,extra={})=>run('reviewOrg',{ticket:(await list()).ticket,action,...extra})
const apply=(page,extra={})=>run('applyOrg',{ticket:page.ticket,...extra})
for(const input of [link+'#',link+'?a=1',link+'/',link+'a',link.replace('team','other'),
    link.replace('https:', 'http:'),link.replace('team.', 'user@team.'),link.replace('/join','/x/../join'),
    link.replace('/join','/%6aoin'),link.replace('/join','/invite'),link+'\n']){
  assert.deepEqual(await run('previewOrg',{link:input}),{error:'orgLink'})
}
assert.equal(requests.length,0)
const inventory=async()=>run('organizations',{ticket:(await list()).ticket,organizationId:'root',inventory:true,space:'s2'})
assert.deepEqual((await inventory()).inventory,[{kind:'mcp',name:null,connectedMembers:2,shared:1}])
for(mode of ['paused','outside'])assert.equal((await inventory()).error,'orgChanged')
assert.equal(requests.filter(p=>p.endsWith('/integrations')).length,1)
mode=''
const first=await list()
assert.ok(!JSON.stringify(first).includes(uuid) && !JSON.stringify(first).includes('hidden'))
assert.equal(first.org.members[0].usage.tokens,7)
assert.equal(first.org.members[1].usage,undefined)
assert.notEqual(first.choices[0].label,first.choices[1].label)
assert.equal((await run('orgLink',{ticket:first.ticket,index:0})).link.url,link)
const member=await list('two')
assert.equal(member.org.members[0].usage,undefined)
assert.deepEqual(member.org.invitations,[])
assert.equal((await run('orgLink',{ticket:member.ticket,index:0})).error,'orgAccess')
assert.equal((await run('organizations',{organizationId:'unlisted'})).error,'orgAccess')
mode='foreign'
assert.equal((await list()).error,'orgLink')
mode='unverified'
assert.deepEqual(await run('previewOrg',{link}),{error:'orgVerify'})
mode=''
const invite=await run('previewOrg',{link})
assert.ok(!JSON.stringify(invite).includes(uuid) && !JSON.stringify(invite).includes('hidden'))
mode='rename'
assert.equal((await run('joinOrg',{ticket:invite.ticket})).error,'orgChanged')
mode=''
for(const userId of ['one','absent']){
  for(const action of ['remove','role','budget'])
    assert.equal((await review(action,{userId,amount:'12'})).error,'orgAccess')
}
for(const amount of ['0.001','-50','21474836.48','1e2','USD','0'])
  assert.equal((await review('budget',{userId:'target',amount})).error,'orgInput')
for(const addresses of ['a@*','not-email','',Array.from({length:51},(_,i)=>i+'@example.test').join(',')])
  assert.equal((await review('invite',{addresses})).error,'orgInput')
for(const key of ['__proto__','allowAll','escape','constructor']){
  assert.equal((await review('policy',{key})).error,'orgAccess')
}
const policy=await review('policy',{key:'allowGuests',allowed:true})
assert.equal(policy.review.allowed,false)
mode='policy'
assert.equal((await apply(policy)).error,'orgChanged')
assert.equal(writes.length,0)
mode=''
const pending=await review('invite',{addresses:'pat@example.test'})
assert.deepEqual(pending.review.renew,['pat@example.test'])
mode='domain'
assert.equal((await apply(pending)).error,'orgChanged')
assert.equal((await review('invite',{addresses:'me@sub.example.test'})).error,'orgDomain')
mode=''
const old=await review('budget',{userId:'target',amount:'12.34'})
mode='quota'
assert.equal((await apply(old)).error,'orgChanged')
mode=''
const removed=await review('remove',{userId:'target'})
mode='revoked'
assert.equal((await apply(removed)).error,'orgAccess')
mode=''
assert.equal((await apply(removed)).error,'orgChanged')
assert.equal(writes.length,0)
const staged=await review('invite',{addresses:' ONE@EXAMPLE.TEST, one@example.test '})
assert.deepEqual(staged.review.emails,['one@example.test'])
const ok=await apply(staged,{action:'remove',userId:'target',email:'other@example.test'})
assert.deepEqual(ok.notice,{sent:1,failed:[],manual:[]})
assert.equal((await apply(staged)).error,'orgChanged')
assert.deepEqual(writes,[{path:'/rpc/organizations/invitations/create',body:{organizationId:'root',email:'one@example.test'}}])
mode='rate'
assert.equal((await apply(await review('invite',{addresses:user.email}))).error,'orgRate')
mode='badBatch'
assert.equal((await apply(await review('invite',{addresses:'a@example.test b@example.test'}))).error,'invalid')
mode='lost'
const lost=await review('cancel',{index:0})
assert.equal((await apply(lost)).error,'network')
assert.equal((await apply(lost)).error,'orgChanged')
mode=''
const final=await review('role',{userId:'target'})
mode='wait'
const inflight=apply(final)
await new Promise(resolve=>setImmediate(resolve))
assert.equal((await list()).error,'busy')
assert.deepEqual(await run('close'),{revoked:true})
release()
assert.ok((await inflight).error)
assert.equal(writes.length,4)
assert.deepEqual(bad,[])
console.log('PASS exact origin, opaque preview and links, identity, changed preview, private roster, bounded inputs')
console.log('PASS domain and budget races, reviewed recipient only, 429, bad batch, ambiguous write, revocation, sign-out race')
console.log('PASS paused or foreign inventory denied, changed policy rejected, changing counters preserve review, member usage redacted')
