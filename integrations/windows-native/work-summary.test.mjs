import test from 'node:test'
import assert from 'node:assert/strict'
import {summarize} from './work-summary.mjs'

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

import {delegationMark} from './work-summary.mjs'
test('maps real delegation states to supported native expressions',()=>{
  assert.deepEqual(['done','running','queued','waiting','failed','needs_verification','paused','stopped'].map(delegationMark),
    ['done','working','waiting','waiting','failed','alert','alert','idle'])
})
