// Explicit V check. Only fresh throwaway guests. No DSH account, model or user desktop.
import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'
import {desktopPool} from './desk-pool.mjs'
import {launchDesk} from './desk-worker.mjs'

const ids=[randomUUID(),randomUUID()]
const workers=new Map()
const pool=desktopPool({
  home:randomUUID(),botOf:id=>ids.includes(id)?{id}:null,
  readOnly:()=>undefined,hiveDeskEpoch:()=>'probe',hiveClearAccess:()=>false
},(home,id,group,close)=>{
  const worker=launchDesk(home,id,group,close,true)
  workers.set(id,worker)
  return worker
})
const ui=(botId,op,extra={})=>pool.desktop({op,botId,...extra})
const both=fn=>Promise.all(ids.map(fn))
const tool=(botId,op,extra={})=>pool.tool({op,...extra},{agent:{id:botId}},
  ()=>({botId,groupId:null}),async image=>{
    assert.ok(image.data.length>1500 && image.mediaType==='image/png')
    return {owner:botId}
  })
async function requests(op){
  const {requests}=await pool.desktop({op:'inbox'})
  assert.equal(requests.length,2)
  return ids.map(id=>{
    const r=requests.find(r=>r.botId===id)
    assert.equal(r.op,op)
    return {seat:r.seat,requestId:r.id,approve:true}
  })
}
try{
  const seats=await both(botId=>ui(botId,'start'))
  for(const s of seats)assert.equal(s.ready,true)
  const frames=both(botId=>tool(botId,'frame'))
  const pending=await requests('frame')
  assert.equal((await ui(ids[0],'answer',{...pending[0],requestId:pending[1].requestId})).error,'expired')
  await both(async (botId,i)=>{
    const view=await ui(botId,'review',pending[i])
    assert.ok(view.png.startsWith('iVBORw0KGgo'))
    assert.equal(view.waiting.id,pending[i].requestId)
    await ui(botId,'answer',pending[i])
  })
  assert.deepEqual((await frames).map(x=>x.attachment.owner),ids)
  const inputs=both(botId=>tool(botId,'text',{text:workers.get(botId).marker}))
  const approvals=await requests('text')
  await both((botId,i)=>ui(botId,'answer',approvals[i]))
  for(const result of await inputs)assert.match(result,/Input delivered/)
  assert.equal((await pool.desktop({op:'inbox'})).requests.length,0)
  console.log('PASS independent desktop approvals')
  await both(async (botId,i)=>{
    const use=(op,extra)=>ui(botId,op,{seat:seats[i].seat,...extra})
    assert.ok((await use('take')).held)
    for(const key of ['ctrl+a','ctrl+c','End','ctrl+v'])assert.ok((await use('key',{key})).ok)
    assert.ok((await use('click',{x:40,y:65})).ok)
    // Wait for the guest to paint after saving before the verification on exit.
    assert.ok((await use('frame')).png)
  })
}finally{
  pool.dispose()
}
for(const code of await both(id=>workers.get(id).exited))assert.equal(code,0)
console.log('PASS two offline desktops')
