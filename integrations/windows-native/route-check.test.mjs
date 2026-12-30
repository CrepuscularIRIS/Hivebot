import {test} from 'node:test'
import assert from 'node:assert/strict'
import {assigned,destination,routes,roles,protocol,runCheck,groupUsage,receipt,usageReceipt,usageChange} from './route-check.mjs'

function saved([,id,model,value,ref]){
  return {id,baseURL:{value},key:{ref,configured:true},api:{value:protocol(value)},
    models:{served:[{ref:id+'/'+model}]}}
}
const bots=roles.map(([name,p,m],i)=>({name,id:'id'+i,model:p+'/'+m}))

test('only current, unambiguous role bindings match and reads never start model calls',async()=>{
  assert.equal(assigned(bots).length,5)
  assert.equal(assigned([...bots,bots[0]]).length,4)
  assert.equal(assigned(bots.map(b=>({...b,hiveArchive:true}))).length,0)
  assert.equal(assigned(bots.map(b=>({...b,archived:true}))).length,0)
  for(const route of routes){
    let count=0
    const [,provider,model,url]=route
    const actions={
      providerDetail:async()=>saved(route),
      testProvider:async body=>{
        count++
        assert.deepEqual(body,{provider,model})
        return {ok:true,mode:'model',model,latencyMs:37}
      }
    }
    const target=await destination(actions,route)
    assert.equal(target,url)
    await assert.rejects(runCheck(actions,route,url+'/wrong'))
    await assert.rejects(runCheck(actions,route,target,()=>true))
    assert.equal(count,0)
    assert.deepEqual(await runCheck(actions,route,target),{ok:true,ms:37})
    assert.equal(count,1)
  }
})

test('block changed paths, protocols, missing or crossed references and missing models before sending',async()=>{
  const ds=routes[1],m4=routes.at(-1)
  const provider=saved(ds)
  for(const value of ['https://opencode.ai.attacker.invalid','https://user@opencode.ai','https://opencode.ai?key=fake',
    'http://opencode.ai','https://opencode.ai/zen/v1',ds[3]+'?q=other',ds[3]+'#anchor','http://127.0.0.1:2345/other']){
    await assert.rejects(destination({providerDetail:async()=>({...provider,baseURL:{value}})},ds))
  }
  assert.equal(await destination({providerDetail:async()=>({...provider,baseURL:{value:ds[3]+'/'}})},ds),ds[3])
  const local={providerDetail:async()=>({...provider,baseURL:{value:'http://127.0.0.1:2345/v1'}})}
  await assert.rejects(runCheck(local,ds,ds[3]),/changed/)
  for(const patch of [{id:'team-ds'},{key:provider.key},{key:{ref:m4[4],configured:false}},
    {api:provider.api},{models:provider.models},{isNew:true}]){
    let sent=false
    await assert.rejects(runCheck({providerDetail:async()=>({...saved(m4),...patch}),testProvider:()=>{sent=true}},m4,m4[3]))
    assert.equal(sent,false)
  }
})

test('recognize DSH rate limits with no HTTP status, never echo provider or mismatched results',async()=>{
  const route=routes.at(-1)
  const attempt=reply=>runCheck({providerDetail:async()=>saved(route),
    testProvider:async()=>({ok:false,mode:'model',model:route[2],error:'private',...reply})},route,route[3])
  assert.deepEqual(await attempt({code:'RATE_LIMIT'}),{ok:false,status:null,code:'RATE_LIMIT'})
  assert.deepEqual(await attempt({status:429,code:'untrusted'}),{ok:false,status:429,code:null})
  for(const reply of [{mode:'models'},{model:'different'}])
    assert.deepEqual(await attempt({ok:true,...reply}),{ok:false,code:'INVALID_RESPONSE'})
})

test('ledger isolates active members by id, day and group activity, including changed routes',()=>{
  const hour='2026-12-28 20'
  const owners=[{kind:'bot',id:bots[1].id},{kind:'bot',id:bots[6].id},
    {kind:'room',id:bots[1].id},{kind:'bot',id:'old',name:'Lead',deleted:true}]
  const row=(id,calls,kind=0,model=0,time=hour)=>[time,id,model,kind,999,0,0,999,calls]
  const ledger={now:hour,scanning:true,owners,kinds:['group','memory','chat','provider-test'],
    models:[{key:bots[1].model},{key:'other/model'}],
    rows:[row(0,3),row(0,5),row(1,2),row(0,8,0,1),row(0,17,0,0,'2026-12-27 20'),
      row(0,100,1),row(0,100,2),row(0,100,3),row(2,100),row(3,100),row(0,-1)]}
  const summary=groupUsage(bots,ledger)
  assert.equal(summary.rows.length,7)
  assert.equal(summary.scanning,true)
  assert.deepEqual(summary.rows.map(r=>r.calls),[0,8,0,0,0,0,2])
  assert.equal(summary.rows[1].other,8)
  assert.equal(groupUsage([...bots,bots[1]],ledger).rows[1].calls,0)
  assert.throws(()=>groupUsage(bots,{}))
})

