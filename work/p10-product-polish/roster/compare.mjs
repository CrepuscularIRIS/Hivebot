// Compare against unmodified public source at two pinned revisions, in memory.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {stripTypeScriptTypes} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {GROUP_LIMIT, rowAction, joinSnapshot, chatMove, chatPlan, manualOrder, publishOrder} from '../../../integrations/rakazo/roster.mjs'

const [ref,ds] = process.argv.slice(2).map(p=>resolve(p))
for (const [repo,id] of [[ref,'ed5775f18219387c9f31d97cae4e241a1c96ea2e'],[ds,'e818174f1d48b06150989ee21239c2ed5bf05e66']]) {
  const git = (...args) => execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
  assert.equal(git('rev-parse','HEAD'),id)
  assert.equal(git('status','--porcelain'),'')
}
const load = src => import('data:text/javascript;base64,'+Buffer.from(stripTypeScriptTypes(src)).toString('base64'))
const read = path => readFileSync(resolve(ref,'packages',path),'utf8')
const limit = read('contracts/src/spaces/groups.ts').match(/export const GROUP_MEMBER_MAX = (\d+);/)[1]
assert.equal(GROUP_LIMIT,Number(limit))
const {resolveRosterDrop} = await load(read('core/src/bots/roster-drop.ts')
  .replace('import { GROUP_MEMBER_MAX } from "@rakazo/contracts";','const GROUP_MEMBER_MAX = '+limit+';'))
const sections = read('core/src/bots/bot-sections.ts')
const start = sections.indexOf('export type BotListSection')
assert.ok(start>0)
const {reorderBotTo} = await load(sections.slice(start))
const {reorderIdList} = await import(pathToFileURL(resolve(ds,'ds-bot/src/shared/conversation-order.js')))
let bots = 0, groups = 0, orders = 0
for (const pinned of [true,false]) for (const sectionId of [null,'a','b']) {
  const dragged = {id:'drag',pinned,sectionId}
  const source = {kind:'bot',item:dragged}
  for (const targetPin of [true,false]) for (const section of [null,'a','b']) for (const id of ['drag','other']) {
    const chat = {id,sectionId:section,pinned:targetPin}
    const target = {kind:'bot',chat}
    const sameList = pinned===targetPin && (pinned || sectionId===section)
    const result = resolveRosterDrop({dragged,target,sameList})
    const actual = rowAction(source,{kind:'bot',item:chat})
    assert.equal(['order','pin'].includes(actual)?'reorder':actual,result?.action ?? null)
    bots++
  }
  for (const n of [2,8,9,10,11,12]) for (const member of [true,false]) {
    const memberIds = Array.from({length:n},(_,i)=>member && i===0?'drag':String(i))
    const target = {kind:'group',chat:{id:'room',memberIds}}
    const room = {id:'room',members:memberIds}
    const result = resolveRosterDrop({dragged,target,sameList:false})
    const actual = rowAction(source,{kind:'room',item:room})
    assert.equal(actual==='join',result?.action==='join')
    if (result) assert.deepEqual([...joinSnapshot(dragged,room).members,dragged.id].sort(),result.botIds.sort())
    groups++
  }
}
for (const owner of ['a',null]) for (let a=0;a<5;a++) for (let b=0;b<5;b++) for (const side of ['before','after']) {
  const list = Array.from({length:5},(_,i)=>({id:String(i),sectionId:owner,pinned:false}))
  const entries = list.map(item=>({kind:'bot',item}))
  const expected = reorderBotTo(list,String(a),String(b),side).map(x=>x.id)
  const req = chatMove({order:entries,allEntries:entries},String(a),String(b),side)
  publishOrder(chatPlan(list,req,reorderIdList))
  assert.deepEqual(manualOrder(entries).map(x=>x.item.id),expected)
  orders++
}
console.log('PASS',bots,'bot targets including self, same/cross section, mixed pins')
console.log('PASS',groups,'group targets, pinned / ordinary, duplicate and 2/8/9/10/11/12 members, limit',GROUP_LIMIT)
console.log('PASS',orders,'ordinary before/after moves including no-ops, named section and unassigned')
