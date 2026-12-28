import test from 'node:test'
import assert from 'node:assert/strict'
import {recipientList} from './mail-addresses.mjs'

test('a quoted display name with escaped quotes and a comma stays one address',()=>{
  const raw=String.raw`"Group \"Spring, Fall\"" <Team@EXAMPLE.test>, 测试 <hello@desk.test>`
  assert.deepEqual(recipientList(raw,'other@one.test audit@two.test'),{
    to:['Team@example.test','hello@desk.test'],cc:['other@one.test','audit@two.test']})
})

test('multi-value fields and the combined limit include carbon copies',()=>{
  const group=Array.from({length:9},(_,i)=>'user'+i+'@mail.test')
  assert.deepEqual(recipientList(group.join('；'),'copy@desk.test'),{to:group,cc:['copy@desk.test']})
  assert.deepEqual(recipientList(group.join(' '),'copy@desk.test，second@desk.test'),{error:'limit'})
  assert.deepEqual(recipientList('Person <one@mail.test>','one@MAIL.test'),{error:'duplicate'})
})

test('reject ambiguous, hidden and malformed destinations without dropping any address',()=>{
  for(const item of ['a@desk.test <b@desk.test>','ok@desk.test,missing','<b@desk.test> suffix',
    'A <one@test.test> B <two@test.test>','"bad <c@d.test>', 'Name <typo@bad..test>',
    'a@b.test\r\nCc: b@c.test','a@b.test\u202e','\u200brecipient@abc.test','a@-bad.test',
    'too..many@dots.test','x'.repeat(3300)+'@example.test']){
    assert.deepEqual(recipientList(item,''),{error:'address'})
    assert.deepEqual(recipientList('ok@example.test',item),{error:'address'})
  }
  assert.deepEqual(recipientList('','only@copy.test'),{error:'address'})
})
