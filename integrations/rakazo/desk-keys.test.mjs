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

import {pointChord, readPointShortcut, savePointShortcut} from './desk-keys.mjs'
test('Point & ask defaults off, rejects unknown settings and handles unavailable storage', () => {
  const data = new Map()
  const store = {getItem:k=>data.get(k), setItem:(k,v)=>data.set(k,v), removeItem:k=>data.delete(k)}
  assert.equal(readPointShortcut(store), 'off')
  assert.ok(savePointShortcut('Alt+J', store))
  assert.equal(readPointShortcut(store), 'Alt+J')
  assert.equal(savePointShortcut('Alt+Meta+S', store), false)
  data.set([...data.keys()][0], 'Alt+Meta+S')
  assert.equal(readPointShortcut(store), 'off')
  assert.ok(savePointShortcut('off', store))
  assert.equal(data.size, 0)
  assert.equal(savePointShortcut('Alt+P', {}), false)
  assert.equal(readPointShortcut({}), 'off')
})
test('Point & ask requires the chosen chord, leaving editors, AltGr, IME and OS shortcuts alone', () => {
  const event = {key:'p',altKey:true}
  assert.ok(pointChord(event,'Alt+P'))
  for(const value of ['off','Alt+J','Ctrl+P',undefined])assert.ok(!pointChord(event,value))
  for(const extra of [{defaultPrevented:true},{keyCode:229},{isComposing:true},{ctrlKey:true},
      {shiftKey:true},{metaKey:true},{altKey:false},{getModifierState:key=>key==='AltGraph'},
      {target:{isContentEditable:true}},{target:{closest:()=>true}}])
    assert.ok(!pointChord({...event,...extra},'Alt+P'))
})
