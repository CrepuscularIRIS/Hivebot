import test from 'node:test'
import assert from 'node:assert/strict'
import { suppressed, retainNotice } from './notice-policy.mjs'
import { releaseChecker } from './release-check.mjs'

const prefs = {enabled:true, muted:{}}
const row = {id:'build',sessionId:'work',unread:true}
const ask = {...row, pending:true}

test('snooze delays ordinary messages but a pending decision still counts', () => {
  assert.equal(suppressed(row,prefs,true),true)
  assert.equal(suppressed(ask,prefs,true),false)
  assert.equal(retainNotice(ask,'question',prefs,true,'other',true),true)
  assert.equal(retainNotice(ask,'reply',prefs,false,'other',true),false)
})
test('mute and global opt-out withdraw even urgent banners', () => {
  assert.equal(retainNotice(ask,'question',{...prefs,muted:{build:true}},false),false)
  assert.equal(retainNotice(ask,'question',{...prefs,enabled:false},false),false)
})
test('withdraw on read, resolution, removal, or foreground viewing of this session', () => {
  assert.equal(retainNotice({...row,unread:false},'reply',prefs,false),false)
  assert.equal(retainNotice(row,'question',prefs,false),false)
  assert.equal(retainNotice(undefined,'reply',prefs,false),false)
  assert.equal(retainNotice(row,'reply',prefs,false,'work',true),false)
  assert.equal(retainNotice(row,'reply',prefs,false,'work',false),true)
})
test('one fixed public feed, bounded revision, no redirects, no credentials, shared check and expiry',async () => {
  let calls=0, now=1
  const check=releaseChecker(async (url,opts) => {
    assert.equal(url,'https://raw.githubusercontent.com/CrepuscularIRIS/Hivebot/main/integrations/rakazo/local-release.json')
    assert.equal(opts.credentials,'omit')
    assert.equal(opts.redirect,'error')
    assert.ok(opts.signal)
    calls++
    return Response.json({channel:'hivebot-local',revision:3+calls,href:'ignored'})
  },()=>now)
  assert.deepEqual(await Promise.all([check(),check()]),[4,4])
  assert.equal(await check(),4)
  now+=60001
  assert.equal(await check(),5)
  assert.equal(calls,2)
})
test('timeout, wrong feed, oversized metadata and invalid revision fail closed; retry works',async () => {
  const attempts=[()=>{throw new Error('offline')},()=>new Response('',{status:404}),
    ()=>new Response(' '.repeat(1025)+'{"channel":"hivebot-local","revision":9}'),
    ()=>new Response('bad'),()=>Response.json({channel:'other',revision:3}),
    ...[-1,0,'99',1.1,Number.MAX_VALUE,4].map(revision=>()=>Response.json({channel:'hivebot-local',revision}))]
  const check=releaseChecker(async()=>attempts.shift()())
  while(attempts.length>1)assert.equal(await check(),null)
  assert.equal(await check(),4)
})
