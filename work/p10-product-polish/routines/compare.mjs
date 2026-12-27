// Run upstream test bodies against the installed bundle without bringing in Vitest.
import assert from 'node:assert/strict'
import {stripTypeScriptTypes} from 'node:module'
import {createRequire} from 'node:module'
import {execFileSync} from 'node:child_process'
import {resolve} from 'node:path'
const repo=resolve(process.argv[2])
const git=(...args)=>execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
const tests=git('show','HEAD:packages/core/src/calendar/occurrences.test.ts')
const {calendarOccurrences}=createRequire(import.meta.url)(resolve(process.argv[3],'compiler.cjs'))
let count=0
const expect=actual=>({
  toEqual:expected=>assert.deepEqual(actual,expected),
  toBe:expected=>assert.equal(actual,expected),
  toHaveLength:n=>assert.equal(actual.length,n)
})
const it=(name,fn)=>{fn();console.log('PASS upstream helper',name);count++}
Function('calendarOccurrences','it','describe','expect',stripTypeScriptTypes(tests.slice(tests.indexOf('const base ='))))(
  calendarOccurrences,it,(_,fn)=>fn(),expect)
assert.equal(count,6)
console.log('Scope: pinned Rakazo date helper, not the final DSH calendar or any remote credentials')
