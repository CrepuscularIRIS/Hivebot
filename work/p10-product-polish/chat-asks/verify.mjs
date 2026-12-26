import { strict as assert } from 'node:assert'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { matchesCard, validChoice } from '../../../integrations/rakazo/ask-policy.mjs'

const { askSelection, toggleAskChoice } = await import(pathToFileURL(resolve(process.argv[2], 'ask-choices.mjs')))
const card = { id:'q2', options:[{label:'North'}, {label:'South'}] }
const many = {...card, multiSelect:true, allowCustom:true}
const one = {...card, allowCustom:true}
const picked = toggleAskChoice(['North'], 'South')
assert.deepEqual(picked, ['North','South'])
assert.deepEqual(toggleAskChoice(picked,'North'), ['South'])
assert.equal(askSelection(picked, '  '), undefined)
assert.equal(askSelection([], undefined), undefined)
assert.deepEqual(askSelection(picked,'  East  '),{selectedIds:picked,otherAnswer:'East'})
assert.deepEqual(askSelection([], '  东  '),{selectedIds:[],otherAnswer:'东'})
for (const id of [undefined, null, 1, '', 'q1', ['q2']]) assert.equal(matchesCard(card,id),false)
assert.ok(!matchesCard(undefined,'q2') && matchesCard(card,'q2'))
for (const bad of [null,{},false,[],{custom:2},{selected:'North'},{selected:['North','unknown']},
  {selected:['North','North']},{selected:['North',null]},{custom:'   '}]) assert.equal(validChoice(many,bad),false)
assert.equal(validChoice(card,{custom:'North'}),false)
assert.equal(validChoice(one,{selected:picked}),false)
assert.equal(validChoice(one,{selected:['South'],custom:'East'}),false)
assert.ok(validChoice(one,{custom:'East'}))
assert.ok(validChoice(card,{selected:['North'],custom:''}))
assert.ok(validChoice(many,{selected:picked,custom:' East '}))
console.log('PASS pinned Rakazo selection and toggle, empty other, mixed choices, wrong IDs, stale labels and disallowed text')
