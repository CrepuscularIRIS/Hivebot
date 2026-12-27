test('Hivebot pins check session, role, visible route, disk rollback and serialized capacity',async t=>{
  const {rt,call,send,home} = await rosterFixture(t)
  const writer = rt.state.bots.writer
  const req = {id:'writer',sessionId:'writer',role:'prompt',messageId:'event:1',pinned:true}
  const pin = patch=>call('message-pin',{...req,...patch})
  rt.readSessionEvidence = async()=>({status:'ok',events:Array.from({length:21},(_,i)=>({
    seq:i+1,type:'user/message',data:{content:'sensitive text'},
  }))})
  for (const bad of [{id:'editor'},{role:'response'},{messageId:'event:98'},{pinned:'false'}]) {
    assert.equal((await pin(bad)).ok,false)
  }
  const saved = rt.save
  let rolledBack = false
  rt.save = async({stage})=>{
    const undo = stage()
    assert.equal(writer.hivePins.length,1)
    undo()
    rolledBack = writer.hivePins === undefined
    throw Error('disk full')
  }
  assert.equal((await pin({})).ok,false)
  assert.ok(rolledBack)
  rt.save = saved
  const results = await Promise.all(Array.from({length:21},(_,i)=>pin({messageId:'event:'+(i+1)})))
  assert.equal(results.filter(r=>r.ok).length,20,JSON.stringify(results.filter(r=>!r.ok).slice(0,2)))
  const disk = ()=>JSON.parse(readFileSync(join(home,'state.json'),'utf8')).bots.writer.hivePins
  assert.equal(disk().length,20)
  assert.deepEqual(disk(),writer.hivePins)
  assert.ok(!JSON.stringify(disk()).includes('sensitive'))
  const first = disk()[0]
  assert.equal((await pin(first)).ok,true)
  assert.deepEqual(disk()[0],first)
  await send('message-pin',{...req,...first,pinned:false})
  assert.equal(disk().length,19)
  const line = {id:'r1',sessionId:'r1',role:'response',messageId:'line:1'}
  rt.state.rooms.r1.log = [{botId:'editor',seq:1,text:'message',route:{kind:'private'}}]
  assert.equal((await pin(line)).ok,false)
  delete rt.state.rooms.r1.log[0].route
  assert.equal((await pin(line)).ok,true)
  assert.equal(rt.state.rooms.r1.hivePins.length,1)
})

test('Hivebot pins reject mutation outside the desktop',async t=>{
  const team = start(baseTeam())
  t.after(team.stop)
  const result = await team.call('message-pin',{id:'writer',sessionId:'writer',role:'prompt',messageId:'event:1',pinned:false})
  assert.equal(result.ok,false)
})

test('Hivebot exact jump cannot highlight a duplicate event from a newer part',async()=>{
  const {findMessageRow,messageJumpTarget}=await import('../src/client/message-jump.js')
  const target=messageJumpTarget('now',{anchorPart:'previous',messageId:'event:4',role:'prompt',group:true})
  const entry=(sid,role='prompt')=>({getAttribute:key=>({
    'data-bt-message-id':'event:4','data-bt-message-session':sid,'data-bt-message-role':role,
  })[key]})
  const rows=[entry('now'),entry('previous','response')]
  const root={querySelectorAll:()=>rows}
  assert.equal(findMessageRow(root,target),undefined)
  rows.push(entry('previous'))
  assert.equal(findMessageRow(root,target),rows.at(-1))
  assert.equal(findMessageRow(root,{...target,anchorPart:undefined}),rows[0])
})
