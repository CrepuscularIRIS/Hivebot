import test from 'node:test'
import assert from 'node:assert/strict'
import { nextEffort, registerModelControl, triggerModelControl } from './model-controls.mjs'

test('Thinking cycle follows native stop order, clears at default and skips unsupported models', () => {
  const stops = ['low', 'medium', 'high'].map(effort => ({ effort }))
  assert.equal(nextEffort([], null), undefined)
  assert.equal(nextEffort(stops.slice(0, 1), 'low'), undefined)
  assert.equal(nextEffort(stops, undefined, 'medium'), 'high')
  assert.equal(nextEffort(stops, 'old', 'medium'), 'high')
  assert.equal(nextEffort(stops, 'low', 'medium'), null)
  assert.equal(nextEffort(stops, 'high', 'medium'), 'low')
  assert.equal(nextEffort([{}, ...stops], 'high'), null)
  assert.equal(nextEffort([{}, ...stops], null), 'low')
})

test('Only the mounted chat receives a model command, with no fallback on unmount', () => {
  const calls = []
  const end = registerModelControl('one', () => assert.fail('stale'))
  const stop = registerModelControl('one', action => calls.push(action))
  end()
  triggerModelControl('two', 'hive-model')
  triggerModelControl('one', 'hive-thinking')
  stop()
  triggerModelControl('one', 'hive-model')
  assert.deepEqual(calls, ['hive-thinking'])
})
