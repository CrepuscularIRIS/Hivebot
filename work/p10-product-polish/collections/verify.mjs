// Exercise actual staged Rakazo contracts and the same SQLite library as the desktop.
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {tmpdir} from 'node:os'
import {pathToFileURL} from 'node:url'
const host=process.argv[3]?pathToFileURL(resolve(process.argv[3])+'/'):new URL('../../../integrations/rakazo/',import.meta.url)
const {pageKit}=await import(new URL('page-kit.mjs',host))
const {pageLibrary}=await import(new URL('reply-pages.mjs',host))

const assets=pathToFileURL(resolve(process.argv[2])+'/')
const home=mkdtempSync(join(tmpdir(),'lists-'))
let lib,checks=0,fail=0
const launch=()=>{lib=pageLibrary(home,()=>'',()=>{if(++checks===fail)throw Error('lease')},pageKit(assets))}
const call=req=>lib.request(req,1)
const cmd=(action,args={})=>call({op:'collections',action,...args})
const page=(id,v=1)=>({pageId:id,version:v,expected:v})
const open=async(id,v=1)=>{
  const args=page(id,v)
  const view=await call({...args,op:'collection-view'})
  assert.match(view.document,/data-lists/)
  return {...args,ticket:view.ticket,source:'items'}
}
const fetchRows=(base,extra={})=>call({...base,op:'lists-read',...extra})
const change=(base,change)=>call({...base,op:'lists-write',change})
const tick=base=>call({...base,op:'lists-follow'})
const create=(base,nonce,values)=>change(base,{kind:'create',clientNonce:'request-'+nonce,values})
try{
  launch()
  await assert.rejects(cmd('create',{name:' '}))
  const {id,items}=await cmd('create',{name:'Release',date:true})
  assert.equal(items[0].fields.length,4)
  const another=await cmd('create',{name:'No status',status:false,lang:'zh'})
  assert.deepEqual(another.items.find(i=>i.id===another.id).fields.map(f=>f.name),['标题','备注'])
  const own=await open(id),other=await open(another.id)
  await assert.rejects(fetchRows({...own,pageId:another.id}))
  await assert.rejects(fetchRows({...own,source:'__proto__'}))
  await assert.rejects(create(own,'empty',{}),/required/)
  await assert.rejects(create(own,'bad',{title:'x',status:'unknown'}),/one of/)
  await assert.rejects(create(own,'bad',{title:'x',due:'2026-02-29'}),/date/)
  const token=await tick(own)
  const fields={title:'Launch',notes:'not exposed',due:'2026-03-01',status:'In progress'}
  const {record}=await create(own,1,fields)
  const recordId=record.id
  assert.equal(record.values.status,'in_progress')
  assert.deepEqual(await create(own,1,{title:'duplicate'}),{record})
  assert.notEqual(await tick(own),token)
  await assert.rejects(change(other,{kind:'delete',recordId}))
  assert.equal((await fetchRows(other)).records.length,0)
  console.log('PASS upstream default fields, invalid dates, required fields, status labels, retry deduplication and list isolation')
  const source=`/* page-sources {"tasks":{"collection":"`+id+`","fields":["title"],"allow":["update","delete"]}} */
export default function App(){const list=useCollection("tasks");return <Page><RecordTable list={list}/></Page>}`
  const saved=await call({op:'new',title:'Shared tasks',text:source})
  const frame=async()=>{
    const args=page(saved.id)
    const {ticket,sources}=await call({...args,op:'frame'})
    assert.deepEqual(sources[0].fields.map(f=>f.id),['title'])
    return {...args,ticket,source:'tasks'}
  }
  const reader=await frame()
  await assert.rejects(fetchRows(reader),/Connect/)
  await call({...reader,op:'lists-connect',mode:'read'})
  const projected=await fetchRows(reader)
  assert.deepEqual(projected.can,[])
  assert.deepEqual(projected.records[0].values,{title:'Launch'})
  await assert.rejects(change(reader,{kind:'delete',recordId}),/allowed/)
  await assert.rejects(call({...reader,op:'lists-connect',mode:'edit'}))
  await call({...reader,op:'lists-close'})
  await assert.rejects(tick(reader))
  const editor=await frame()
  await call({...editor,op:'lists-connect',mode:'edit'})
  await assert.rejects(create(editor,1,{title:'no'}))
  const update=values=>change(editor,{kind:'update',values,recordId})
  await assert.rejects(update({notes:'hidden'}))
  await update({title:'Final'})
  assert.equal((await fetchRows(own)).records[0].values.notes,fields.notes)
  await change(editor,{kind:'delete',recordId})
  assert.deepEqual((await fetchRows(own)).records,[])
  await change(editor,{kind:'restore',recordId})
  assert.equal((await fetchRows(own)).records[0].values.title,'Final')
  await call({op:'rename',...page(saved.id),title:'Next'})
  await assert.rejects(fetchRows(editor))
  assert.equal((await call({op:'frame',...page(saved.id,2),version:1})).ticket,undefined)
  await assert.rejects(lib.fromBot({op:'collections',action:'list'},1,()=>({botId:'b'})))
  console.log('PASS explicit consent, no privilege escalation, narrow field reads and writes, delete/restore, disconnect, stale frame and bot rejection')
  fail=checks+3
  await assert.rejects(change(own,{kind:'delete',recordId}),/lease/)
  assert.equal((await fetchRows(own)).records.length,1)
  // Advance only this test process's rate-limit clock. Use the real write path for all rows.
  const clock=Date.now
  let now=clock()
  try{
    Date.now=()=>now
    for(let i=0;i<502;i+=120){
      now+=60001
      await Promise.all(Array.from({length:Math.min(120,502-i)},(_,j)=>create(own,i+j+5,{title:'Line '+(i+j)})))
      if(i===0)await assert.rejects(create(own,'denied',{title:'Excess'}),/Too many/)
    }
  }finally{Date.now=clock}
  const first=await fetchRows(own)
  const next=await fetchRows(own,{cursor:first.nextCursor})
  assert.equal(first.records.length,500)
  assert.equal(first.nextCursor,first.records.at(-1).createdAt+'_'+first.records.at(-1).id)
  assert.equal(next.records.length,3)
  assert.equal(new Set([...first.records,...next.records].map(r=>r.id)).size,503)
  assert.equal(next.nextCursor,null)
  assert.equal((await fetchRows(other,{cursor:first.nextCursor})).records.length,0)
  await assert.rejects(fetchRows(other,{cursor:'broken'}),/cursor/)
  await assert.rejects(fetchRows(other,{cursor:'invalid_day'}),/cursor/)
  await cmd('pin',{id,expected:1,pinned:true})
  lib.dispose()
  launch()
  await assert.rejects(tick(own))
  assert.equal((await cmd('list'))[0].pinned,1)
  const after=await open(id)
  await cmd('rename',{id,expected:1,name:'Handoff'})
  await assert.rejects(tick(after))
  await assert.rejects(cmd('archive',{id,expected:1,archived:true}))
  const last=await open(id,2)
  await cmd('archive',{id,expected:2,archived:true})
  await assert.rejects(open(id,3))
  await assert.rejects(tick(last))
  await cmd('archive',{id,expected:3,archived:false})
  await assert.rejects(tick(last))
  assert.equal((await cmd('list')).find(item=>item.id===id).size,503)
  assert.equal((await fetchRows(await open(id,4))).name,'Handoff')
  console.log('PASS lease rollback, 120 write limit, concurrent writes, 503 distinct records across cursor boundary, pin and restart, rename, archive/restore without reviving old grants')
}finally{lib?.dispose();rmSync(home,{recursive:true,force:true})}
