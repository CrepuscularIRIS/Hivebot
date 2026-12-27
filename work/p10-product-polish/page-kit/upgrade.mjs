// Check both staged hosts with a disposable SQLite profile only.
import {mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const load=(dir,name)=>import(pathToFileURL(resolve(dir,'resources/app/node_modules/ds-bot/src/host/'+name+'.mjs')))
const [before,after]=process.argv.slice(2)
const [old,current,{pageKit}]=await Promise.all([load(before,'reply-pages'),load(after,'reply-pages'),load(after,'page-kit')])
const home=mkdtempSync(join(tmpdir(),'page-kit-'))
const source=readFileSync(new URL('release.jsx',import.meta.url),'utf8').trim()
let lib
const switchTo=host=>{
  lib?.dispose()
  lib=host.pageLibrary(home,()=>{},()=>{},host===current?pageKit():undefined)
}
const act=args=>lib.fromBot(args,null,()=>({botId:'nova',groupId:null}))
try{
  switchTo(old)
  const {pageId}=await act({title:'Campaign',source:'Milestones',pin:true})
  switchTo(current)
  assert.equal((await act({pageId})).source,'Milestones')
  await act({pageId,version:1,source})
  const base={pageId,expected:2}
  await lib.request({...base,op:'frame-state',values:{draft:'reader-only'}})
  switchTo(old)
  const previous=await lib.request({op:'get',pageId})
  assert.equal(previous.text,source)
  assert.ok(previous.pinned)
  assert.equal((await lib.request({op:'get',pageId,version:1})).text,'Milestones')
  assert.doesNotMatch(JSON.stringify(previous),/reader-only/)
  await assert.rejects(lib.request({...base,op:'frame'}))
  switchTo(current)
  const viewer=await lib.request({...base,op:'frame'})
  assert.match(viewer.document,/reader-only/)
  assert.doesNotMatch(JSON.stringify(await act({pageId})),/reader-only/)
  console.log('PASS page-ask -> page-kit -> page-ask -> page-kit, both versions retained, rollback inert, private state restored without exposing it to the bot')
}finally{lib?.dispose();rmSync(home,{recursive:true,force:true})}
