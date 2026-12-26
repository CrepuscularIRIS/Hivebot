import assert from 'node:assert/strict'
import test from 'node:test'
import { deskKey } from './desk-keys.mjs'

const active = { manual: true, focused: true, point: false }
test('move in the guest only while held and focused', () => {
  for (const [event, key] of [[{ key: 'Tab' }, 'Tab'], [{ key: 'Tab', shiftKey: true }, 'shift+Tab'],
    [{ key: 'Escape' }, 'Escape'], [{ key: 'n', ctrlKey: true }, 'ctrl+n'], [{ key: 'S', ctrlKey: true }, 'ctrl+s']]) {
    assert.equal(deskKey(event, active), key)
    for (const extra of [{ manual: false }, { focused: false }])
      assert.equal(deskKey(event, { ...active, ...extra }), undefined)
    for (const extra of [{ isComposing: true }, { keyCode: 229 }, { altKey: true }, { metaKey: true }, { defaultPrevented: true }])
      assert.equal(deskKey({ ...event, ...extra }, active), undefined)
  }
})
test('explicit exit, annotation dismissal, and reserved shortcuts stay with host', () => {
  assert.equal(deskKey({key: 'Escape', shiftKey: true}, { ...active, focused: false }), 'release')
  assert.equal(deskKey({key: 'Escape'}, { ...active, point: true }), 'cancel')
  assert.equal(deskKey({key: 'Tab'}, { ...active, point: true }), undefined)
  for (const key of ['Escape', 'Tab', 'w', 'k', 'v'])
    assert.equal(deskKey({key, ctrlKey: true}, active), undefined)
})
