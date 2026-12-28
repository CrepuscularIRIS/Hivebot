import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,writeFileSync,existsSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {inboxForLinks,parseLink} from './desktop-links.mjs'

const base='hivebot://team/app'
const space='e2bceff010212deb'
const chat=base+'/g/Launch-03?space='+space
const parse=x=>parseLink(x,'team')

test('local links have one unambiguous profile, space and destination',()=>{
  assert.equal(parse(base+'?space=main').kind,'home')
  assert.equal(parse(base+'/abc_123?space=main').kind,'bot')
  assert.equal(parse(base+'?space=main&settings=models').page,'models')
  assert.deepEqual(parse(chat),{kind:'room',space,id:'Launch-03',page:undefined})
  for(const value of [undefined,{},'https://example.org/app',base,base+'?space=../',
    chat+'#fragment',chat+'&space=main',chat+'&settings=usage',chat+'&send=1',
    chat+'\n',chat.replace('team','preview'),chat.replace('team','team@example.org'),
    base+'?space=main&settings=unknown',base+'?space=main&settings=constructor',
    ...['../x','..','/root','cmd/run','%2e%2e','bad id','bad\0id','a'.repeat(161)]
      .map(id=>base+'/'+id+'?space=main')])assert.equal(parse(value),null)
})

test('no overwrite or replay, expiry and matching space required',()=>{
  let time=5
  const inbox=inboxForLinks('team',()=>time)
  assert.equal(inbox.offer(chat,()=>false),false)
  assert.equal(inbox.peek(),null)
  assert.ok(inbox.offer(chat,()=>true))
  const first=inbox.peek()
  assert.equal(inbox.offer(base+'?space=main',()=>true),false)
  assert.equal(inbox.take('wrong',space),null)
  assert.equal(inbox.take(first.ticket,'main'),null)
  assert.equal(inbox.take(first.ticket,space).value,chat)
  assert.equal(inbox.take(first.ticket,space),null)
  assert.ok(inbox.offer(chat,()=>true))
  const second=inbox.peek()
  assert.notEqual(first.ticket,second.ticket)
  time+=120000
  assert.equal(inbox.take(second.ticket,space),null)
  assert.equal(inbox.peek(),null)
  assert.ok(inbox.offer('invalid',()=>true))
  assert.deepEqual(inbox.peek().target,{kind:'invalid'})
  assert.equal(inbox.take(inbox.peek().ticket).value,null)
})

test('cold-start handoff file consumed before recovery',t=>{
  const dir=mkdtempSync(join(tmpdir(),'hive-link-'))
  t.after(()=>rmSync(dir,{recursive:true}))
  const file=join(dir,'incoming')
  writeFileSync(file,chat)
  const inbox=inboxForLinks('team')
  inbox.initial(dir)
  assert.equal(inbox.peek().target.id,'Launch-03')
  assert.ok(!existsSync(file))
  const recovery=inboxForLinks('team')
  recovery.initial(dir)
  assert.equal(recovery.peek(),null)
})
