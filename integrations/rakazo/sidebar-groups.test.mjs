import assert from 'node:assert/strict'
import test from 'node:test'
import {desktopPins, sidebarGroups} from './sidebar-groups.mjs'

const sections = [{id:'design'}, {id:'launch'}]
const entries = [
  {kind:'bot', item:{id:'Nova', sectionId:'design', pinned:true}},
  {kind:'room', item:{id:'Room', sectionId:'launch', pinned:true}},
  {kind:'bot', item:{id:'Atlas', sectionId:'launch'}},
  {kind:'bot', item:{id:'Recent'}},
  {kind:'agent', item:{id:'Agent', sectionId:'deleted'}},
]
const list = group => group.map(e => e.item.id)

test('global pins keep origin, empty sections and unassigned entries including orphans', () => {
  const saved = structuredClone(entries)
  const {before, bySection, after} = sidebarGroups(entries, sections, true)
  assert.deepEqual(list(before), ['Nova','Room'])
  assert.deepEqual(list(bySection.get('design')), [])
  assert.deepEqual(list(bySection.get('launch')), ['Atlas'])
  assert.deepEqual(list(after), ['Recent','Agent'])
  assert.deepEqual(entries, saved)
  const next = structuredClone(entries)
  next[0].item.pinned = false
  assert.deepEqual(list(sidebarGroups(next, sections, true).bySection.get('design')), ['Nova'])
})

test('embedded clients retain the native order, both desktop bridges use global pins', () => {
  assert.equal(desktopPins(), false)
  const {before, bySection, after} = sidebarGroups(entries, sections, desktopPins())
  assert.deepEqual(list(before), ['Recent','Agent'])
  assert.deepEqual(list(bySection.get('design')), ['Nova'])
  assert.deepEqual(list(bySection.get('launch')), ['Room','Atlas'])
  assert.deepEqual(after, [])
  for (const key of ['localDesk','rakazo']) {
    globalThis.dsBotApp = {[key]:() => {}}
    try { assert.equal(desktopPins(), true) } finally { delete globalThis.dsBotApp }
  }
})

import {beginSidebarPointer} from './sidebar-pointer.mjs'

function gesture() {
  const win = Object.assign(new EventTarget(), {
    requestAnimationFrame:()=>1, cancelAnimationFrame:()=>{}, setTimeout,
  })
  let current = null
  const doc = Object.assign(new EventTarget(), {defaultView:win, elementFromPoint:()=>current})
  const list = {ownerDocument:doc, contains:node=>node?.isConnected}
  const source = {
    isConnected:true, draggable:true, matches:()=>false, closest:()=>source, dataset:{botId:'A'},
    hasPointerCapture:()=>true, setPointerCapture:()=>{}, releasePointerCapture:()=>{},
  }
  const dest = {isConnected:true, closest:selector=>selector==='.bt-row'?dest:null, dataset:{roomId:'B'}}
  const actions = []
  const handlers = {
    dragCtx:{current:{order:[{item:{id:'B',pinned:true}}]}},
    dragItemRef:{current:null},
    onDragStart:(_,id)=>{handlers.dragItemRef.current={id,pinned:true}; actions.push('start '+id)},
    onDragOverRow:(_,id)=>actions.push('over '+id),
    onDropRow:(_,id)=>actions.push('drop '+id),
    clearDrag:()=>actions.push('clear'),
    updateDrop:()=>actions.push('leave'),
  }
  const common = {pointerId:7,button:0,buttons:1,clientX:10,clientY:20}
  beginSidebarPointer({...common, currentTarget:list,target:source,pointerType:'mouse',isPrimary:true},handlers)
  const fire = (type,extra) => win.dispatchEvent(Object.assign(new Event(type),common,extra))
  return {source,actions,fire,over(){current=dest;fire('pointermove',{clientY:70})}}
}

test('click slop and interrupted gestures cannot commit an order', () => {
  const click = gesture()
  click.fire('pointermove',{clientX:13})
  click.fire('pointerup')
  assert.deepEqual(click.actions,[])
  assert.ok(click.source.draggable)
  for (const [reason,args] of [['blur',{}],['keydown',{key:'Escape'}],['pointercancel',{}]]) {
    const g = gesture()
    g.over()
    g.fire(reason,args)
    g.fire('pointerup')
    assert.deepEqual(g.actions,['start A','over B','clear'])
    assert.ok(g.source.draggable)
  }
})

test('only matching primary release over the target commits one move', () => {
  const g = gesture()
  g.over()
  g.fire('pointerup',{pointerId:8})
  assert.equal(g.actions.length,2)
  g.fire('pointerup')
  g.fire('pointerup')
  assert.deepEqual(g.actions,['start A','over B','drop B','clear'])
  assert.ok(g.source.draggable)
})
