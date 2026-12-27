import assert from 'node:assert/strict'
import test from 'node:test'
import { roomTrigger, rankMembers } from './group-picker.mjs'

const bots = ['小禾二号','小禾','Éva Dev','Dev Éva','Xeva'].map(name => ({name}))
const at = (text, caret = text.length, native = null) => roomTrigger(native, text, caret, bots, () => [])

test('in-sentence completion only follows CJK and leaves addresses alone', () => {
  for (const prefix of ['请','す','ー','봄','𠀀']) {
    const picked=at(prefix+'@小')
    assert.deepEqual(picked,{start:prefix.length,end:prefix.length+2,query:'小',kind:'mention',membersOnly:true})
  }
  for (const text of ['a@foo','name@example.com','请@a/b','请@a b','请@a@b','请@小，']) assert.equal(at(text),null)
  assert.equal(roomTrigger(null,'请@小',3,bots,()=>[{start:0,end:3}]),null)
})

test('a mid-sentence selection preserves the suffix including non-BMP text', () => {
  for (const [draft,pos,end] of [['请@小禾确认',3,4],['请@小禾二号确认',3,6],['请@小𠀀',3,3],['请@Xe确认',4,4]]) {
    assert.equal(at(draft,pos).end,end)
  }
  const native={kind:'mention',start:0,end:5,query:'小'}
  assert.equal(at('@小禾确认',2,native).end,3)
})

test('native file, quoted path and command triggers stay native', () => {
  for (const [text,trigger] of [['@src/a',{kind:'mention'}],['@"请@小',{kind:'mention',quoted:true}],['/run',{kind:'command'}]]) {
    assert.equal(at(text,text.length,trigger),trigger)
  }
})

test('stable prefix scoring and accent folding never rename, reorder or drop the source roster', () => {
  const pick = query => rankMembers(bots, query).map(bot=>bot.name)
  assert.deepEqual(pick('小'),['小禾二号','小禾'])
  assert.deepEqual(pick('eva'),['Éva Dev','Dev Éva','Xeva'])
  assert.deepEqual(pick('de ev'),['Éva Dev','Dev Éva'])
  assert.deepEqual(pick('禾'),['小禾二号','小禾'])
  assert.deepEqual(pick(''),['小禾二号','小禾','Éva Dev','Dev Éva','Xeva'])
})
