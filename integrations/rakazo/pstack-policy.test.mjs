import test from 'node:test'
import assert from 'node:assert/strict'
import {markedFile} from './marked-draft.mjs'
import {projectNotice,memoryGuard,reviewRule} from './wish/pstack-policy.mjs'
import {withQuota,expertQuota} from './wish/m4-quota.mjs'

const fixture=()=>{
  const bots=['Lead','Plan','Expert','Verify','Desk Build 2','Desktop','Private Build 1'].map((name,id)=>({
    name,id:String(id),instructions:'[DS Bot Dev]\nrole',capabilities:['pstack-dev'],private:name.startsWith('Private'),
    model:name==='Expert'?'team-m4/MiniMax-M4':'other'
  }))
  const room={id:'alpha',members:bots.map(b=>b.id),mode:'admin',admin:'0',notice:'[DS Bot Dev]\nPstack Flow v1 · project'}
  const rt={roomOf:id=>id===room.id?room:undefined,botOf:id=>bots[id]}
  return {bots,room,rt}
}

test('project routes use current public members and preserve user instructions',()=>{
  const {rt,bots,room}=fixture()
  const before=projectNotice(rt,room,bots[0],false)
  assert.ok(before.startsWith(room.notice))
  assert.match(before,/Expert→/)
  assert.match(before,/Desk Build 2→/)
  assert.doesNotMatch(before,/Private/)
  bots[2].blocked={code:'QUOTA'}
  assert.match(projectNotice(rt,room,bots[0],false),/改派 Plan/)
  bots[1].hiveArchive=true
  assert.doesNotMatch(projectNotice(rt,room,bots[0],true),/改派 Plan|Expert→/)
  assert.doesNotMatch(projectNotice(rt,room,bots[1],false),/当前可派成员/)
  assert.equal(projectNotice(rt,{...room,admin:'1'},bots[0],true),room.notice)
})

test('managed writes scoped to group Lead without changing ordinary teams or operator edits',()=>{
  const {rt,bots,room}=fixture()
  const lead={roomId:room.id,bot:bots[0]}, own={kind:'group',roomId:room.id}
  assert.equal(memoryGuard(rt,lead,own),undefined)
  for(const scope of [{kind:'team'},{kind:'own'},{kind:'group',roomId:'other'}])
    assert.ok(memoryGuard(rt,lead,scope))
  assert.ok(memoryGuard(rt,{...lead,bot:bots[1]},own))
  assert.match(reviewRule(rt,own),/continual-learning/)
  assert.equal(reviewRule(rt,{kind:'team'}),'')
  room.notice='ordinary'
  assert.equal(memoryGuard(rt,lead,{kind:'team'}),undefined)
  assert.equal(reviewRule(rt,own),'')
})

test('ordinary 429 is retryable, MiniMax plan exhaustion becomes explicit quota with no replay',async()=>{
  const failure=message=>({type:'finish',reason:{kind:'error',failure:{code:'RATE_LIMIT',message}}})
  const normal=failure('429 slow down')
  assert.deepEqual(await Array.fromAsync(withQuota([normal])),[normal])
  assert.equal(expertQuota(),false)
  const text={type:'text',text:'partial'}
  const [first,last]=await Array.fromAsync(withQuota([text,failure('429 Token Plan 用量上限 (2056)')]))
  assert.equal(first,text)
  assert.equal(last.reason.failure.code,'QUOTA')
  assert.equal(expertQuota(),true)
  const again=await Array.fromAsync(withQuota((async function*(){throw Error('must not request')})()))
  assert.deepEqual(again,[last])
})

test('point and ask creates an attachment from the marked frame and ignores supplied paths',async()=>{
  const saved={name:'Screen-abcd1234.png',png:'iVBORw0KGgo=',path:'/unused/private'}
  const file=markedFile(saved)
  assert.equal(file.type,'image/png')
  assert.equal(file.name,saved.name)
  assert.equal(file.size,8)
  assert.equal(markedFile({...saved,png:'bad'}),undefined)
  assert.equal(markedFile({...saved,name:'../'+saved.name}),undefined)
  assert.equal(markedFile({path:saved.path}),undefined)
})
