// Explicit V check. Nothing is attached to a user team, desktop or provider.
import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'
import {launchDesk} from './desk-worker.mjs'
const workers=['a','b'].map(id=>launchDesk(randomUUID(),id,null,()=>{},true))
async function both(request){
  const results=await Promise.all(workers.map(w=>w.send(request(w))))
  for(const result of results)assert.equal(result.ok,true)
}
try{
  for(const result of await Promise.all(workers.map(w=>w.ready)))assert.equal(result.ready,true)
  const frames=await Promise.all(workers.map(w=>w.send({op:'frame'})))
  for(const image of frames)assert.ok(image.png?.startsWith('iVBORw0KGgo'))
  await both(w=>({op:'text',text:w.marker}))
  for(const key of ['ctrl+a','ctrl+c','End','ctrl+v'])await both(()=>({op:'key',key}))
  await both(()=>({op:'click',x:40,y:65}))
}finally{
  for(const w of workers)w.close()
}
for(const code of await Promise.all(workers.map(w=>w.exited)))assert.equal(code,0)
console.log('PASS two offline desktops')
