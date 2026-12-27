import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const kit = await import(pathToFileURL(resolve(process.argv[2], 'helper.mjs')))
assert.equal(kit.BOT_INSTRUCTIONS_MAX_LENGTH, 20000)
assert.equal(kit.BOT_DESCRIPTION_MAX_LENGTH, 4000)
assert.deepEqual(kit.botProfilePatch(' Rose ', 'Rose'), {})
assert.deepEqual(kit.botProfilePatch('Rose', ''), { description: '' })
const prefix = 'a'.repeat(3999)
assert.deepEqual(kit.botProfilePatch('Rose', prefix + '🧩'), { description: prefix })
assert.equal(kit.instructionUpdateDiff('First\nSecond', 'First\nThird'), '  First\n- Second\n+ Third')
assert.equal(kit.instructionUpdateDiff('[redacted]', '[redacted]'), '- [redacted]\n+ [redacted]')
console.log('PASS pinned upstream profile patches, surrogate boundary, limits, replacement and redacted line diff')
