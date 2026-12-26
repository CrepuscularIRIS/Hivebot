// Use both installed hosts with one disposable home. No user profile or credentials.
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'

const moduleOf=path=>import(pathToFileURL(resolve(path,'resources/app/node_modules/ds-bot/src/host/reply-pages.mjs')))
const [old,current]=await Promise.all(process.argv.slice(2,4).map(moduleOf))
const home=mkdtempSync(join(tmpdir(),'hive-pages-rollback-'))
const connect=m=>m.pageLibrary(home,async()=>'Private document',()=>{})
const act=(lib,args)=>lib.fromBot(args,null,()=>({botId:'nova',groupId:null}))
let library
try{
  library=connect(old)
  const before=await library.request({op:'create'})
  await library.request({op:'edit',pageId:before.id,expected:1,text:'Retain me',title:'Legacy'})
  await library.request({op:'pin',pageId:before.id,expected:2,pinned:true})
  library.dispose()
  library=connect(current)
  assert.equal((await library.request({op:'get',pageId:before.id})).text,'Retain me')
  await assert.rejects(act(library,{pageId:before.id}),/unavailable/)
  const {pageId}=await act(library,{title:'Metrics',source:'Friday',pin:true})
  await library.request({op:'pin',destination:'chat',pinned:true,pageId,expected:1})
  console.log('PASS old -> new: legacy v2 intact, agent cannot read it, both pin targets saved')
  library.dispose()
  library=connect(old)
  assert.equal((await library.request({op:'list'})).filter(p=>p.pinned).length,2)
  assert.equal((await library.request({op:'get',pageId})).text,'Friday')
  assert.equal((await library.request({op:'get',pageId:before.id,version:1})).text,'Private document')
  await library.request({op:'new',title:'Standalone',text:'Keep private'})
  console.log('PASS new -> old: both titles and sidebar pins readable, v1 intact; old UI lacks chat visibility labels')
  library.dispose()
  library=connect(current)
  const visible=await act(library,{list:true})
  assert.deepEqual(visible.pages.map(p=>p.pageId),[pageId])
  assert.deepEqual(await library.request({op:'chatPins',botId:'nova'}),[{id:pageId,title:'Metrics'}])
  assert.equal((await library.request({op:'list'})).length,3)
  console.log('PASS old -> new again: original chat binding restored, both standalone pages hidden from the bot')
}finally{library?.dispose();rmSync(home,{recursive:true,force:true})}
