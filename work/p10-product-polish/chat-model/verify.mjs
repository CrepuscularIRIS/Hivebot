import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const kit = await import(pathToFileURL(resolve(process.argv[2], 'helper.mjs')))
for (const value of [null, undefined, '', 'off', '0', 'true', '1', 'enabled']) {
  assert.equal(kit.normalizeComposerModelPicker(value), false)
}
for (const value of ['on', ' ON ', 'oN']) assert.equal(kit.normalizeComposerModelPicker(value), true)
console.log('PASS Rakazo composer model picker defaults off and requires explicit on')