test('a receipt cannot include a provider response body, key or custom URL',()=>{
  const m4=routes.at(-1)
  const bad={ok:false,code:'private',error:'private',key:'private',masked:'private'}
  assert.equal(receipt(4,'http://127.0.0.1:8888/private',bad,0),
    '1970-01-01T00:00:00.000Z | Expert | team-m4/MiniMax-M4 | LOCAL | FAILED')
  assert.equal(receipt(4,m4[3],{...bad,code:'RATE_LIMIT'},0),
    '1970-01-01T00:00:00.000Z | Expert | team-m4/MiniMax-M4 | https://api.minimax.cn/anthropic | RATE_LIMIT')
})

test('a group receipt requires the exact scope, separates current bindings and conceals custom route names',()=>{
  const now='2026-12-29 11',room='private-group-id'
  const expert=bots[4],ds=bots[1].model
  const group={now,hiveRoomId:room,owners:[{kind:'bot',id:expert.id,name:'private-name'}],
    models:[expert.model,ds,'private-provider/private-id'].map(key=>({key})),kinds:['group','provider-test'],
    rows:[[now,0,0,0,0,0,0,0,7],[now,0,1,0,0,0,0,0,4],[now,0,2,0,0,0,0,0,1],[now,0,0,1,0,0,0,0,78]]}
  assert.throws(()=>groupUsage(bots,group))
  assert.throws(()=>groupUsage(bots,group,'other'))
  assert.throws(()=>groupUsage(bots,{...group,hiveRoomId:undefined},room))
  const view=groupUsage([{...expert,model:ds}],group,room)
  assert.equal(view.rows[4].calls,7)
  assert.equal(view.rows[4].other,5)
  assert.equal(view.rows[4].configured,false)
  assert.throws(()=>usageReceipt({...view,scanning:true}))
  const report=usageReceipt(view,0)
  assert.ok(report.includes('SELECTED GROUP'))
  assert.ok(report.includes(['Expert',ds,expert.model,7,ds+' x 4, OTHER x 1'].join(' | ')))
  assert.doesNotMatch(report,/private-|id4|78/)
})

test('a pending model response cannot confirm a changed binding or provider URL',async()=>{
  const route=routes[4],target=route[3]
  for(const change of ['binding','url']){
    let calls=0
    const actions={
      providerDetail:async()=>({...saved(route),baseURL:{value:change==='url'&&calls?'http://127.0.0.1:2345/v1':target}}),
      testProvider:async()=>{calls++;return {ok:true,mode:'model',model:route[2],latencyMs:3}}
    }
    await assert.rejects(runCheck(actions,route,target,()=>calls>0&&change==='binding'))
    assert.equal(calls,1)
  }
})

test('only comparable snapshots from one room yield increment counts, excluding probes and rolled-back data',()=>{
  const now='2026-12-29 11',room='group-private'
  const snapshot=(a,b,override={},members=bots)=>{
    const view={now,hiveRoomId:room,scanning:false,kinds:['group','provider-test'],owners:[{kind:'bot',id:bots[1].id}],
      models:[{key:bots[1].model},{key:'secret/client'}],
      rows:[[now,0,0,0,0,0,0,0,a],[now,0,1,0,0,0,0,0,b],[now,0,0,1,0,0,0,0,1000]],...override}
    return groupUsage(members,view,view.hiveRoomId??'')
  }
  const first=snapshot(7,2),last=snapshot(10,4)
  const diff=usageChange(first,last)
  assert.equal(diff.rows[1].calls,3)
  assert.equal(diff.rows[1].other,2)
  assert.equal(diff.rows[1].alternates.get('OTHER'),2)
  assert.equal(last.rows[1].alternates.get('OTHER'),4)
  assert.equal(first.rows[1].calls,7)
  const summary=usageReceipt(diff)
  assert.match(summary,/SINCE/)
  assert.match(summary,/Lead .* \| 3 \| OTHER x 2/)
  assert.doesNotMatch(summary,/secret|group-private|id1|1000/)
  for (const other of [snapshot(6,12),snapshot(9,0),snapshot(8,3,{scanning:true}),
    snapshot(8,3,{hiveRoomId:'other'}),snapshot(8,3,{now:'2026-12-30 11'}),
    snapshot(8,3,{},bots.filter(b=>b.name!=='Expert')),
    snapshot(8,3,{},bots.map(b=>b.name==='Expert'?{...b,model:'private/change'}:b))])
    assert.equal(usageChange(first,other),null)
  const all=snapshot(7,3,{hiveRoomId:undefined})
  assert.equal(usageChange(all,all),null)
})

test('incomplete or ambiguous role snapshots never set a baseline or miscount usage',()=>{
  const sample=groupUsage(bots,{now:'2026-12-29 11',hiveRoomId:'room',kinds:[],owners:[],models:[],rows:[]},'room')
  const {rows}=sample
  for(const bad of [undefined,rows.slice(1),rows.toReversed(),rows.with(0,undefined),
    rows.with(0,{...rows[0],id:undefined}),rows.with(0,{...rows[0],id:rows[1].id}),
    rows.with(0,{...rows[0],current:'OTHER'}),rows.with(0,{...rows[0],calls:-1})]){
    const changed={...sample,rows:bad}
    assert.equal(usageChange(changed,sample),null)
    assert.equal(usageChange(sample,changed),null)
    assert.equal(usageChange(changed,changed),null)
  }
})
