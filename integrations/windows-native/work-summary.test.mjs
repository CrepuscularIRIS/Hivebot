import test from 'node:test'
import assert from 'node:assert/strict'
import {summarize,delegationMark,withMembers} from './work-summary.mjs'

test('completed does not imply a public result',()=>{
  const visible={status:'done',resultSeq:17}
  const {counts,results}=summarize([
    {status:'done'},{status:'done',resultSeq:'9'},{status:'done',resultSeq:-1},visible,
    {status:'failed',resultSeq:22},{status:'paused'},{status:'needs_verification'},
    {status:'stopped'}, {status:'waiting'}, {status:'queued'}, {status:'running'}, {status:'stopping'}
  ])
  assert.deepEqual(counts,{done:4,active:4,attention:3,stopped:1})
  assert.deepEqual(results,[visible])
})
test('retains the host order, hides unknown status from completions and forgets retired results',()=>{
  const entries=[{status:'done',resultSeq:45},{status:'other'},{status:'done',resultSeq:13}]
  const result=summarize(entries)
  assert.deepEqual(result.results.map(x=>x.resultSeq),[45,13])
  assert.equal(result.counts.attention,1)
  assert.equal(summarize([]).results.length,0)
})

test('maps real delegation states to supported native expressions',()=>{
  assert.deepEqual(['done','running','queued','waiting','failed','needs_verification','paused','stopped'].map(delegationMark),
    ['done','working','waiting','waiting','failed','alert','alert','idle'])
})
test('picker labels only assigned nonprivate members and keeps identical model IDs on separate providers apart',()=>{
  const models=[{ref:'go/ds'},{ref:'other/ds'}]
  const bots=[{name:'Lead',model:'go/ds'},{name:'Verify',model:'go/ds'},{name:'Scout',model:'other/ds'},
    {name:'Secret',model:'go/ds',private:true},{name:'Retired',model:'go/ds',hiveArchive:true},
    {name:'Unassigned',appliedModel:'go/ds'}]
  assert.deepEqual(withMembers(models,bots).map(m=>m.hiveMembers),['Lead · Verify','Scout'])
  assert.equal(models[0].hiveMembers,undefined)
})
