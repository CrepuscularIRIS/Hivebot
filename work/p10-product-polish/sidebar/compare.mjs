// Execute the pinned grouping and reorder functions against the real desktop selector.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {stripTypeScriptTypes} from 'node:module'
import {tmpdir} from 'node:os'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'

const [ref,ds] = process.argv.slice(2).map(p => resolve(p))
for (const [repo,id] of [[ref,'ed5775f18219387c9f31d97cae4e241a1c96ea2e'],[ds,'e818174f1d48b06150989ee21239c2ed5bf05e66']]) {
  const git = (...args) => execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
  assert.equal(git('rev-parse','HEAD'),id)
  assert.equal(git('status','--porcelain'),'')
}
const src = readFileSync(join(ref,'packages/core/src/bots/bot-sections.ts'),'utf8')
const start = src.indexOf('export type BotListSection')
assert.ok(start>0)
const js = stripTypeScriptTypes(src.slice(start))
const {groupBotsForSidebar,reorderBotTo} = await import('data:text/javascript;base64,'+Buffer.from(js).toString('base64'))
const tmp = mkdtempSync(join(tmpdir(),'hive-order-'))
try {
  execFileSync('python',['-B','-c',`
from pathlib import Path
import sys, shutil
sys.path.insert(0,'integrations/rakazo')
import build, sidebar
orig, stage = map(Path,sys.argv[1:])
for folder in ['src','test']:
    shutil.copytree(orig/'ds-bot'/folder, stage/folder)
shutil.copy(orig/'ds-bot/package.json',stage)
c = stage/'src/client'
build.patch_client(c)
build.patch_inbox(c)
sidebar.patch(c,build.change)
`,ds,tmp])
  const {visibleSidebarTargets} = await import(pathToFileURL(join(tmp,'src/client/shortcuts-model.js')))
  const {reorderIdList} = await import(pathToFileURL(join(tmp,'src/shared/conversation-order.js')))
  const sections = [{id:'a',name:'Alpha'},{id:'b',name:'Beta'}]
  const ids = bots => bots.map(b=>b.id)
  const simple = [{id:'Recent',createdAt:4,sectionId:null,pinned:false},
    {id:'Pinned',createdAt:2,sectionId:'a',pinned:true}]
  const embedded = ids(visibleSidebarTargets({bots:simple,sections}))
  assert.deepEqual(embedded,['Recent','Pinned'])
  for (const bridge of ['localDesk','rakazo']) {
    globalThis.dsBotApp = {[bridge]:()=>{}}
    const actual = ids(visibleSidebarTargets({bots:simple,sections}))
    assert.deepEqual(actual,['Pinned','Recent'])
    console.log('PASS',bridge,'embedded',embedded,'desktop',actual)
    let count = 0
    for (let mask=0; mask<32; mask++) {
      const bots = ['a','b',null,'a','removed'].map((sectionId,i)=>({
        id:String(i),pinned:Boolean(mask & (1<<i)),sectionId,createdAt:10-i,
      }))
      for (let fold=0; fold<4; fold++) {
        const folds = {a:Boolean(fold&1),b:Boolean(fold&2)}
        const expected = groupBotsForSidebar(bots,sections,{includeEmptySections:true})
          .filter(group=>!folds[group.key.replace('section:','')]).flatMap(group=>ids(group.bots))
        assert.deepEqual(ids(visibleSidebarTargets({bots,sections},{},null,folds)),expected)
        count++
      }
    }
    console.log('PASS',bridge,count,'pin / fold combinations with orphan and unassigned chats')
  }
  const bots = Array.from({length:5},(_,i)=>({id:String(i),pinOrder:i,pinned:true,sectionId:i%2?'a':'b'}))
  for (const {id:a} of bots) for (const {id:b} of bots) for (const side of ['before','after']) {
    const expected = ids(reorderBotTo(bots,a,b,side))
    const next = reorderIdList(ids(bots),a,b,side) ?? ids(bots)
    assert.deepEqual(next,expected)
    const ranked = bots.map(x=>({...x,pinOrder:next.indexOf(x.id)}))
    assert.deepEqual(ids(visibleSidebarTargets({bots:ranked,sections})),expected)
  }
  console.log('PASS 50 pinned before/after cases including self drops and adjacent no-ops')
} finally {
  rmSync(tmp,{recursive:true,force:true})
}
