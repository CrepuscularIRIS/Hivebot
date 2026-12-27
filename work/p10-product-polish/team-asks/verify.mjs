// Node test of the exact client bundle. No network, account or Electron needed.
import assert from 'node:assert/strict'
import { EventEmitter } from 'node:events'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const kit=pathToFileURL(resolve(process.argv[2],'team-kit.mjs'))
const src=readFileSync(new URL('../../../integrations/rakazo/team-session.mjs',import.meta.url),'utf8')
  .replace('../node_modules/ds-bot/src/host/upstream/page-kit/team-kit.mjs',kit.href)
const {answerFor,serverOrigin,conversationTarget,dispatchTeam}=await import(
  'data:text/javascript;base64,'+Buffer.from(src).toString('base64'))
const origin='https://team.example.org'
const path='/app/c/chat?space=dev'
const link=origin+path
assert.equal(serverOrigin(origin+'/'),origin)
assert.equal(serverOrigin('http://[::1]:4001'),'http://[::1]:4001')
assert.deepEqual(conversationTarget(origin,link),{space:'dev',conversation:'chat',path})
for(const url of ['http://example.org','file:///app','https://a@host','https://host/?a',origin+'/app',
  origin+'\\host','http://localhost.example.org'])assert.throws(()=>serverOrigin(url),/server/)
for(const url of [origin+'/app/c/chat',link+'&space=dev',link+'#fragment',link.replace('chat','a%2Fb'),
  'https://alice@team.example.org'+path,link.replace('team.','other.')])assert.throws(()=>conversationTarget(origin,url),/link/)
const ask={kind:'ask',text:'Which?',actions:[{label:'Linux',id:'x64'}]}
const pick={answer:{selected:['Linux']}}
const secret={kind:'ask',text:'hidden',input:'secret'}
assert.deepEqual(answerFor(ask,pick),{answer:'x64'})
assert.deepEqual(answerFor(secret,{dismiss:true}),{answer:'',dismiss:true})
for(const attrs of [secret,{approvalEffectId:'pay'},{receipt:{}},{newPolicy:true},{outgoingDraft:{}},
  {loginFields:[]},{sharedBrowser:true},{instructionUpdate:{}},{emailRecipients:[]},{actions:[...ask.actions,...ask.actions]}])
  assert.throws(()=>answerFor({...ask,...attrs},pick),/protected/)
for(const answer of [{},{selected:['Linux','Linux']},{selected:['Windows']},{selected:['Linux'],custom:'other'}])
  assert.throws(()=>answerFor(ask,{answer}),/invalid/)
console.log('PASS trusted origin and space link, label mapping, protected requests, secret decline, invalid choices')

const sender=new EventEmitter()
const user={id:'member',email:'member@example.test'}
const json=o=>Response.json(o)
let writes=0, cleared=0, messages=[ask], lost=false
const session={fromPartition(name,options){
  assert.match(name,/^hive-team-/)
  assert.equal(options.cache,false)
  return {
    async clearStorageData(){cleared++},
    async fetch(url,init){
      assert.equal(init.redirect,'error')
      assert.equal(init.credentials,'include')
      assert.equal(init.headers.get('origin'),origin)
      assert.equal(new URL(url).origin,origin)
      switch(new URL(url).pathname){
        case '/api/auth/sign-in/email':
          assert.equal(JSON.parse(init.body).rememberMe,false)
          return json({user})
        case '/api/auth/get-session':return json({user})
        case '/api/auth/sign-out':return json({success:true})
      }
      assert.equal(init.headers.get('x-rakazo-expected-user-id'),user.id)
      assert.equal(init.headers.get('x-rakazo-space-id'),'dev')
      const body=JSON.parse(init.body).json
      assert.equal(body.externalConversationId,'chat')
      if(url.endsWith('/asks'))return json({json:{title:'Team',messages:messages.map((block,i)=>({
        id:'m'+i,runId:'r'+i,blocks:[block],
      }))}})
      assert.equal(url,origin+'/rpc/externalConversations/answer')
      assert.deepEqual(body,{externalConversationId:'chat',messageId:'m0',runId:'r0',answer:'x64'})
      writes++
      messages=[]
      if(lost)throw new Error('private')
      return json({json:{ok:true}})
    },
  }
}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},session)
const run=(op,data={})=>dispatchTeam(sender,{id,op,...data},session)
assert.deepEqual(await run('login',{email:user.email,password:'fixture'}),{email:user.email})
assert.equal((await dispatchTeam(new EventEmitter(),{id,op:'open',link},session)).error,'closed')
const open=()=>run('open',{link})
let {cards}=await open()
const token=cards[0].token
const req=()=>run('answer',{token,...pick})
const [a,b]=await Promise.all([req(),req()])
assert.deepEqual(a.cards,[])
assert.equal(b.error,'busy')
assert.equal((await req()).error,'stale')
assert.equal(writes,1)
messages=[secret,secret]
cards=(await open()).cards
assert(cards.every(c=>c.kind==='protected') && !JSON.stringify(cards).includes('hidden'))
assert.equal((await run('answer',{token:cards[0].token,dismiss:true})).error,'stale')
messages=[ask]
lost=true
const submit={token:(await open()).cards[0].token,...pick}
assert.deepEqual(await run('answer',submit),{error:'network'})
assert.equal((await run('answer',submit)).error,'stale')
assert.deepEqual((await run('refresh')).cards,[])
assert.equal(writes,2)
sender.emit('did-start-navigation',{},origin,false,true)
await new Promise(setImmediate)
assert.equal(cleared,1)
assert.equal((await open()).error,'closed')
console.log('PASS isolated session, header scope, concurrent submit, redaction, ambiguous write, stale token and navigation cleanup')
