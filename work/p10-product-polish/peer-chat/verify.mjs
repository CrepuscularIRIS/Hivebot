import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {peerHistory} from '../../../integrations/rakazo/peer-history.mjs'
const url=(dir,name)=>pathToFileURL(resolve(dir,name))
const kit=createRequire(import.meta.url)(resolve(process.argv[2],'compiler.cjs'))
const {loadPeerHistory}=await import(url(process.argv[2],'peer-history.mjs'))
const rows=Array.from({length:91},(_,i)=>({
  id:'r'+i,from:i%2?'a':'b',to:i%2?'b':'a',time:i+1,text:'sample '+i,role:'reply'
}))
const note={id:'note',from:'a',to:'c',time:120,text:'one way',role:'note'}
const rt={
  state:{bots:{a:{name:'Lead'},b:{name:'Nova'},c:{name:'Vega'}}},
  peerLog(a,b){
    const ledger=b==='b'?rows:[note]
    return {last:ledger.at(-1),size:ledger.length,rows:(start,end)=>ledger.slice(start,end)}
  }
}
const read=opts=>peerHistory(rt,{a:'a',...opts},text=>text,()=>kit)
assert.deepEqual((await read({op:'list'})).map(p=>[p.id,p.text,p.count]),[['c','one way',1],['b','sample 90',91]])
rt.state.bots.c.private=true
assert.equal((await read({op:'list'}))[0].text,'')
let version
const calls=[]
const data=await loadPeerHistory({
  signal:new AbortController().signal,
  loadPage:async before=>{
    calls.push(before)
    const page=await read({b:'b',op:'page',before,version})
    version=page.version
    return page
  }
})
assert.deepEqual(calls,[undefined,51,11])
assert.deepEqual(data.map(m=>m.id),rows.map(m=>m.id))
console.log('PASS upstream peerConversations and loadPeerHistory with DS-Bot shaped records, newest peer first, private preview suppressed, 91 in order across three pages')
const ctrl=new AbortController()
const hang=()=>new Promise(()=>{})
const waiting=loadPeerHistory({signal:ctrl.signal,loadPage:hang})
ctrl.abort()
await assert.rejects(waiting)
await assert.rejects(loadPeerHistory({signal:new AbortController().signal,loadPage:hang,pageTimeoutMs:20}),/timed out/)
console.log('PASS upstream abort and page deadline reject stalled reads')
if(process.argv[3]){
  process.env.DS_BOT_APP='1'
  const {install,INLINE_CHANNEL_ROUTES}=await import(url(process.argv[3],'channel.js'))
  let phone
  const mock={ctx:{on(){},effect(){}}, state:{bots:{},rooms:{},agents:{}},
    readOnly:()=>undefined,load:async()=>{},refresh:async()=>{},phoneServe(fn){phone=fn}}
  install(mock)
  assert.ok(INLINE_CHANNEL_ROUTES.includes('peer-history'))
  for(const op of ['list','page','whole']){
    assert.equal((await phone('peer-history',{op})).error.code,'bot/refused')
    assert.equal((await mock.channelCall('peer-history',{op},null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  console.log('PASS installed peer-history dispatcher rejects phone and page requests for all three reads')
}
