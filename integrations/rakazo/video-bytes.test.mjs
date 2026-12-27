import {test} from 'node:test'
import assert from 'node:assert/strict'
import {attachmentBytes,clipBytes,isClip,maxClip} from './video-bytes.mjs'

const kind=m=>m==='video/mp4'?'video':'none'
test('chat video honours explicit MIME, extension fallback, and size',()=>{
  assert.ok(isClip({name:'demo',mediaType:'VIDEO/MP4; codecs=avc1'},kind))
  assert.ok(isClip({name:'demo.Mp4',mime:'application/octet-stream'},kind))
  assert.ok(!isClip({name:'demo.mp4',mimeType:'text/html'},kind))
  assert.ok(!isClip({name:'demo.mov'},kind))
  assert.ok(!isClip({name:'demo.mp4',bytes:maxClip+1},kind))
})
const a={size:4,data:Uint8Array.of(1,2),nextOffset:2,done:false}
const b={size:4,data:Uint8Array.of(3,4),nextOffset:4,done:true}
test('only complete bounded chunks in order can become a clip',async()=>{
  const read=parts=>clipBytes(parts,new AbortController().signal)
  assert.deepEqual(await read([a,b]),Uint8Array.of(1,2,3,4))
  for(const parts of [[],[a],[a,a],[b],[a,{...b,size:3}],[{...a,size:maxClip+1}],[a,{...b,done:false}]])
    await assert.rejects(read(parts))
})
test('zero-byte downloads need a complete empty response, never a video frame',async()=>{
  const empty={size:0,nextOffset:0,data:new Uint8Array(),done:true}
  const read=(body,allowEmpty=true)=>attachmentBytes([body],new AbortController().signal,{allowEmpty})
  assert.equal((await read(empty)).byteLength,0)
  await assert.rejects(read(empty,false))
  await assert.rejects(read({...empty,done:false}))
  await assert.rejects(read({...empty,nextOffset:1}))
})
test('leaving the chat aborts a late chunk and closes the iterator',async()=>{
  const c=new AbortController()
  let closed=false
  async function* chunks(){
    try{yield a;c.abort();yield b}finally{closed=true}
  }
  await assert.rejects(clipBytes(chunks(),c.signal),{name:'AbortError'})
  assert.ok(closed)
})
