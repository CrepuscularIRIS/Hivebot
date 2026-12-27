// Execute the pinned upstream transaction logic with an in-memory message table.
// Scope: visible text in one thread. Prisma locking and visibility checks are doubles.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {stripTypeScriptTypes} from 'node:module'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {update} from '../../../integrations/rakazo/message-pins.mjs'

const ref=resolve(process.argv[2])
const git=(...args)=>execFileSync('git',['-C',ref,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
const src=readFileSync(resolve(ref,'apps/api/src/threads/thread-pins.ts'),'utf8')
const start=src.indexOf('const maxPins')
assert.ok(start>0)
const harness = `
const MessageRole={safeParse:data=>({success:true,data})}
const MessageBlock={array:()=>MessageRole}
const readMessageBlocks=row=>({...row,intact:true})
const messageReplyPreview=blocks=>blocks[0]
const withoutPeerRunMessages=(_,rows)=>rows
const canPinMessage=()=>true
const ClientError=Error, THREAD_LOCK_TRANSACTION_OPTIONS={}
let tick=0
class Date { valueOf(){return this.time} constructor(){this.time=Math.floor(++tick/2)} }
`
const mod=await import('data:text/javascript;base64,'+Buffer.from(harness+stripTypeScriptTypes(src.slice(start))).toString('base64'))
const rows=Array.from({length:21},(_,i)=>({id:'event:'+(i+1),seq:i+1,role:'user',blocks:[{kind:'text',text:'same'}]}))
const db={
  $transaction: fn=>fn(db),
  $queryRaw: async()=>{},
  message:{
    findFirst:({where})=>rows.find(r=>r.id===where.id),
    findMany:({orderBy,take})=>{
      assert.deepEqual(orderBy,[{pinnedAt:'desc'},{seq:'desc'}])
      return rows.filter(r=>r.pinnedAt).sort((a,b)=>b.pinnedAt-a.pinnedAt || b.seq-a.seq).slice(0,take)
    },
    updateMany:({where,data})=>{
      const selected=rows.filter(r=>r.id===where.id)
      selected.forEach(r=>Object.assign(r,data))
      return {count:selected.length}
    },
  },
}
let pins=[], count=0, time=0
async function apply(n,pinned=true) {
  const messageId='event:'+n
  const existing=pins.some(p=>p.messageId===messageId)
  const full=pinned && !existing && pins.length===20
  const change=()=>mod.setMessagePin(db,'thread',messageId,pinned)
  const actual=()=>update(pins,{role:'prompt',sessionId:'thread',messageId,pinned},Math.floor(time/2))
  if(full) {
    await assert.rejects(change(),/CONFLICT/)
    assert.throws(actual,/Unpin/)
  } else {
    await change()
    if(pinned && !existing) time++
    pins=actual()
  }
  assert.deepEqual(pins.map(p=>p.messageId),(await mod.listMessagePins(db,'thread')).map(p=>p.messageId))
  count++
}
for(let i=1;i<=20;i++) await apply(i)
await apply(1)
await apply(21)
await apply(2,false)
await apply(2,false)
await apply(21)
await apply(1,false)
await apply(1)
console.log('PASS',count,'visible-text operations vs Rakazo setMessagePin/listMessagePins (transaction double), order incl ties, duplicate, overflow, unpin, repeat, repin')
