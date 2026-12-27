// Exercise the actual compiler and storage implementation. No account, secrets or model.
import {strict as assert} from 'node:assert'
import {mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {tmpdir} from 'node:os'
import {pathToFileURL} from 'node:url'
import {DatabaseSync} from 'node:sqlite'
import {pageKit} from '../../../integrations/rakazo/page-kit.mjs'
import {pageLibrary} from '../../../integrations/rakazo/reply-pages.mjs'

const home=mkdtempSync(join(tmpdir(),'kit-check-'))
const assets=pathToFileURL(resolve(process.argv[2])+'/')
const source=readFileSync(new URL('release.jsx',import.meta.url),'utf8').trim()
let guard=true,kit,lib
const bot=args=>lib.fromBot(args,1,()=>({botId:'nova',groupId:null}))
const request=req=>lib.request(req,1)
const open=()=>{
  kit=pageKit(assets)
  lib=pageLibrary(home,async()=>source,()=>{assert.ok(guard,'lease')},kit)
}
try{
  open()
  const {pageId}=await bot({title:'Release',source})
  const base={pageId,expected:1}
  const read=()=>request({...base,op:'get'})
  const frame=(args={})=>request({...base,op:'frame',...args})
  const save=(values,args={})=>request({...base,op:'frame-state',values,...args})
  const page=await read()
  assert.equal(page.blocks[0].kit,true)
  assert.equal(kit.canAsk(page,{frameQuestion:'ask-1',text:'What day?'}),true)
  assert.equal(kit.canAsk(page,{frameQuestion:'',text:'What day?'}),false)
  assert.equal(kit.canAsk({...page,botId:null},{frameQuestion:'q',text:'ok'}),false)
  await assert.rejects(bot({title:'Bad',source:'import fs from "node:fs";'+source}),/Page Kit/)
  const copy=await request({op:'create'})
  await assert.rejects(frame({pageId:copy.id}))
  await assert.rejects(request({...base,op:'share'}))
  const {url,ask,document}=await frame()
  assert.equal(ask,true)
  assert.match(document,/RakazoPage.mount/)
  assert.match(url,/^http:\/\/127\.0\.0\.1:\d+\/viewer\/[\w-]{32}$/)
  assert.equal((await fetch(url)).status,404)
  console.log('PASS actual validation, blocked import, no activation in reply snapshots, no public share or direct shell access')
  await save({note:'private-reader-value',period:'Week'})
  await Promise.all([save({q:'Tomorrow?'}),save({period:'Month'})])
  assert.doesNotMatch(JSON.stringify(await bot({pageId})),/private-reader-value/)
  await assert.rejects(bot({pageId,op:'frame'}))
  await assert.rejects(save({'bad name':'discard'}))
  await assert.rejects(save({big:'x'.repeat(65536)}))
  await assert.rejects(save(Object.fromEntries(Array.from({length:101},(_,i)=>['n'+i,i]))))
  await assert.rejects(save({nested:[[[[[[[[1]]]]]]]]}))
  guard=false
  await assert.rejects(save({period:'discard'}),/lease/)
  guard=true
  const current=()=>new DatabaseSync(join(home,'hive-pages.sqlite'),{readOnly:true})
  function saved(){
    const db=current()
    try{return Object.fromEntries(JSON.parse(db.prepare('SELECT entries FROM kit_reader WHERE page=?').get(pageId)?.entries??'[]'))}
    finally{db.close()}
  }
  assert.deepEqual(saved(),{note:'private-reader-value',q:'Tomorrow?',period:'Month'})
  await bot({pageId,version:1,source:source.replace('Release report','Updated report')})
  await assert.rejects(save({note:'stale'}))
  base.expected=2
  await assert.rejects(save({note:'stale'},{version:1}))
  const old=await frame({version:1})
  assert.equal(old.ask,false)
  assert.doesNotMatch(old.document,/private-reader-value/)
  const latest=await frame()
  assert.match(latest.document,/private-reader-value/)
  assert.match(latest.document,/Updated report/)
  console.log('PASS new version retained reader state, old version read-only, bot cannot access values, concurrent merge and lease checks')
  lib.dispose()
  open()
  assert.equal(saved().period,'Month')
  await save(Object.fromEntries(Array.from({length:100},(_,i)=>['n'+i,i])))
  await save({n0:42,last:1})
  assert.equal(saved().n0,42)
  assert.equal(saved().n1,undefined)
  assert.equal(Object.keys(saved()).length,100)
  await save({big:'x'.repeat(48000)})
  await save({newer:'y'.repeat(33000)})
  assert.equal(saved().big,undefined)
  assert.equal(saved().newer.length,33000)
  await request({...base,op:'remove'})
  assert.deepEqual(saved(),{})
  console.log('PASS restart, 100 key and 64 KiB limits with oldest untouched eviction, deletion cascade')
}finally{lib?.dispose();rmSync(home,{recursive:true,force:true})}
