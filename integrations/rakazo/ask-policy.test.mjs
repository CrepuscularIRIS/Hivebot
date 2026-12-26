import test from 'node:test'
import { strict as assert } from 'node:assert'
import { matchesCard, validChoice } from './ask-policy.mjs'

const card = { id: 'next', options: [{label:'North'}, {label:'South'}] }
test('a late dismiss does not close a new question or view', () => {
  for (const id of [undefined, null, 1, '', 'previous', ['next']]) assert.equal(matchesCard(card,id),false)
  assert.equal(matchesCard(undefined,'next'),false)
  assert.equal(matchesCard(card,'next'),true)
})
test('a single-choice answer must be offered and cannot mix a selection with text', () => {
  for (const answer of [undefined, [], {}, {selected:'North'}, {selected:['North','South']},
    {selected:['East']}, {custom:'North'}, {selected:['North'],custom:'East'}]) {
    assert.equal(validChoice(card,answer),false)
  }
  assert.ok(validChoice(card,{selected:['North'],custom:''}))
  const other = {...card,allowCustom:true}
  assert.ok(validChoice(other,{custom:' East '}))
  assert.equal(validChoice(other,{selected:['South'],custom:'East'}),false)
})
test('multi-select refuses the whole stale submission and duplicate or unknown rows', () => {
  const multi = {...card,multiSelect:true}
  for (const selected of [['North','unknown'],['North','North'],['South',null],['constructor'],['North','South','North']]) {
    assert.equal(validChoice(multi,{selected}),false)
  }
  const selected = ['South','North']
  assert.ok(validChoice(multi,{selected}))
  assert.equal(validChoice(multi,{selected,custom:'East'}),false)
  assert.ok(validChoice({...multi,allowCustom:true},{selected,custom:'East'}))
})
