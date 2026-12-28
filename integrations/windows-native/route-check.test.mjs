import {test} from 'node:test'
import assert from 'node:assert/strict'
import {assigned,destination,routes,runCheck} from './route-check.mjs'

test('no discovery requests are model calls and only explicit known routes can be checked',async()=>{
  const bots=routes.map(([name,p,m])=>({name,model:p+'/'+m}))
  assert.equal(assigned(bots).length,5)
  assert.equal(assigned(bots.map(b=>({...b,archived:true}))).length,0)
  let count=0
  const actions={
    providerDetail:async id=>({id,baseURL:{value:'https://api.minimax.cn/anthropic'}}),
    testProvider:async body=>{
      count++
      assert.deepEqual(body,{provider:'team-m4',model:'MiniMax-M4'})
      return {ok:false,status:429,error:'not-for-display'}
    }
  }
  const route=routes.at(-1)
  const target=await destination(actions,route)
  assert.equal(count,0)
  await assert.rejects(runCheck(actions,route,'https://opencode.ai'))
  await assert.rejects(runCheck(actions,route,target,()=>true))
  assert.equal(count,0)
  assert.deepEqual(await runCheck(actions,route,target),{ok:false,status:429})
  assert.equal(count,1)
})
test('reject unapproved sites, credentials and invalid or mismatched test replies',async()=>{
  const route=routes[1]
  for(const value of ['https://opencode.ai.attacker.invalid','https://user@opencode.ai','https://opencode.ai?key=fake','http://opencode.ai']) {
    await assert.rejects(destination({providerDetail:async id=>({id,baseURL:{value}})},route))
  }
  const actions={providerDetail:async id=>({id,baseURL:{value:'https://opencode.ai'}}),
    testProvider:async()=>({ok:true,mode:'models'})}
  assert.equal((await runCheck(actions,route,'https://opencode.ai')).ok,false)
})
