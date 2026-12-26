import assert from 'node:assert/strict'
import {test} from 'node:test'
import {loadPicks,restorePicks,writePicks} from './task-draft.mjs'

const choice={id:'daily',revision:'a'.repeat(64),prompt:'private instructions',bot:'Lead',name:'Weekly'}
const next={...choice,id:'second'}
const nonce='a315d868-d19e-405d-a412-54600554bc15'
const storage=()=>{const m=new Map();return {
  getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k),
  dump:()=>[...m.values()].join('')
}}

test('selection order survives reload and carries no text, titles or execution grant',()=>{
  const s=storage()
  assert.ok(writePicks('a',null,[choice,next],null,s))
  assert.equal(loadPicks('b',s),null)
  const saved=loadPicks('a',s)
  assert.deepEqual(restorePicks(saved,[next,choice]),[choice,next])
  assert.doesNotMatch(s.dump(),/Weekly|private|Lead|confirm/)
  assert.equal(restorePicks(saved,[choice]),null)
  assert.equal(restorePicks(saved,[choice,{...next,revision:'b'.repeat(64)}]),null)
})
test('late writes cannot erase another snapshot and pending receipts never become draft selections',()=>{
  const s=storage()
  writePicks('a',null,[choice],null,s)
  const old=loadPicks('a',s)
  assert.ok(writePicks('a',old,[choice],nonce,s))
  const pending=loadPicks('a',s)
  assert.equal(restorePicks(pending,[choice]),null)
  assert.equal(writePicks('a',old,[],null,s),false)
  assert.deepEqual(loadPicks('a',s),pending)
  assert.ok(writePicks('a',pending,[],null,s))
  assert.equal(loadPicks('a',s),null)
})
test('corrupt, duplicate, oversized or inaccessible storage cannot restore tasks',()=>{
  for(const item of ['{',null,JSON.stringify({items:[choice,choice],clientNonce:null}),
      JSON.stringify({items:[choice],clientNonce:'bad'}),JSON.stringify({items:Array(65).fill(choice),clientNonce:null})]){
    assert.equal(loadPicks('a',{getItem:()=>item}),null)
  }
  const broken=()=>{throw Error('blocked')}
  assert.equal(writePicks('a',null,[choice],null,{getItem:broken,setItem:broken}),false)
})
