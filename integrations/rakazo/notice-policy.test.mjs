import test from 'node:test'
import assert from 'node:assert/strict'
import { noticeQueue } from './notice-policy.mjs'

const row = { id: 'lead', sessionId: 'lead-part-2', pending: true }
const prefs = { enabled: true, muted: {} }
const question = () => ({ sessionId: row.id, kind: 'question' })

function fixture() {
  const pending = [], dismissals = []
  let items = []
  const queue = noticeQueue({
    notify: () => new Promise(resolve => pending.push(resolve)),
    dismiss: id => dismissals.push(id),
    render: list => { items = list },
  })
  return { queue, pending, dismissals, visible: () => items }
}

test('a late OS failure, stale timeout or stale click cannot drop a newer decision', async () => {
  const { queue, pending, dismissals, visible } = fixture()
  const first = question(), second = question()
  const late = queue.show(first, false)
  await queue.show(second, true)
  pending[0](false)
  await late
  assert.equal(visible().length, 1)
  assert.equal(visible()[0], second)
  assert.equal(queue.drop(first), false)
  assert.equal(queue.drop(second), true)
  assert.equal(queue.drop(second), false)
  assert.deepEqual(visible(), [])
  assert.deepEqual(dismissals, ['lead', 'lead'])
})

test('returning to the viewed session dismisses only its alert, even across a part change', async () => {
  const { queue, pending, dismissals, visible } = fixture()
  const other = { ...row, id: 'other', sessionId: 'other-part-4' }
  queue.reconcile([row, other], prefs, () => false, row.sessionId, false)
  const late = queue.show(question(), false)
  await queue.show({ ...question(), sessionId: other.id }, true)
  queue.focus()
  pending[0](false)
  await late
  assert.deepEqual(dismissals, [row.id])
  assert.deepEqual(visible().map(n => n.sessionId), [other.id])
})

test('mute, dismiss and unmount suppress a delayed in-app fallback', async () => {
  for (const reason of ['mute', 'dismiss', 'unmount']) {
    const { queue, pending, visible } = fixture()
    const item = question()
    const late = queue.show(item, false)
    if (reason === 'mute') queue.reconcile([row], { ...prefs, muted: { lead: true } }, () => false, null, false)
    if (reason === 'dismiss') queue.drop(item)
    if (reason === 'unmount') queue.clear()
    pending[0](false)
    await late
    assert.deepEqual(visible(), [], reason)
  }
})

test('expired overflow banners have no click target and native notices are never mirrored', async () => {
  const { queue, pending, visible } = fixture()
  const first = question()
  await queue.show(first, true)
  for (let i = 0; i < 3; i++) await queue.show({ sessionId: 'bot' + i, kind: 'reply' }, true)
  assert.equal(queue.drop(first), false)
  const native = queue.show({ sessionId: 'os', kind: 'reply' }, false)
  pending[0](true)
  await native
  assert.deepEqual(visible().map(n => n.sessionId), ['bot0', 'bot1', 'bot2'])
})
