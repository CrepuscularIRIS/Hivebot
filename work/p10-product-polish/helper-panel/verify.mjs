import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const kit=await import(pathToFileURL(resolve(process.argv[2],'helper.mjs')))
for(const value of [null,undefined,'','off','no','1','true']){
  assert.equal(kit.normalizeToolActivityEnabled(value),false)
}
for(const value of ['on',' ON ','oN'])assert.equal(kit.normalizeToolActivityEnabled(value),true)
console.log('PASS pinned Rakazo activity preference: off unless explicitly on')
