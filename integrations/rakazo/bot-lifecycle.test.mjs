import test from 'node:test'
import assert from 'node:assert/strict'
import { lifecycle } from './bot-lifecycle.mjs'

// The installed compiler is verified separately against the pinned source.
const rules = () => ({
  GROUP_MEMBER_MIN:2, GROUP_MEMBER_MAX:10,
  canJoinGroup:b=>!b.archivedAt && b.access!=='selected',
  duplicateBotName:name=>name+' copy',
  groupsDissolvedByRemovingBot:(groups,id)=>groups.filter(g=>
    g.members.filter(m=>m.botId!==id && !m.bot.archivedAt).length<2)
})
function fixture() {
  const bot = {id:'nova', name:'Nova', pinned:true, pinOrder:7}
  const room = {id:'room', name:'Launch', admin:'nova', members:['lead','nova']}
  const tasks = ['morning','manual','event','room','other'].map((id,i)=>({
    id, sessionId:id, botId:i===4?'lead':'nova', roomId:i===3?'room':undefined,
    status:i===1?'paused':'active', title:id, prompt:'sensitive'
  }))
  const rt = {
    state:{bots:{nova:bot,lead:{}},rooms:{room}},
    teamWriteLease:()=>1, assertTeamWriteLease:v=>assert.equal(v,1),
    isMain:id=>id==='lead', workView:()=>({}), stopChat:async()=>{},
    async save({stage,beforeCommit,commit}) {
      const revert = stage()
      revert()
      beforeCommit()
      commit()
    },
    roomOf:id=>rt.state.rooms[id], roomBusy:()=>false,
    async stopRoomWork(id){this.stopped=id},
    async createRoom(options){this.created=options;return {id:'copy'}},
    async deleteRoom(id,permit){
      this.guardLifecycle(id,permit)
      if (this.errorRoom===id) throw Error('disk error')
      delete this.state.rooms[id]
    },
    async deleteBot(id,permit){this.guardLifecycle(id,permit);delete this.state.bots[id]},
    async scheduleEndpoint(endpoint, body) {
      if (endpoint==='schedules') return {available:true, canPause:true, tasks:structuredClone(tasks)}
      assert.equal(endpoint,'schedule-pause')
      assert.equal(body.id,body.sessionId)
      if (rt.fail===body.id) throw Error('unavailable')
      tasks.find(t=>t.id===body.id).status = body.active ? 'active':'paused'
    }
  }
  const service = lifecycle(rt,rules)
  const preview = (intent='archive',id='nova')=>service({action:'preview',intent,id})
  const commit = (intent,token)=>service({action:'commit',intent,id:'nova',token})
  const run = async intent=>commit(intent,(await preview(intent)).token)
  const manage = async (intent,id='room')=>{
    const data={kind:'room',intent,id}
    const {token}=await service({...data,action:'preview'})
    return service({...data,action:'commit',token})
  }
  return {rt,bot,room,tasks,preview,commit,run,manage,service}
}

test('archive keeps membership and only resumes its own tasks',async()=>{
  const {rt,bot,room,tasks,preview,run} = fixture()
  const view = await preview()
  assert.equal(view.rooms[0].admin,true)
  assert.equal(view.tasks.length,2)
  assert.ok(!JSON.stringify(view).includes('sensitive'))
  assert.equal(bot.pinned,true)
  await run('archive')
  assert.equal(bot.pinned,false)
  assert.equal(room.admin,bot.id)
  assert.equal(bot.hiveArchive,'archived')
  assert.throws(()=>rt.checkAwake('nova'),/archived/)
  await assert.rejects(rt.checkSchedule('schedule-pause',{active:true,id:'event'}),/archived/)
  await rt.checkSchedule('schedule-pause',{active:true,id:'room'})
  assert.deepEqual(tasks.map(t=>t.status),['paused','paused','paused','active','active'])
  assert.ok(!JSON.stringify(rt.state).includes('sensitive'))
  tasks[2].prompt = 'different'
  await run('restore')
  assert.deepEqual(tasks.map(t=>t.status),['active','paused','paused','active','active'])
  assert.equal(bot.hiveArchive,undefined)
  assert.deepEqual(rt.state.hiveResume,{})
})

test('paused and resumed prefixes retry after restart without replaying completed steps',async()=>{
  const {rt,bot,run} = fixture()
  rt.fail='event'
  await assert.rejects(run('archive'),/unavailable/)
  assert.equal(bot.hiveArchive,'pausing')
  const service = lifecycle(rt)
  async function again(intent) {
    const args = {id:bot.id,intent}
    const {token}=await service({...args,action:'preview'})
    return service({...args,token,action:'commit'})
  }
  rt.fail='morning'
  await again('archive')
  rt.fail='event'
  await assert.rejects(again('restore'),/unavailable/)
  assert.equal(bot.hiveArchive,'restoring')
  rt.fail='morning'
  await again('restore')
  assert.equal(bot.hiveArchive,undefined)
})

test('delete requires matching intent, task and group preview and protects Main', async()=>{
  const {rt,room,preview,commit,run,tasks}=fixture()
  for (const id of ['lead','constructor','unknown']) await assert.rejects(preview('delete',id))
  await assert.rejects(commit('delete',(await preview()).token))
  const a = await preview('delete')
  room.admin='lead'
  await assert.rejects(commit('delete',a.token))
  const b = await preview('delete')
  tasks[0].status='paused'
  await assert.rejects(commit('delete',b.token))
  assert.ok(rt.state.bots.nova)
  await run('delete')
  assert.equal(rt.state.bots.nova,undefined)
})

