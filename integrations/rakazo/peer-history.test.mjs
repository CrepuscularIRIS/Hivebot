import test from 'node:test'
import assert from 'node:assert/strict'
import {peerHistory} from './peer-history.mjs'

function fixture(n=92){
  const rows=Array.from({length:n},(_,i)=>({id:'m'+i,from:i%2?'b':'a',to:i%2?'a':'b',
    role:'reply',time:i+1,text:'entry '+i+' secret',workRef:'W'+i,files:[{name:'private'}]}))
  const rt={
    state:{bots:{a:{name:'Lead'},b:{name:'Nova'},c:{name:'Vega'}}},
    peerLog(){return {size:rows.length,last:rows.at(-1),rows:(a,b)=>rows.slice(a,b)}},
    exchangeOf:id=>rows.find(r=>r.id===id),
    exchangeText:async m=>({text:m.text,whole:true})
  }
  const read=(opts={})=>peerHistory(rt,{op:'page',a:'a',b:'b',...opts},s=>s.replaceAll('secret','hidden'))
  return {rt,rows,read}
}

test('bounded newest-first pages reconstruct delivery order, hide private fields and skip unchanged ledgers',async()=>{
  const {read,rows}=fixture()
  const page=await read()
  assert.equal(page.messages.length,40)
  assert.equal(page.olderCursor,52)
  assert.ok(!/private|secret/.test(JSON.stringify(page)))
  const {version}=page
  const middle=await read({version,before:page.olderCursor})
  const first=await read({version,before:middle.olderCursor})
  assert.equal(first.olderCursor,null)
  assert.deepEqual([...first.messages,...middle.messages,...page.messages].map(m=>m.id),rows.map(m=>m.id))
  assert.deepEqual(await read({version}),{version,unchanged:true})
  rows.push({...rows[0],id:'late'})
  await assert.rejects(read({version,before:page.olderCursor}))
  assert.notEqual((await read({version})).version,version)
})

test('a cursor cannot be used across pairs or outside the current page range',async()=>{
  const {read}=fixture()
  const {version}=await read()
  for(const before of [-1,0,92,1.1,'30',null])await assert.rejects(read({version,before}))
  for(const b of ['a','c','__proto__','missing'])await assert.rejects(read({version,before:5,b}))
  await assert.rejects(read({op:'modify'}))
})

test('full text requires a matching record both before and after reading',async()=>{
  const {read,rt}=fixture()
  const req={op:'whole',id:'m1'}
  assert.deepEqual(await read(req),{text:'entry 1 hidden',whole:true,redacted:true})
  await assert.rejects(read({...req,b:'c'}))
  await assert.rejects(read({...req,id:'unknown'}))
  rt.exchangeText=async()=>{delete rt.state.bots.b;return {text:'late',whole:true}}
  await assert.rejects(read(req))
})

test('a mismatched record fails the page and a missing Bot cannot be queried',async()=>{
  const {read,rt,rows}=fixture(1)
  rows[0].from='c'
  await assert.rejects(read())
  rt.deletingBots=new Set(['b'])
  await assert.rejects(read())
  const empty=await fixture(0).read()
  assert.deepEqual(empty.messages,[])
  assert.equal(empty.olderCursor,null)
})
