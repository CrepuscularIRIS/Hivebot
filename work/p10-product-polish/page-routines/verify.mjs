// Real pinned compiler, viewer, host gateway and SQLite, with a recording
// schedule service. Pass the installed host folders to check both versions.
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {DatabaseSync} from 'node:sqlite'
import {pathToFileURL} from 'node:url'
const home=mkdtempSync(join(tmpdir(),'page-actions-'))
const assets=pathToFileURL(resolve(process.argv[2])+'/')
const load=(dir,name)=>import(dir?pathToFileURL(resolve(dir,name+'.mjs')):'../../../integrations/rakazo/'+name+'.mjs')
const host=process.argv[3],previous=process.argv[4]
const {pageRoutines}=await load(host,'page-routines')
const id='schedule-0a1c79a5-9f8a-41e1-9583-b208d2ed7b9b'
const source='export default function App(){return <Page title="Review"><RunRoutineButton label="Review" routineId="'+id+'" /></Page>}'
const calls=[]
const task={id,title:'Review',prompt:'NEVER IN THE FRAME',target:{kind:'session',sessionId:'session'},status:'active'}
const service={run:async args=>{calls.push(args);return task}}
const bot={name:'Lead',id:'lead'}
const rt={botOf:id=>id===bot.id?bot:null,chatOf:()=> 'session',chatOwners:new Map([['session',bot.id]]),groupVaultMask:()=>undefined}
let library
const open=async(old=false)=>{
  library?.dispose()
  const root=old?previous:host
  const {pageLibrary}=await load(root,'reply-pages')
  const {pageKit}=await load(root,'page-kit')
  const actions=pageRoutines(rt,()=>service,async key=>key===id?task:undefined)
  library=pageLibrary(home,async()=>null,()=>{},pageKit(old?undefined:assets),
    (db,page,req,check)=>actions(db,page,req,check,s=>s))
}
const request=req=>library.request(req,1)
const create=async(groupId=null)=>library.fromBot({title:'Review',source},1,()=>({botId:bot.id,groupId}))
const enabled=async(pageId,expected,version=expected)=>{
  const frame=await request({op:'frame',pageId,version,expected})
  assert.ok(!frame.document.includes(task.prompt))
  return /<html[^>]* data-run-routine\b/.test(frame.document)
}
try{
  await open(!!previous)
  const {pageId}=await create()
  if(previous){
    assert.equal(await enabled(pageId,1),false)
    await open()
  }
  const action={pageId,version:1,expected:1,routineId:id}
  const preview=overrides=>request({op:'routine-preview',...action,...overrides})
  assert.equal(await enabled(pageId,1),true)
  const group=await create('room')
  const note=await request({op:'new',title:'Home',text:source})
  for(const key of [group.pageId,note.id]){
    assert.equal(await enabled(key,1),false)
    await assert.rejects(preview({pageId:key}))
  }
  for(const key of [null,[],42,'','bad/key','test?','j'.repeat(129)])await assert.rejects(preview({routineId:key}))
  await assert.rejects(request({op:'share',pageId,expected:1}))
  console.log('PASS current private bot page only, no task prompt in viewer, invalid IDs, groups, standalone pages and sharing denied')
  const send=({revision,clientNonce},overrides={})=>request({...action,op:'routine-run',revision,clientNonce,confirm:true,...overrides})
  const stale=await preview()
  await request({op:'rename',pageId,expected:1,title:'Edited'})
  await assert.rejects(send(stale))
  assert.equal(await enabled(pageId,2,1),false)
  await assert.rejects(preview())
  assert.equal(calls.length,0)
  console.log('PASS stale page confirmation rejected, historical frame button disabled')
  action.version=action.expected=2
  const confirmed=await preview()
  const both=await Promise.all([send(confirmed),send(confirmed)])
  assert.deepEqual(both,[{delivered:true},{delivered:true}])
  assert.deepEqual(calls,[{id}])
  if(previous){
    await open(true)
    assert.equal(await enabled(pageId,2),false)
    await request({op:'rename',pageId,expected:2,title:'Rollback'})
    console.log('PASS old host can reopen and edit after rollback, page action disabled')
  }
  await open()
  assert.deepEqual(await send(confirmed),{delivered:true})
  assert.deepEqual(calls,[{id}])
  const current=await request({op:'get',pageId})
  assert.equal(current.title,previous?'Rollback':'Edited')
  const db=new DatabaseSync(join(home,'hive-pages.sqlite'),{readOnly:true})
  const saved=()=>db.prepare('SELECT * FROM page_runs').all()
  try{
    assert.equal(saved().length,1)
    assert.ok(!JSON.stringify(saved()).includes(task.prompt))
    await request({op:'remove',pageId,expected:current.version})
    assert.equal(saved().length,0)
  }finally{db.close()}
  console.log('PASS concurrent duplicate and restart use one dispatch, saved receipt contains no prompt, deletion removes the receipt')
}finally{library?.dispose();rmSync(home,{recursive:true,force:true})}
