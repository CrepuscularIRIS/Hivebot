import test from 'node:test'
import assert from 'node:assert/strict'
import { filteredUsage, usageOptions, routeLabel } from './usage-routes.mjs'

const source = {
  owners: [{key:'lead'}, {key:'other'}],
  models: [{key:'team-m4/M4',provider:'team-m4',providerName:'MiniMax'}, {key:'opencode-go/M4',provider:'opencode-go'}],
  rows: [['2026-12-26 03',0,0],['2026-12-27 03',0,1],['2026-12-27 04',1,0]],
}
const narrow = (who='',model='',data=source) => filteredUsage(data,who,model,1,2)
test('intersect stable owner and model identities, including zero indexes',()=>{
  assert.equal(narrow(),source)
  assert.deepEqual(narrow('lead','team-m4/M4').rows,[source.rows[0]])
  assert.deepEqual(narrow('lead','opencode-go/M4').rows,[source.rows[1]])
  assert.deepEqual(narrow('lead').rows,source.rows.slice(0,2))
  assert.equal(narrow('','team-m4/M4').rows.length,2)
  assert.equal(narrow('other','opencode-go/M4').rows.length,0)
  assert.equal(source.rows.length,3)
})
test('an absent selection never silently widens to the entire ledger',()=>{
  assert.equal(narrow('missing').rows.length,0)
  assert.equal(narrow('','deleted').rows.length,0)
  assert.equal(narrow('','',null),null)
  const after={...source,models:[...source.models].reverse()}
  assert.deepEqual(narrow('lead','team-m4/M4',after).rows,[source.rows[1]])
  const options=usageOptions(after.owners,['Build','Build'],'All','missing','Removed')
  assert.notEqual(options[1].label,options[2].label)
  assert.equal(options.at(-1).disabled,true)
})
test('provider label comes from ledger and catalog, not a brand guessed from model',()=>{
  assert.equal(routeLabel(source.models[0]),'MiniMax · team-m4')
  assert.equal(routeLabel(source.models[1]),'opencode-go')
  assert.equal(routeLabel({model:'DeepSeek',providerName:'Go',provider:'Go'}),'Go')
  assert.equal(routeLabel({model:'DeepSeek'}),'')
})
