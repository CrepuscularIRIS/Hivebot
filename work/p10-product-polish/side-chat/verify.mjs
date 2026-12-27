// Run against the assembled application so the same Host imports and event validation are used.
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const host=resolve(process.argv[2],'resources/app/node_modules/ds-bot/src/host')
const {startAtMessage}=await import(pathToFileURL(resolve(host,'side-origin.mjs')))
const bot={id:'lead'}
let session='part-1',group=false,readOnly=false,reads=0,commits=0,created=0
const rt={
  botOf:id=>id===bot.id?bot:null,chatOf:()=>session,readOnly:()=>readOnly,
  roomOf:()=>group?{}:undefined,
  readSessionEvidence:async id=>{
    reads++
    assert.equal(id,'part-1')
    return {status:'ok',events:[{seq:42,type:'assistant/message',data:{content:'PRIVATE_MARKER'}}]}
  }
}
const list=[]
const newChat=()=>({id:'side-'+(++created),entries:[]})
const base={sessionId:session,messageId:'event:42',role:'response',nonce:randomUUID()}
const run=(patch={},save=async()=>commits++)=>startAtMessage(rt,'lead',list,{...base,...patch},newChat,save)
for(const changes of [{nonce:'bad'},{sessionId:'other'},{messageId:'line:42'},{messageId:'event:-1'}]){
  await assert.rejects(run(changes))
}
readOnly=true
await assert.rejects(run())
readOnly=false
group=true
await assert.rejects(run())
group=false
bot.hidden=true
await assert.rejects(run())
delete bot.hidden
assert.equal(reads,0)
await assert.rejects(run({role:'prompt'}))
await assert.rejects(run({messageId:'event:44'}))
const changing=run()
session='part-2'
await assert.rejects(changing)
session='part-1'
assert.equal(created,0)
console.log('PASS refuses foreign, hidden, group, read-only, malformed, missing, role mismatch and part changes')

let release
const gate=new Promise(done=>{release=done})
const first=run({text:'PRIVATE_MARKER'},async()=>{commits++;await gate})
await new Promise(done=>setImmediate(done))
let resolved=false
const twin=run().then(result=>{resolved=true;return result})
await assert.rejects(run({role:'prompt'}))
await new Promise(done=>setImmediate(done))
assert.equal(resolved,false)
release()
const value=await first
assert.deepEqual(value,await twin)
assert.deepEqual(value,await run())
assert.equal(created,1)
assert.equal(commits,1)
assert.equal(list.length,1)
assert.deepEqual(list[0].hiveOrigin,base)
assert.ok(!JSON.stringify(list).includes('PRIVATE_MARKER'))
console.log('PASS concurrent duplicate waits for same write, nonce bound to one message, no source text copied')

const retry={nonce:randomUUID()}
const error=async()=>{throw Error('disk full')}
const denied=await Promise.allSettled([run(retry,error),run(retry,error)])
assert.deepEqual(denied.map(it=>it.reason?.message),['disk full','disk full'])
assert.equal(list.length,1)
assert.notEqual((await run(retry)).chatId,value.chatId)
assert.equal(list.length,2)
console.log('PASS write failure rejects both waiters and leaves a clean retry, second chat has its own ID')
