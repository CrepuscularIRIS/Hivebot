import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {tmpdir} from 'node:os'
import {pathToFileURL} from 'node:url'
import {DatabaseSync} from 'node:sqlite'
const host=process.argv[3]?pathToFileURL(resolve(process.argv[3])+'/'):new URL('../../../integrations/rakazo/',import.meta.url)
const {pageKit}=await import(new URL('page-kit.mjs',host))
const {pageLibrary}=await import(new URL('reply-pages.mjs',host))
const assets=pathToFileURL(resolve(process.argv[2])+'/')
const home=mkdtempSync(join(tmpdir(),'linked-records-'))
let lib,guard=0,refuse=0
const boot=()=>{lib?.dispose();lib=pageLibrary(home,()=>'',()=>{if(++guard===refuse)throw Error('lease')},pageKit(assets))}
const call=req=>lib.request(req,1)
const cmd=(action,args={})=>call({op:'collections',action,...args})
const create=async name=>(await cmd('create',{name})).id
const open=async(pageId,version=1)=>{
  const args={pageId,expected:version,version}
  const {ticket,document}=await call({...args,op:'collection-view'})
  assert.match(document,/record-details/)
  return {...args,ticket,source:'items'}
}
const get=(id,recordId)=>cmd('record',{id,recordId})
const read=(args,source=args.source)=>call({...args,op:'lists-read',source})
const write=(args,change)=>call({...args,op:'lists-write',change})
const add=async(frame,title,extra={})=>(await write(frame,{kind:'create',values:{title,...extra},clientNonce:'create-'+title})).record.id
const edit=(frame,recordId,values)=>write(frame,{kind:'update',recordId,values})
try{
  boot()
  const a=await create('Launch'), b=await create('People'), c=await create('Other')
  let A=await open(a),B=await open(b)
  const x=await add(A,'Prepare'),y=await add(B,'Robin',{notes:'never-shared'}),z=await add(await open(c),'Unrelated')
  assert.equal(await add(A,'Prepare'),x)
  assert.equal((await get(a,x)).activities.length,1)
  const link={id:a,expected:1,target:b,name:'Owner'}
  const result=await cmd('link-field',link)
  const field=result.items.find(row=>row.id===a).fields.at(-1).id
  await assert.rejects(cmd('link-field',{...link,expected:2}))
  await assert.rejects(read(A))
  A=await open(a,2)
  const before=await get(a,x)
  assert.equal((await read(A)).fields.at(-1).source,'target0')
  assert.deepEqual((await read(A,'target0')).records[0].values,{title:'Robin'})
  await assert.rejects(write({...A,source:'target0'},{kind:'delete',recordId:y}))
  await assert.rejects(edit(A,x,{title:'Bad',[field]:[z]}))
  await assert.rejects(edit(A,x,{[field]:Array(101).fill(y)}))
  assert.deepEqual(await get(a,x),before)
  const updated=await edit(A,x,{[field]:[x,y,y]})
  assert.deepEqual(updated.record.values[field],[y])
  assert.deepEqual((await read(A)).records[0].values[field],[y])
  const expectLinks=async()=>{
    const out=await get(a,x), incoming=await get(b,y)
    assert.deepEqual(out.relations,[{fieldId:field,direction:'outgoing',collectionId:b,recordId:y,collectionName:'People',title:incoming.title}])
    assert.deepEqual(incoming.relations,[{fieldId:field,direction:'incoming',collectionId:a,recordId:x,collectionName:'Launch',title:out.title}])
    return out
  }
  const linked=await expectLinks()
  refuse=guard+3
  await assert.rejects(edit(A,x,{[field]:[]}),/lease/)
  assert.deepEqual(await get(a,x),linked)
  console.log('PASS two-way links, title projection, retries, self filtering, duplicate targets, wrong parent and rollback of scalar + edge + event')
  const custom=async(bindings,mode)=>{
    const text='/* page-sources '+JSON.stringify(bindings)+' */\nexport default function View(){const list=useCollection("tasks");return <Page><RecordTable list={list}/></Page>}'
    const {id:pageId}=await call({op:'new',title:'Launch list',text})
    const args={pageId,version:1,expected:1}
    const {ticket,document}=await call({...args,op:'frame'})
    assert.doesNotMatch(document,/record-details/)
    await call({...args,op:'lists-connect',ticket,mode})
    return {...args,ticket,source:'tasks'}
  }
  const tasks={collection:a,allow:['update']}
  const hidden=await custom({tasks},'edit')
  const limited=await read(hidden)
  assert.equal(limited.fields.at(-1).source,undefined)
  for(const privateValue of [b,y,'never-shared',linked.activities[0].sourceId])assert.ok(!JSON.stringify(limited).includes(privateValue))
  await assert.rejects(edit(hidden,x,{[field]:[y]}))
  const bindings={tasks,staff:{collection:b,fields:['title']}}
  const readonly=await custom(bindings,'read')
  await assert.rejects(edit(readonly,x,{[field]:[]}))
  const shared=await custom(bindings,'edit')
  assert.equal((await read(shared)).fields.at(-1).source,'staff')
  await edit(shared,x,{[field]:[]})
  assert.deepEqual((await get(b,y)).relations,[])
  await edit(shared,x,{[field]:[y]})
  await assert.rejects(lib.fromBot({op:'collections',action:'record',id:b,recordId:y},1,()=>({botId:'chief'})))
  console.log('PASS custom pages need both declarations, selected fields, writable grant and exact action; no managed controls, reverse links, activities or bot access')
  const patch={id:b,recordId:y,expected:1,updatedAt:(await get(b,y)).updatedAt,values:{title:'Robin 2'}}
  await cmd('record-edit',patch)
  await assert.rejects(cmd('record-edit',patch),/changed/)
  assert.equal((await expectLinks()).relations[0].title,'Robin 2')
  const remove={...patch,updatedAt:(await get(b,y)).updatedAt}
  await assert.rejects(cmd('record-delete',remove))
  await cmd('record-delete',{...remove,confirm:true})
  await assert.rejects(get(b,y))
  await assert.rejects(edit(A,x,{[field]:[y]}))
  assert.deepEqual((await get(a,x)).relations,[])
  assert.equal((await read(A)).records[0].values[field],undefined)
  await write(B,{kind:'restore',recordId:y})
  await expectLinks()
  assert.deepEqual((await get(b,y)).activities.map(e=>e.kind),['restore','delete','update','create'])
  await cmd('archive',{id:b,expected:1,archived:true})
  await assert.rejects(read(shared))
  await assert.rejects(read(A))
  assert.deepEqual((await get(a,x)).relations,[])
  const disconnected=await open(a,2)
  assert.equal((await read(disconnected)).records[0].values[field],undefined)
  await cmd('archive',{id:b,expected:2,archived:false})
  await assert.rejects(read(shared))
  await expectLinks()
  boot()
  await assert.rejects(read(A))
  await expectLinks()
  console.log('PASS record edit conflict, confirmed delete, restored links, list archive hides data and invalidates both grants, restart preserves links')
  A=await open(a,2)
  for(let i=0;i<103;i++)await edit(A,x,{notes:String(i)})
  const log=(await get(a,x)).activities
  assert.equal(log.length,100)
  assert.equal(new Set(log.map(e=>e.id)).size,100)
  assert.ok(log.every((e,i)=>!i||e.occurredAt<log[i-1].occurredAt))
  await assert.rejects(cmd('unlink-field',{id:a,expected:2,field}))
  await cmd('unlink-field',{id:a,expected:2,field,confirm:true})
  assert.deepEqual((await get(a,x)).relations,[])
  assert.deepEqual((await get(b,y)).relations,[])
  const db=new DatabaseSync(join(home,'hive-pages.sqlite'),{readOnly:true})
  assert.deepEqual(db.prepare('PRAGMA foreign_key_check').all(),[])
  db.close()
  console.log('PASS newest 100 ordered activities, field removal confirmation, both records retained, no dangling SQLite foreign keys')
}finally{lib?.dispose();rmSync(home,{recursive:true,force:true})}
