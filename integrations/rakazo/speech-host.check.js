test('Hivebot local auto reading belongs to one Bot and survives restart only when enabled',async t=>{
  const {rt,call,home,send} = await rosterFixture(t)
  const state = ()=>JSON.parse(readFileSync(join(home,'state.json'),'utf8'))
  const set = args=>call('auto-read',args)
  assert.equal(rt.state.bots.editor.hiveReadReplies,undefined)
  for (const id of ['missing','r1']) assert.equal((await set({id,enabled:true})).ok,false)
  assert.equal((await set({id:'editor',enabled:'false'})).ok,false)
  await send('auto-read',{id:'editor',enabled:true})
  assert.equal(state().bots.editor.hiveReadReplies,true)
  assert.equal(state().bots.writer.hiveReadReplies,undefined)
  const saved = rt.save
  let undone = false
  rt.save = async ({stage})=>{
    const undo=stage()
    assert.equal(rt.state.bots.editor.hiveReadReplies,undefined)
    undo()
    undone=rt.state.bots.editor.hiveReadReplies===true
    throw Error('disk full')
  }
  assert.equal((await set({id:'editor',enabled:false})).ok,false)
  assert.ok(undone)
  rt.save=saved
  await send('auto-read',{id:'editor',enabled:false})
  assert.equal(state().bots.editor.hiveReadReplies,undefined)
})

test('Hivebot embedded clients cannot change auto-read',async t=>{
  const team = start(baseTeam())
  t.after(team.stop)
  const result = await team.call('auto-read',{id:'editor',enabled:true})
  assert.equal(result.ok,false)
})
