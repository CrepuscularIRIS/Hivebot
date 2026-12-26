// Appended only inside the disposable DS checkout. Use its real route and runtime.
test('Hivebot global drag preserves sections, hidden slots, persisted ranks and rollback', async t => {
  const old = process.env.DS_BOT_APP
  process.env.DS_BOT_APP = '1'
  const { call, rt, stop, home } = start(baseTeam())
  t.after(stop)
  if (old === undefined) delete process.env.DS_BOT_APP
  else process.env.DS_BOT_APP = old
  const send = async (action, args) => {
    const res = await call(action, args)
    assert.equal(res.ok, true, JSON.stringify(res.error))
    return res.value
  }
  const a = await send('section-save', {name:'Project', items:['writer']})
  const b = await send('section-save', {name:'Design', items:['editor']})
  for (const id of ['writer', 'editor', 'r1']) await send('set-flags', {id, pinned:true})
  const ids = ['writer', 'r1', 'editor']
  const move = {moveId:'writer', targetId:'editor', position:'after', sectionId:null, baseOrder:ids}
  const ranks = () => ids.map(id => (rt.state.bots[id] ?? rt.state.rooms[id]).pinOrder)
  await send('pin-order', move)
  assert.deepEqual(ranks(), [2,0,1])
  assert.equal(rt.state.bots.writer.sectionId, a.id)
  assert.equal(rt.state.bots.editor.sectionId, b.id)
  const reverse = {...move, targetId:'r1', position:'before', baseOrder:['r1','writer']}
  await send('pin-order', reverse)
  assert.deepEqual(ranks(), [0,2,1], 'held entry keeps the middle slot')
  const saved = JSON.parse(readFileSync(join(home,'state.json'),'utf8'))
  assert.equal(saved.bots.writer.sectionId, a.id)
  assert.equal(saved.rooms.r1.pinOrder, 2)
  const real = rt.save
  rt.save = async ({stage}) => {
    const restore = stage()
    try { assert.deepEqual(ranks(), [1,2,0]) } finally { restore() }
    throw new Error('disk full')
  }
  const failed = await call('pin-order', move)
  rt.save = real
  assert.equal(failed.ok, false)
  assert.match(JSON.stringify(failed), /disk full/)
  assert.deepEqual(ranks(), [0,2,1])
  await send('set-flags', {id:'editor', hidden:true})
  await send('pin-order', move)
  await send('pin-order', {...move, targetId:'chief'})
  assert.deepEqual(ranks(), [0,2,1])
  await send('section-delete', {id:b.id})
  assert.deepEqual(ranks(), [0,2,1])
  await send('set-flags', {id:'writer', pinned:false})
  assert.equal(rt.state.bots.writer.sectionId, a.id)
  assert.equal(rt.state.bots.writer.pinOrder, undefined)
  await send('set-flags', {id:'writer', pinned:true})
  assert.ok(ranks()[0] < ranks()[2])
})
