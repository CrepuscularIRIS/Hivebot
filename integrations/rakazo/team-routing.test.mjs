import test from 'node:test'
import assert from 'node:assert/strict'
import { routes, planTeam, createTeam, groupName, managedRoster } from './team-routing.mjs'

function fixture() {
  const models = ['team-kimi/k3.1-pro', 'team-ds-scout/deepseek-v4.1-flash', 'team-ds/deepseek-v4.1-flash',
    'team-glm/glm-5.4', 'opencode-go/hy4-flash', 'team-m4/MiniMax-M4'].map(ref => ({ ref, input: ['text','image'] }))
  const roster = { models, bots: [{ id:'chief', name:'Chief' }], rooms: [] }
  const actions = {
    async createBot(payload) {
      assert.equal(payload.hiveQuiet, true)
      assert.equal(payload.permission, undefined)
      const bot = { id: String(roster.bots.length), ...payload }
      roster.bots.push(bot)
      return bot
    },
    async createRoom(members, options) {
      const room = { id:'room', members, ...options, notice:options.hiveNotice }
      roster.rooms.push(room)
      return room
    }
  }
  return { roster, actions }
}

test('native team, Kimi admin, separate coding lanes, consultant and screen operator', async () => {
  const { roster, actions } = fixture()
  const plan = planTeam(roster)
  assert.deepEqual(plan.rows.map(r => r.ref), [0,2,3,4,5].map(i => roster.models[i].ref))
  const room = await createTeam(plan, actions)
  assert.equal(room.admin, '1')
  assert.deepEqual(room.members, ['1','2','3','4','5'])
  assert.equal(room.name, groupName)
  assert.match(room.notice, /^\[DS Bot Dev\]\nPstack Flow v1 ·/)
  assert.equal(room.greet, false)
  assert.deepEqual(roster.bots[0], { id:'chief', name:'Chief' })
  assert.equal(planTeam(roster).state, 'installed')
  await assert.rejects(createTeam(planTeam(roster), actions))
})

test('missing keys, ambiguous aliases, unverified vision or unavailable override never call a model', async () => {
  const { roster, actions } = fixture()
  roster.models[0].needsKey = true
  roster.models[4].input = ['text']
  roster.models.push({ ref:'other/MiniMax-M4' })
  roster.models[5].ref = 'custom/MiniMax-M4'
  const plan = planTeam(roster, { build:'absent/other' })
  assert.deepEqual(plan.rows.map(r => !!r.ref), [false,true,false,false,false])
  await assert.rejects(createTeam(plan, actions))
  assert.equal(roster.bots.length, 1)
  delete roster.models[4].input
  assert.equal(planTeam(roster).rows[3].ref, undefined)
  assert.equal(planTeam(roster, { expert:'custom/MiniMax-M4' }).rows[4].ref, 'custom/MiniMax-M4')
})

test('resume a partial setup without duplicating members, refuse conflicting users', async () => {
  const { roster, actions } = fixture()
  const create = actions.createBot
  await assert.rejects(createTeam(planTeam(roster), { ...actions, createBot: p => {
    if (roster.bots.length === 3) throw Error('interrupted')
    return create(p)
  }}))
  assert.equal(roster.bots.length, 3)
  await createTeam(planTeam(roster), actions)
  assert.equal(roster.bots.length, 6)
  roster.rooms.length = 0
  roster.bots[1].instructions = 'custom'
  assert.equal(planTeam(roster).state, 'conflict')
  roster.bots = []
  roster.rooms.push({name:groupName, members:[]})
  assert.equal(planTeam(roster).state, 'conflict')
})

test('no silent routing to near matches or omitted permissions', () => {
  const { roster } = fixture()
  roster.models = [{ ref:'other/k3.1-pro-preview' }, { ref:'other/hy4-flash',input:['image'] }]
  assert.equal(planTeam(roster).state, 'missing')
  assert.equal(planTeam(roster).rows.length, routes.length)
  assert.ok(planTeam(roster).rows.every(r => !r.ref))
  assert.equal(planTeam({ ...fixture().roster, readOnly:true }).state, 'readonly')
})

test('OpenCode Go alone can serve all five roles with the published IDs', () => {
  const ids = ['kimi-k3.1-pro','deepseek-v4.1-flash','glm-5.4','hy4-flash','minimax-m4']
  const models = ids.map(id => ({ ref:'opencode-go/'+id, id, input:['text','image'] }))
  const plan = planTeam({ models })
  assert.equal(plan.state, 'ready')
  assert.deepEqual(plan.rows.map(row => row.ref),models.map(m => m.ref))
})

test('HY is scoped to the two OpenCode routes, supports a deliberate Zen choice and rejects text-only', () => {
  const {roster} = fixture()
  const go = roster.models[4]
  const zen = { ref:'opencode/hy4-flash-free', input:['text','image'] }
  const foreign = { ref:'third-party/hy4-flash', input:['image'] }
  roster.models.push(zen,foreign)
  assert.equal(planTeam(roster).rows[3].ref, go.ref)
  assert.equal(planTeam(roster,{desk:zen.ref}).rows[3].ref, zen.ref)
  assert.equal(planTeam(roster,{desk:foreign.ref}).state,'missing')
  go.needsKey = true
  assert.equal(planTeam(roster).rows[3].ref,zen.ref)
  zen.input = ['text']
  assert.equal(planTeam(roster).state,'missing')
})

test('managed projects show actual roles and exclude private members and unrelated teams', () => {
  const instructions = '[DS Bot Dev]\nExisting role'
  const bots = ['Lead','Plan','Desktop','Other','Build'].map((name,id) => ({ id:String(id),name,instructions }))
  bots[4].private = true
  const room = {mode:'admin',admin:'0',members:['0','1','2','4'],notice:'[DS Bot Dev]\nPstack Flow v1 · test'}
  assert.deepEqual(managedRoster({bots,rooms:[room]}).map(b=>b.name),['Lead','Plan','Desktop'])
  assert.deepEqual(managedRoster({bots,rooms:[{...room,notice:'ordinary'}]}),[])
  assert.deepEqual(managedRoster({bots,rooms:[{...room,admin:'1'}]}),[])
})