test('concurrent mutation, missing catalog and lost lease fail closed', async()=>{
  const {rt,bot,preview,commit}=fixture()
  const view = await preview()
  const a = commit('archive',view.token)
  await assert.rejects(commit('archive',view.token))
  await a
  rt.assertTeamWriteLease=()=>{throw Error('lost lease')}
  await assert.rejects(preview('restore'),/lost lease/)
  assert.equal(bot.hiveArchive,'archived')
  rt.assertTeamWriteLease=()=>{}
  rt.scheduleEndpoint=async()=>({available:false,tasks:[]})
  await assert.rejects(preview('restore'),/not ready/)
})

test('group stop is scoped, restore includes archived members and their original timers',async()=>{
  const {bot,room,rt,tasks,run,manage,service}=fixture()
  room.pinned=true
  await manage('archive')
  assert.equal(rt.stopped,room.id)
  assert.equal(room.pinned,false)
  assert.equal(tasks[3].status,'paused')
  assert.equal(tasks[0].status,'active')
  assert.throws(()=>rt.checkAwake(room.id),/archived/)
  await run('archive')
  const view=await service({action:'preview',kind:'room',id:room.id,intent:'restore'})
  assert.deepEqual(view.restoring,['Nova'])
  assert.deepEqual(view.tasks.map(t=>t.title),['morning','event','room'])
  rt.fail='event'
  await assert.rejects(manage('restore'),/unavailable/)
  assert.equal(bot.hiveArchive,'restoring')
  assert.equal(room.hiveArchive,'restoring')
  rt.fail='morning'
  await manage('restore')
  assert.deepEqual(tasks.map(t=>t.status),['active','paused','active','active','active'])
  assert.equal(bot.hiveArchive,undefined)
  assert.equal(room.hiveArchive,undefined)
})

test('same-size membership changes, member archive and group timers invalidate delete',async()=>{
  const {rt,room,preview,commit,tasks}=fixture()
  const bots=rt.state.bots
  bots.third={id:'third'}
  bots.fourth={id:'fourth'}
  room.members.push('third')
  const a=await preview('delete')
  assert.equal(a.rooms[0].dissolve,false)
  room.members[2]='fourth'
  await assert.rejects(commit('delete',a.token))
  const b=await preview('delete')
  bots.fourth.hiveArchive='archived'
  await assert.rejects(commit('delete',b.token))
  const c=await preview('delete')
  assert.equal(c.rooms[0].dissolve,true)
  tasks[3].title='Changed'
  await assert.rejects(commit('delete',c.token))
  assert.equal(rt.state.rooms.room,room)
  await assert.rejects(commit('delete'))
})

test('partial cascade reports removed count and only remaining groups are retried',async()=>{
  const {rt,room,preview,run}=fixture()
  rt.state.rooms.z={...room,id:'z'}
  rt.errorRoom='z'
  await assert.rejects(run('delete'),/Removed 1 group/)
  assert.ok(rt.state.bots.nova)
  assert.deepEqual((await preview('delete')).rooms.map(r=>r.id),['z'])
  rt.errorRoom=null
  await run('delete')
  assert.equal(rt.state.bots.nova,undefined)
  assert.deepEqual(rt.state.rooms,{})
})

test('duplicate is membership-only, handles title collision and excludes restricted members',async()=>{
  const {rt,bot,room,service}=fixture()
  room.workDir='/private'
  room.notice='Secret'
  room.permission='old'
  rt.state.rooms.copy={...room,id:'copy',name:'Launch copy'}
  const duplicate=()=>service({action:'commit',kind:'room',intent:'duplicate',id:room.id})
  await duplicate()
  assert.deepEqual(rt.created,{name:'Launch copy 2',members:room.members})
  bot.private=true
  await assert.rejects(duplicate())
  bot.private=false
  bot.hiveArchive='archived'
  await assert.rejects(duplicate())
})

test('a changed personal task between group and Bot cleanup requires another preview',async()=>{
  const {rt,tasks,run,preview}=fixture()
  const remove=rt.deleteRoom.bind(rt)
  rt.deleteRoom=async(id,permit)=>{
    await remove(id,permit)
    tasks[0].status='paused'
  }
  await assert.rejects(run('delete'),/Removed 1 group/)
  assert.ok(rt.state.bots.nova)
  assert.deepEqual((await preview('delete')).rooms,[])
  await run('delete')
  assert.equal(rt.state.bots.nova,undefined)
})

test('old bot-only archive fingerprints remain restorable from a group',async()=>{
  const {createHash}=await import('node:crypto')
  const {rt,bot,tasks,manage}=fixture()
  await manage('archive')
  bot.hiveArchive='archived'
  tasks[0].status='paused'
  // Same array serialization as #130. Do not silently resume any other timer.
  rt.state.hiveResume.nova=[createHash('sha256')
    .update(JSON.stringify(['morning','morning','morning','sensitive',null,null,null])).digest('hex')]
  await manage('restore')
  assert.equal(tasks[0].status,'active')
  assert.equal(tasks[1].status,'paused')
})
