import test from 'node:test'
import assert from 'node:assert/strict'
import {readPhoto} from './chat-products.mjs'

test('desktop photos use capped public HTTPS reader and reject non-image responses',async()=>{
  const url='https://photos.example.com/demo'
  const good={fetchSafeWebBytes:async(value,opts)=>{
    assert.equal(value,url)
    assert.deepEqual(opts.allowedPorts,[443])
    assert.ok(opts.maxBytes<=3*1024*1024)
    for(const address of ['http://photos.example.com','https://user@example.com'])
      assert.equal(opts.allowRedirect(new URL(address)),false)
    assert.ok(opts.allowRedirect(new URL(url)))
    return {status:200,contentType:'image/png; charset=binary',body:Uint8Array.of(1,2,3)}
  }}
  assert.deepEqual(await readPhoto(url,null,good),{image:'data:image/png;base64,AQID'})
  for(const [status,contentType] of [[200,'image/svg+xml'],[200,'text/html'],[404,'image/jpeg'],[200,null]])
    await assert.rejects(readPhoto(url,null,{fetchSafeWebBytes:async()=>({status,contentType})}),/photo/)
})
