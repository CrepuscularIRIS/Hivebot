// Real installed Rakazo helpers and Hivebot host over a synthetic history.
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const kit=createRequire(import.meta.url)(resolve(process.argv[2],'compiler.cjs'))
const {routines}=await import(process.argv[3]?pathToFileURL(resolve(process.argv[3],'routines.mjs')):'../../../integrations/rakazo/routines.mjs')
const events=[],records=[],expected=[]
const now=Date.UTC(2026,11,20,12)
for(let i=1;i<=27;i++){
  const at=now+i*86400000
  const messageId='m'+i,scheduledAt=new Date(at).toISOString()
  const batch=JSON.stringify([{schedule_id:'t1',reminder_prompt:'PRIVATE',occurrence_at:scheduledAt}])
  records.unshift({messageId,scheduledAt,targetSessionId:'s',deliveredAt:scheduledAt,prompt:'PRIVATE'})
  events.push({type:'turn/start',data:{turn:i},time:at+900000},
    {type:'user/message',data:{id:messageId,source:{kind:'schedule'},
      content:[{type:'text',text:'[SCHEDULE REMINDER BATCH]\nreminders_json: '+batch}]}},
    {type:'turn/end',time:at+965000,data:{turn:i,reason:{kind:'completed'}}})
  expected.unshift(messageId)
}
const calls=[]
const service={history:async({id,limit,before})=>{
  calls.push(limit)
  const start=before?records.findIndex(r=>r.messageId===before)+1:0
  if(id!=='t1'||(before&&!start))return {code:'missing'}
  const slice=records.slice(start,start+limit)
  return {records:slice,nextBefore:start+limit<records.length?slice.at(-1).messageId:undefined}
}}
const runtime={state:{},readSessionEvidence:async()=>({status:'ok',events}),
  displayItems:()=>events.filter(e=>e.type==='turn/end').map(e=>({kind:'bot',turn:e.data.turn,text:'PRIVATE'}))}
const handler=routines({kit,runtime,getService:()=>service,teamTask:async()=>({target:{kind:'session',sessionId:'s'}}),
  ownerOf:()=>true})
const history=before=>handler({action:'history',id:'t1',sessionId:'s',before},()=>{})
let before
const received=[]
for(const size of [5,20,2]){
  const page=await history(before)
  assert.equal(page.records.length,size)
  for(const r of page.records){
    assert.equal(r.state,'completed')
    assert.equal(r.duration,'1m 05s')
    assert.deepEqual(r.late,{unit:'minutes',count:15})
    assert.ok(!JSON.stringify(r).includes('PRIVATE'))
    received.push(r.messageId)
  }
  before=page.nextBefore
}
assert.equal(before,undefined)
assert.deepEqual(received,expected)
assert.deepEqual(calls,[5,20,20])
await assert.rejects(history('expired'))
console.log('PASS synthetic 27 receipts, 5 + 20 + 2, newest first, no duplicate, expired cursor rejected, duration and late threshold, no prompt or reply leak')
