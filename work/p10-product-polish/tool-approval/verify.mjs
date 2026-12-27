import assert from 'node:assert/strict'
import {existsSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
process.env.DS_BOT_APP='1'
const host=resolve(process.argv[2]??'integrations/rakazo')
const file=name=>pathToFileURL(resolve(host,name)).href
const {requestAccess,paintAccess,resumeAccess}=await import(file('tool-approval.mjs'))
const {manage}=await import(file('tool-access.mjs'))
const session='room',bot={id:'lead'},other={id:'nova'}
const rt={selfOf:()=>bot.id,chatOf:()=>session,botOf:id=>rt.state.bots[id],
  state:{bots:{lead:bot,nova:other}},teamWriteLease:()=>123,assertTeamWriteLease:n=>assert.equal(n,123),
  live:new Map([[session,{userInput:true}]]),readOnly(){},checkAwake(){}}
const items={field:{name:'field',kind:'mcp',transport:'stdio',approved:true,updatedAt:1}}
let failed=false,commits=0
async function commit({apply,rollback}){
  apply()
  if(failed){rollback();throw Error('store unavailable')}
  commits++
}
const submit=(callId,more={})=>requestAccess(rt,items,items.field,bot,{agent:{id:session},callId,...more},commit)
const denied={code:'bot/refused'}
for(const bad of [{agent:{id:'x'}},{rootCallId:'nested'},{signal:{aborted:true}}])await assert.rejects(submit('t',bad),denied)
for(const k of ['groupOwners','taskOwners']){
  rt[k]=new Map([[session,true]])
  await assert.rejects(submit('t'),denied)
  delete rt[k]
}
rt.live.get(session).userInput=false
await assert.rejects(submit('t'),denied)
rt.live.get(session).userInput=true
failed=true
await assert.rejects(submit('t'),/store/)
assert.equal(items.field.hiveCards,undefined)
failed=false
await submit('one')
await assert.rejects(submit('one'),denied)
await submit('two')
const decision=()=>({op:'dismiss',card:items.field.hiveCards.at(-1),name:'field',botId:bot.id,mode:'off',revision:items.field.updatedAt})
const run=body=>manage(rt,body,{items,commit})
const req=decision()
for(const patch of [{id:'forged'},{session:'foreign'},{call:'stale'}])
  await assert.rejects(run({...req,card:{...req.card,...patch}}),denied)
await assert.rejects(run({...req,botId:other.id}),denied)
await assert.rejects(run({...req,op:'select',tools:[]}),denied)
failed=true
await assert.rejects(run(req),/store/)
assert.ok(items.field.hiveCards.every(c=>c.status==='pending'))
failed=false
await run(req)
assert.ok(items.field.hiveCards.every(c=>c.status==='dismissed'))
await assert.rejects(run(req),denied)
await assert.rejects(run(decision()),denied)
assert.equal(commits,3)
console.log('PASS actual call identity, conversation, user turn, stale decision, duplicate copies, disk rollback')
await submit('three')
const accepted=decision()
paintAccess(items.field,bot.id,true,true)
items.field.hiveLimits={lead:['read']}
assert.deepEqual(items.field.hiveCards.map(c=>c.status),['dismissed','dismissed','connected'])
await assert.rejects(run(accepted),denied)
const prompt=existsSync(resolve(host,'upstream/page-kit/connected.mjs'))?
  (await import(file('upstream/page-kit/connected.mjs'))).mcpConnectedPrompt:name=>'MCP server '+name
let ran=0
rt.deliver=async payload=>{
  assert.equal(payload.toId,bot.id)
  assert.equal(payload.sessionId,session)
  assert.equal(payload.role,'connector')
  assert.ok(payload.text.includes('field'))
  assert.ok(payload.idempotencyKey.includes(accepted.card.id))
  assert.equal(payload.shouldEnqueue({status:'running'}),false)
  if(payload.shouldEnqueue({status:'idle'}))ran++
}
rt.live.set(session,{turn:{id:5}})
const resume=()=>resumeAccess(rt,items,accepted,prompt)
assert.equal(await resume(),false)
rt.live.set(session,{turn:undefined,texts:[]})
assert.equal(await resume(),true)
delete items.field.hiveLimits
paintAccess(items.field,bot.id,false,false)
assert.equal(await resume(),false)
assert.equal(ran,1)
assert.deepEqual(items.field.hiveCards.map(c=>c.status),['dismissed','dismissed','pending'])
paintAccess(items.field,bot.id,true,false)
assert.ok(items.field.hiveCards.every(c=>c.status==='connected'))
console.log('PASS connected vs dismissed, reopen after removal, busy chat skip, bound follow-up and no replay after revoke')
