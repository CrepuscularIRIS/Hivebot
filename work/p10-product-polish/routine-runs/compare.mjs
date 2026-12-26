// Exercise only the four pinned Rakazo functions shipped in the desktop bundle.
import {execFileSync} from 'node:child_process'
import {stripTypeScriptTypes} from 'node:module'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
const git=(...args)=>execFileSync('git',['-C',resolve(process.argv[2]),...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
const tests=git('show','HEAD:packages/core/src/routines/routine-runs.test.ts')
const kit=createRequire(import.meta.url)(resolve(process.argv[3],'compiler.cjs'))
const expect=actual=>({
  toBeNull:()=>assert.equal(actual,null),
  toEqual:expected=>assert.deepEqual(actual,expected),
  toBe:expected=>assert.equal(actual,expected)
})
let passed=0
function it(name,fn){
  if(name.startsWith('joins pages'))return
  fn()
  passed++
  console.log('PASS',name)
}
it.each=cases=>(name,fn)=>cases.forEach(([ms,want])=>it('format '+ms+'ms as '+want,()=>fn(ms,want)))
const describe=(name,fn)=>{if(name!=='formatRoutineRunAt')fn()}
const methods=['formatCompactDuration','routineRunLateness','routineRunAt','routineHistoryPage']
Function(...methods,'describe','it','expect',stripTypeScriptTypes(tests.slice(tests.indexOf('const run:'))))(
  ...methods.map(k=>kit[k]),describe,it,expect)
assert.equal(passed,14)
console.log('PASS 14 original cases from ed5775f, four helpers. Excludes web date rendering and page merging.')
