import test from 'node:test'
import assert from 'node:assert/strict'
import {manualOrder,chatMove,chatPlan,publishOrder,rowAction,joinSnapshot,sameJoin} from './roster.mjs'

const move = (ids,src,dst,side) => {
  const out = ids.filter(id=>id!==src)
  out.splice(out.indexOf(dst)+Number(side==='after'),0,src)
  return out
}
const make = (id,i) => ({id,sectionId:'s',hiveOrder:{section:'s',index:i}})
const wrap = items => items.map(item=>({kind:'bot',item}))
const order = entries => manualOrder(entries).map(e=>e.item.id)
const fixture = () => {
  const items = ['a','held','b','c'].map(make)
  const allEntries = wrap(items)
  const ctx = {allEntries,order:allEntries.filter(e=>e.item.id!=='held')}
  return {items,ctx,req:chatMove(ctx,'c','a','before')}
}

test('manual drag keeps held slots, survives activity and can roll back or reset',()=>{
  const {items,ctx,req} = fixture()
  const undo = publishOrder(chatPlan(items,req,move))
  const recent = wrap([...items].reverse())
  assert.deepEqual(order(recent),['c','held','a','b'])
  assert.throws(()=>chatPlan(items,req,move),/changed/)
  undo()
  assert.deepEqual(order(recent),['a','held','b','c'])
  publishOrder(chatPlan(items,chatMove(ctx,'b',null,'reset'),move))
  assert.deepEqual(order(recent),['c','b','held','a'])
  assert.ok(items.every(item=>!Object.hasOwn(item,'hiveOrder')))
})

test('new peers, moved endpoints and hidden or pinned sources invalidate an old gesture',()=>{
  for (const change of [{sectionId:'other'},{pinned:true},{hidden:true},{id:'other'}]) {
    const {items,req} = fixture()
    Object.assign(items[0],change)
    assert.throws(()=>chatPlan(items,req,move),/changed/)
  }
  const {items,req,ctx}=fixture()
  assert.equal(chatMove({...ctx,readOnly:true},'a','b','after'),null)
  assert.throws(()=>chatPlan(items.concat([make('new',5)]),req,move),/changed/)
  for (const patch of [{moveId:'held'},{targetId:'held'},{position:'x'},{baseOrder:['a','b','a']}]) {
    assert.throws(()=>chatPlan(items,{...req,...patch},move),/changed/)
  }
})

test('room, folder, permission, identity and consent remain tied to the confirmation',()=>{
  const bot={id:'a',name:'Alpha'}
  const room={id:'g',name:'Launch',members:['lead','editor'],workDir:'/x',extraDirs:['/y']}
  const req=joinSnapshot(bot,room)
  assert.equal(sameJoin(req,bot,{...room,members:['editor','lead']}),true)
  for (const patch of [{id:'other'},{hidden:true},{name:'Renamed'},{members:['lead','replacement']},
    {permission:'other'},{workDir:'/z'},{extraDirs:[]}]){
    assert.equal(sameJoin(req,bot,{...room,...patch}),false)
  }
  for (const patch of [{private:true},{hidden:true},{name:'Other'},{id:'new'}]) {
    assert.equal(sameJoin(req,{...bot,...patch},room),false)
  }
  assert.equal(sameJoin(null,bot,room),false)
})

test('drop precedence handles group membership, invalid targets and crossing sections',()=>{
  const a = {kind:'bot',item:{id:'a',pinned:true}}
  const b = {kind:'bot',item:{id:'b',sectionId:'x'}}
  const dest = members => ({kind:'room',item:{id:'g',members}})
  assert.equal(rowAction(a,dest(['x','y'])),'join')
  assert.equal(rowAction(a,dest(['a','x'])),'member')
  assert.equal(rowAction(a,dest(Array.from({length:10},(_,i)=>String(i)))),'full')
  assert.equal(rowAction(a,b),null)
  assert.equal(rowAction(a,a),null)
  a.item.pinned = false
  assert.equal(rowAction(a,b),'move')
  a.item.private = true
  assert.equal(rowAction(a,dest(['x','y'])),'private')
  a.item.sectionId = 'x'
  assert.equal(rowAction(a,b),'order')
})
