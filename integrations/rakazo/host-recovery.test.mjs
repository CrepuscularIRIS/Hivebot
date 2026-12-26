import assert from 'node:assert/strict'
import test from 'node:test'
import { hostRecovery } from './host-recovery.mjs'

const exit = { hiveHostExit: true }
const ready = { hostReady: true, mainReady: true, revealed: true, quitting: false, busy: false }

test('startup, stopped, configuration errors and manual operations keep native failure flow', () => {
  const attempt = hostRecovery(() => 0)
  for (const e of [null, new Error('The DSH Host stopped'), { hiveHostExit: false }]) {
    assert.equal(attempt(e, ready), false)
  }
  for (const key of Object.keys(ready)) {
    assert.equal(attempt(exit, { ...ready, [key]: !ready[key] }), false, key)
  }
  assert.equal(attempt(exit, ready), true)
})

test('one restart per minute even after a manual retry, independently per app', () => {
  let clock = 20
  const attempt = hostRecovery(() => clock)
  assert.equal(attempt(exit, ready), true)
  assert.equal(attempt(exit, ready), false)
  assert.equal(hostRecovery(() => clock)(exit, ready), true)
  clock += 59_999
  assert.equal(attempt(exit, ready), false)
  clock++
  assert.equal(attempt(exit, ready), true)
  assert.equal(attempt(exit, ready), false)
})
