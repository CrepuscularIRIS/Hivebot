// Node 24 loads the upstream TypeScript directly. No vendored copy.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { chatState, nextWake, wakeTime, wakeDay } from '../../../integrations/rakazo/shelf.mjs'

const repo = resolve(process.argv[2])
const git = (...args) => execFileSync('git', ['-C',repo,...args], {encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
const original = await import(pathToFileURL(resolve(repo,'packages/core/src/threads/chat-snooze.ts')))
const dates = ['2026-03-07T20:45','2026-03-08T01:45','2026-10-31T23:45',
  '2026-11-01T00:45','2026-11-02T08:59','2026-12-31T22:00','2028-02-28T17:32']
for (const zone of ['America/New_York','Asia/Shanghai','UTC']) {
  process.env.TZ = zone
  for (const iso of dates) {
    const now = new Date(iso)
    const records = {}
    const chats = []
    for (const preset of original.SNOOZE_PRESETS) {
      const expected = original.snoozePresetTime(preset, now)
      const when = wakeTime(preset, +now)
      assert.equal(when, +expected)
      assert.deepEqual(wakeDay(when, +now), original.snoozeWakeDay(expected,now))
      const chat = {snoozedUntil:expected.toISOString()}
      chats.push(chat)
      records['bot:'+preset] = when
      for (const t of [when-1, when, when+1]) {
        const state = chatState({},'bot',preset,records,t)
        assert.equal(state==='snoozed',original.chatSnoozed(chat,t))
        assert.equal(state==='woke',original.chatWoke(chat,t))
        assert.equal(nextWake(records,t),original.nextChatWake(chats,t))
      }
    }
  }
  console.log('PASS', zone, dates.length * original.SNOOZE_PRESETS.length, 'presets + day labels, wake states and next deadline')
}

// Inspect the untouched DS-Bot shortcuts against the standalone grouping
// function. The source's unrelated drag/drop re-export needs the web monorepo.
if (process.argv[3]) {
  const ds = resolve(process.argv[3])
  const dsGit = (...args) => execFileSync('git', ['-C',ds,...args], {encoding:'utf8'}).trim()
  assert.equal(dsGit('rev-parse','HEAD'),'e818174f1d48b06150989ee21239c2ed5bf05e66')
  assert.equal(dsGit('status','--porcelain'),'')
  const {readFileSync} = await import('node:fs')
  const source = readFileSync(resolve(repo,'packages/core/src/bots/bot-sections.ts'),'utf8')
  const start=source.indexOf('export type BotListSection')
  assert.ok(start>0)
  const {stripTypeScriptTypes} = await import('node:module')
  const js=stripTypeScriptTypes(source.slice(start))
  const {groupBotsForSidebar} = await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'))
  const {visibleSidebarTargets} = await import(pathToFileURL(resolve(ds,'ds-bot/src/client/shortcuts-model.js')))
  const bots = [{id:'Recent',createdAt:4,sectionId:null,pinned:false},
    {id:'Pinned',createdAt:2,sectionId:'project',pinned:true}]
  const sections = [{id:'project',name:'Projects'}]
  const rakazo = groupBotsForSidebar(bots,sections).flatMap(group=>group.bots.map(b=>b.id))
  const native = visibleSidebarTargets({bots,sections}).map(b=>b.id)
  console.log('ORDER Rakazo',rakazo,'DS-Bot v0.4.15',native)
  assert.deepEqual(rakazo,['Pinned','Recent'])
  assert.deepEqual(native,['Recent','Pinned'])
}
