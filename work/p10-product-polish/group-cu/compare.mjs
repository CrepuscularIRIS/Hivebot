// Compare to the actual pinned functions, built in a temporary directory (README).
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { rankMembers, roomTrigger } from '../../../integrations/rakazo/group-picker.mjs'

const [bundle, ds] = process.argv.slice(2)
const load = path => import(pathToFileURL(resolve(path)))
const { composerMentionQuery, filterComposerMentionTargets } = await load(bundle)
const git = (...args) => execFileSync('git',['-C',ds,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'e818174f1d48b06150989ee21239c2ed5bf05e66')
assert.equal(git('status','--porcelain'),'')
const { activeComposerTrigger, applyTriggerText } = await load(ds+'/app/ui/src/composer-triggers.js')
const { literalSpans, mentionSpans } = await load(ds+'/ds-bot/src/shared/mentions.js')
const bots=['小禾二号','小禾','Éva Dev','Dev Éva','Xeva','Writer','すみれ','하늘'].map((name,id)=>({kind:'bot',id:String(id),name}))
const queries=['','小','小禾','禾','eva','é','ev de','dev','ev','WR','れ','하','missing']
for(const word of queries) {
  assert.deepEqual(rankMembers(bots,word),filterComposerMentionTargets(bots,word))
}
console.log('PASS',queries.length,'Rakazo vs Hivebot member lists, including stable ties and accent folding')
const drafts=['请@小|','请@小|禾确认','@小|禾二号 看看','@小|确认','彼は@す|','우리@하|','请@Wr|看一下','@Xe|va','𠀀@小|','a@example|','foo@bar|']
let different=0
for(const draft of drafts) {
  const pos=draft.indexOf('|')
  const text=draft.replace('|','')
  const before=activeComposerTrigger(text,pos,{fileMentions:true})
  const after=roomTrigger(before,text,pos,bots,literalSpans)
  const rakazo=composerMentionQuery(text,pos,pos,bots)
  const bounds=t=>t&&[t.start,t.end,t.query]
  assert.deepEqual(bounds(after),bounds(rakazo),draft)
  if(JSON.stringify(bounds(before))!==JSON.stringify(bounds(after)))different++
  if(!after)continue
  const target=rankMembers(bots,after.query).at(-1)
  const inserted=applyTriggerText(text,after,'@'+target.name+' ')
  const recipients=mentionSpans(inserted.text,bots).map(hit=>hit.bot.id)
  assert.deepEqual(recipients,[target.id])
}
console.log('PASS',drafts.length,'caret cases vs Rakazo, native DS-Bot behavior changed in',different,'cases')
console.log('PASS selected member is the sole DS-Bot recipient in all positive cases')
