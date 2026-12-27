import {test} from 'node:test'
import assert from 'node:assert/strict'
import {bindHoverGaze} from './hover-gaze.mjs'

function fixture() {
  const zone = new EventTarget(), win = new EventTarget(), attrs = new Set()
  const node = {setAttribute: k=>attrs.add(k),removeAttribute:k=>attrs.delete(k),hasAttribute:k=>attrs.has(k)}
  const history=[], pending=[]
  // Only the common proxy API is available before the 3D engine loads.
  const mark = {act:fn=>pending.push(fn),update:({follow})=>history.push(follow)}
  const dispose = bindHoverGaze(mark,node,zone,win)
  return {zone, win, history, dispose, load:(follows=true)=>pending.splice(0).forEach(fn=>fn({follows})),
    enter:(pointerType='mouse',buttons=0)=>zone.dispatchEvent(Object.assign(new Event('pointerenter'),{pointerType,buttons}))}
}

test('one hovered bot, independent lazy engines and teardown',()=>{
  const a=fixture(), b=fixture()
  a.enter(); a.load()
  assert.deepEqual(a.history,[true])
  assert.deepEqual(b.history,[])
  a.zone.dispatchEvent(new Event('pointerleave'))
  b.enter(); b.load(); b.win.dispatchEvent(new Event('blur'))
  assert.deepEqual(a.history,[true,false])
  assert.deepEqual(b.history,[true,false])
  a.dispose(); a.enter(); a.load()
  assert.deepEqual(a.history,[true,false])
})

test('no late focus, touch, drag, quiet or reduced-motion gaze',()=>{
  const t=fixture()
  t.enter(); t.zone.dispatchEvent(new Event('pointerleave')); t.load()
  t.enter('touch'); t.enter('mouse',1); t.load()
  t.enter(); t.load(false)
  assert.deepEqual(t.history,[])
  t.enter(); t.load(); t.zone.dispatchEvent(new Event('dragstart'))
  assert.deepEqual(t.history,[true,false])
  t.dispose()
})
