import test from 'node:test'
import assert from 'node:assert/strict'
import { lifecycle } from './bot-lifecycle.mjs'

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
    async deleteBot(id){delete this.state.bots[id]},
    async scheduleEndpoint(endpoint, body) {
      if (endpoint==='schedules') return {available:true, canPause:true, tasks:structuredClone(tasks)}
      assert.equal(endpoint,'schedule-pause')
      assert.equal(body.id,body.sessionId)
      if (rt.fail===body.id) throw Error('unavailable')
      tasks.find(t=>t.id===body.id).status = body.active ? 'active':'paused'
    }
  }
  const service = lifecycle(rt)
  const preview = (intent='archive',id='nova')=>service({action:'preview',intent,id})
  const commit = (intent,token)=>service({action:'commit',intent,id:'nova',token})
  const run = async intent=>commit(intent,(await preview(intent)).token)
  return {rt,bot,room,tasks,preview,commit,run}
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
