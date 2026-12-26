// Reuse the upstream DS test fixture, including the actual channel and disk store.
async function rosterFixture(t) {
  const old = process.env.DS_BOT_APP
  process.env.DS_BOT_APP = '1'
  const saved = baseTeam()
  saved.rooms.r1.members = ['chief','editor']
  const team = start(saved)
  if (old === undefined) delete process.env.DS_BOT_APP
  else process.env.DS_BOT_APP = old
  t.after(team.stop)
  const send = async (action, args) => {
    const res = await team.call(action,args)
    assert.equal(res.ok,true,JSON.stringify(res))
    return res.value
  }
  await send('state',{})
  return {...team,send}
}

test('Hivebot group drops enforce member snapshot, privacy, same permission and durable append',async t=>{
  const {rt,call,send,home} = await rosterFixture(t)
  const {joinSnapshot} = await import('../src/shared/hive-roster.mjs')
  const {writer} = rt.state.bots, room = rt.state.rooms.r1
  const members = [...room.members]
  const request = {id:room.id,add:['writer'],rosterJoin:joinSnapshot(writer,room)}
  const reject = async patch => {
    const result = await call('update-room',{...request,...patch})
    assert.equal(result.ok,false,JSON.stringify(result))
    assert.deepEqual(room.members,members)
  }
  await reject({rosterJoin:{...request.rosterJoin,members:['chief']}})
  await reject({remove:['editor']})
  await reject({add:['writer','editor']})
  await reject({rosterJoin:{...request.rosterJoin,permission:'different'}})
  writer.private=true
  await reject({})
  delete writer.private
  const saved = rt.save
  let staged = false, blocked = false
  rt.save = async ({stage,beforeCommit}) => {
    const undo = stage()
    staged = room.members.includes('writer')
    undo()
    room.workDir='/changed-after-staging'
    try { beforeCommit() } catch { blocked=true }
    delete room.workDir
    throw new Error('Disk unavailable')
  }
  await reject({})
  rt.save=saved
  assert.equal(staged,true)
  assert.equal(blocked,true)
  const result = await send('update-room',request)
  assert.deepEqual(result.room.members,[...members,'writer'])
  assert.equal(result.room.admin,'chief')
  assert.equal(result.room.permission,undefined)
  assert.equal((await call('update-room',request)).ok,false)
  assert.deepEqual(JSON.parse(readFileSync(join(home,'state.json'),'utf8')).rooms.r1.members,[...members,'writer'])
})

test('Hivebot ordinary drag persists positions, rejects stale revisions and restores activity order',async t=>{
  const {call,send,rt,home}=await rosterFixture(t)
  const {chatMove}=await import('../src/shared/hive-roster.mjs')
  const list=()=>[rt.state.rooms.r1,rt.state.bots.editor,rt.state.bots.writer].map(item=>({item}))
  const ctx=()=>({allEntries:list(),order:list()})
  const request=chatMove(ctx(),'writer','r1','before')
  const saved = rt.save
  let reverted=false
  rt.save=async({stage})=>{
    const undo=stage()
    const rank=rt.state.bots.writer.hiveOrder.index
    undo()
    reverted=rank===0 && !rt.state.bots.writer.hiveOrder
    throw new Error('out of space')
  }
  assert.equal((await call('pin-order',request)).ok,false)
  assert.ok(reverted)
  rt.save=saved
  const result=await send('pin-order',request)
  assert.equal(result.bots.find(b=>b.id==='writer').hiveOrder.index,0)
  assert.equal(JSON.parse(readFileSync(join(home,'state.json'),'utf8')).rooms.r1.hiveOrder.index,1)
  assert.equal((await call('pin-order',request)).ok,false)
  await send('pin-order',chatMove(ctx(),'writer',null,'reset'))
  assert.ok(list().every(({item})=>item.hiveOrder===undefined))
  await send('section-save',{name:'Other',items:['editor']})
  assert.equal((await call('pin-order',request)).ok,false)
  assert.ok(list().every(({item})=>item.hiveOrder===undefined))
})
