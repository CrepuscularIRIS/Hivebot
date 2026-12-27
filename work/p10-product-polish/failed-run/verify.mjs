import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
const { canRetryRun, runErrorOffersRetry, readSeenRunErrorIds, rememberSeenRunErrorId } =
  await import(pathToFileURL(resolve(process.argv[2], 'run-retry.mjs')))
const run={status:'failed',trigger:'user',userId:'member',retryable:true}
assert.equal(canRetryRun(run,'member'),true)
assert.equal(canRetryRun(run,'other'),false)
for(const patch of [{status:'running'},{status:'complete'},{trigger:'routine'},{trigger:'helper'},{retryable:false}])
  assert.equal(canRetryRun({...run,...patch},'member'),false)
assert.equal(runErrorOffersRetry({}),true)
for(const recovery of ['model','plan','signIn','connection']){
  assert.equal(runErrorOffersRetry({recovery}),false)
  assert.equal(runErrorOffersRetry({recovery,retryMayHelp:true}),true)
}
const values=new Map([['settings','keep']])
const storage={get length(){return values.size},key:i=>[...values.keys()][i],
  setItem:(key,v)=>values.set(key,v),getItem:key=>values.get(key)??null,removeItem:key=>values.delete(key)}
for(let i=0;i<115;i++)rememberSeenRunErrorId('run'+i,storage)
const ids=readSeenRunErrorIds(storage)
assert.equal(ids.size,100)
assert.ok(ids.has('run114') && !ids.has('run14'))
assert.equal(values.get('settings'),'keep')
const broken={get length(){throw Error('Unavailable')},getItem(){throw Error('Unavailable')}}
rememberSeenRunErrorId('run',broken)
assert.equal(readSeenRunErrorIds(broken).size,0)
console.log('PASS Rakazo canRetryRun, recovery vs retry, seen history 100 entries, unrelated preferences and unavailable storage')
