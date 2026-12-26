// Pure helpers and query construction from the fixed checkout. No real DB or credentials.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {stripTypeScriptTypes} from 'node:module'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pageLinksAsTitles,pageLink} from '../../../integrations/rakazo/upstream/page-reference.mjs'
import {chatFilter,reachable} from '../../../integrations/rakazo/chat-pages.mjs'
const cwd=resolve(process.argv[2])
const git=(...args)=>execFileSync('git',args,{cwd,encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
const read=path=>readFileSync(resolve(cwd,path),'utf8')
for(const file of ['LICENSE','NOTICE']){
  assert.equal(readFileSync(new URL('../../../integrations/rakazo/upstream/'+file,import.meta.url),'utf8'),read(file))
}
const raw=read('packages/core/src/messages/page-links.ts')
function load(src,names){
  return Function(stripTypeScriptTypes(src).replaceAll('export ','')+'\nreturn {'+names+'}')()
}
const ref=load(raw,'pageLinksAsTitles,pageLink')
const inputs=['[doc](page:abc)','[doc](https://example.org)','\\[a](page:id) [b](page:ok)',
  '\x60[skip](page:aaa)\x60 [take](page:bbb)','> \x60\x60\x60\n> [skip](page:x)\n[take](page:y)',
  '\x7e\x7e\x7e\n[skip](page:a)\n\x7e\x7e\x7e\n[take](page:b)','['.repeat(100000),
  '[a](page:'+'x'.repeat(65)+')','[title](page:p1) [title](page:p1)']
for(const title of ['Roadmap','[v2]','Q1 \\[draft]','中文\n标题','🎨'.repeat(200)]){
  const page={id:'page_1',title}
  assert.equal(ref.pageLink(page),pageLink(page))
  inputs.push(pageLink(page))
}
for(const text of inputs){
  const a=[],b=[]
  assert.equal(ref.pageLinksAsTitles(text),pageLinksAsTitles(text))
  ref.pageLinksAsTitles(text,x=>a.push(x))
  pageLinksAsTitles(text,x=>b.push(x))
  assert.deepEqual(a,b)
}
console.log('PASS upstream pageLink and pageLinksAsTitles,',inputs.length,'cases including escapes, code, Unicode and 100k brackets')
function fn(text,name){
  const start=text.search(new RegExp('export (?:async )?function '+name+'\\('))
  const pos=text.indexOf('\n}',text.indexOf(') {',start))
  assert.ok(pos>start&&start>=0)
  return text.slice(start,pos+2)
}
const source=read('apps/api/src/content/pages.ts')
const {listPages,listChatPagePins}=load('const DEFAULT_LIST_LIMIT=30;const summarySelect=()=>({});\n'+
  fn(source,'listPages')+'\n'+fn(source,'listChatPagePins'),'listPages,listChatPagePins')
const actor={userId:'reader',spaceId:'local'}
const rows=[]
for(const botId of [null,'a','b'])for(const groupId of [null,'X','Y'])rows.push({botId,groupId})
let n=0
for(const input of [{},{botId:'a'},{botId:'b'},{groupId:'X'},{groupId:'X',botId:'a'},{groupId:'X',botId:'b'},{groupId:'Y'}]){
  let pinned,normal,chat
  const db={sidebarPin:{findMany:({where})=>{pinned=where.page;return []}},
    page:{findMany:({where})=>{normal=where;return []}}}
  await listPages(db,actor,input)
  db.page.findMany=({where,orderBy})=>{
    assert.deepEqual(orderBy,[{chatPinnedAt:'desc'},{id:'asc'}])
    chat=where
    return []
  }
  await listChatPagePins(db,actor,input)
  for(const [filter,isPin] of [[pinned,false],[normal,false],[chat,true]]){
    if(filter)for(const key of Object.keys(actor))assert.equal(filter[key],actor[key])
    for(const row of rows){
      const match=!!filter && Object.keys(row).every(key=>!(key in filter)||row[key]===filter[key])
      assert.equal(Boolean(chatFilter(input,isPin)(row)),match)
      n++
    }
  }
}
console.log('PASS upstream pages.list (sidebar and unpinned), pages.chatPins query filters,',n,'cases. Captured predicates only.')
const {chatResourceScope}=load(fn(read('packages/adapters/src/runs/assembly/run-context.ts'),'chatResourceScope'),'chatResourceScope')
let narrower=0
for(const groupId of [null,'X']){
  const scope={...actor,botId:'a',memberUserId:null,groupId}
  const upstream=chatResourceScope(scope)
  for(const row of rows){
    const accepts=upstream.OR.some(clause=>Object.entries(clause).every(([k,v])=>row[k]===v))
    if(reachable(row,scope))assert.equal(accepts,true)
    else if(accepts)narrower++
  }
}
assert.equal(narrower,4)
console.log('GAP 4/18 actor cases narrower: DS keeps the same bot in different chats isolated; remote identity and member-private policy pending.')

// Exercise the upstream parser fixture itself without importing their test suite.
const timing=read('packages/contracts/src/testing/timing.test-support.ts')
const test=read('packages/core/src/messages/page-links.test.ts')
const suite=test.slice(test.indexOf('describe("pageLinksAsTitles"'),test.indexOf('describe("uniquePages"'))
const limits=timing.slice(timing.indexOf('const LIMIT_MS')).replaceAll('export ','')
let assertions=0,slow=0,cases=0
const expect=value=>({
  toBe(expected){assert.equal(value,expected);assertions++},
  toBeLessThan(max){assert.ok(value<max);slow++},
})
const it=(_,run)=>{run();cases++}
it.each=values=>(label,run)=>values.forEach(value=>it(label,()=>run(value)))
Function('describe','it','expect','pageLinksAsTitles',stripTypeScriptTypes(limits+'\n'+suite))(
  (_,run)=>run(),it,expect,pageLinksAsTitles)
assert.ok(cases>=7 && assertions>=17 && slow>=10)
console.log('PASS original pageLinksAsTitles suite via Node assertion adapter:',cases,'cases,',assertions,'output checks,',slow,'timing checks')
