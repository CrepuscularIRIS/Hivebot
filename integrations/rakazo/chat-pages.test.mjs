import test from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {DatabaseSync} from 'node:sqlite'
import {pageLibrary} from './reply-pages.mjs'
import {agentScope} from './chat-pages.mjs'

function setup(t){
  const home=mkdtempSync(join(tmpdir(),'chat-pages-'))
  t.after(()=>rmSync(home,{recursive:true,force:true}))
  const start=()=>{
    const lib=pageLibrary(home,async()=>'Reply snapshot',()=>{})
    t.after(()=>lib.dispose())
    const bot=(botId,groupId=null)=>args=>lib.fromBot(args,null,()=>({botId,groupId}))
    return {lib,bot,call:(op,arg={})=>lib.request({op,...arg})}
  }
  return {...start(),start,home}
}
const doc={title:'Milestones',source:'Launch notes'}
test('only live DSH team agents have a scope, not tasks, removed members, old sessions or IM groups',()=>{
  const rt={groupOwners:new Map([['g',{roomId:'a',botId:'lead'}]]),taskOwners:new Map([['task',true]]),
    chatOwners:new Map([['s','lead'],['old','lead'],['task','lead']]),chatOf:()=> 's',botOf:id=>id==='lead',
    roomOf:()=>({members:['lead']})}
  assert.deepEqual(agentScope(rt,'s'),{groupId:null,botId:'lead'})
  assert.deepEqual(agentScope(rt,'g'),{groupId:'a',botId:'lead'})
  for(const key of ['missing','old','task'])assert.throws(()=>agentScope(rt,key))
  rt.roomHasImOrigin=()=>true
  assert.throws(()=>agentScope(rt,'g'))
  rt.roomHasImOrigin=()=>false
  rt.roomOf=()=>({members:[]})
  assert.throws(()=>agentScope(rt,'g'))
})

test('page ownership comes only from agent context, no standalone or cross-chat disclosure',async t=>{
  const {bot,call}=setup(t)
  const dm=bot('nova'), group=bot('nova','a'), peer=bot('lead','a')
  const a=await dm(doc),b=await group(doc),c=await peer(doc)
  const privatePage=await call('create',{botId:'nova',groupId:'a',scope:{botId:'nova'}})
  for(const id of [privatePage.id,a.pageId]){
    for(const act of [group,peer,bot('nova','b'),bot('other')]){
      await assert.rejects(act({pageId:id}),/unavailable/)
      await assert.rejects(act({...doc,pageId:id,version:1}),/unavailable/)
    }
  }
  await assert.rejects(dm({pageId:privatePage.id}),/unavailable/)
  await assert.rejects(dm({pageId:b.pageId}),/unavailable/)
  for(const field of ['botId','groupId','approvedVersion','visibility','op','destination'])
    await assert.rejects(group({...doc,[field]:true}),/Unsupported/)
  assert.equal((await peer({pageId:b.pageId})).source,doc.source)
  assert.equal((await group({list:true})).pages.length,2)
  for(const [filter,ids] of [[{botId:'nova'},[a.pageId]],[{groupId:'a'},[b.pageId,c.pageId]],
    [{groupId:'a',botId:'nova'},[b.pageId]],[{groupId:'b'},[]]]){
    const rows=await call('list',filter)
    assert.deepEqual(rows.map(p=>p.id).sort(),ids.sort())
  }
  assert.deepEqual(await call('chatPins'),[])
  await assert.rejects(call('pin',{pageId:privatePage.id,pinned:true,expected:1,destination:'chat'}),/no chat/)
})

test('both pin destinations are independent, ordered, idempotent and durable through rename and restart',async t=>{
  const {bot,call,start,lib}=setup(t)
  const act=bot('n','r'), first=await act({...doc,pin:true}),second=await act({...doc,title:'B'})
  const pin=(a,destination,pinned=true)=>call('pin',{pageId:a.pageId,expected:1,pinned,destination})
  await pin(second,'sidebar')
  await pin(first,'chat')
  await pin(second,'chat')
  await pin(first,'chat')
  await assert.rejects(pin(first,'invalid'))
  assert.deepEqual((await call('list')).map(x=>x.id),[first.pageId,second.pageId])
  await pin(first,'sidebar',false)
  assert.equal((await call('get',{pageId:first.pageId})).chatPinned,true)
  await act({pageId:second.pageId,version:1,title:'New B'})
  lib.dispose()
  const copy=start()
  const pins=()=>copy.call('chatPins',{groupId:'r'})
  assert.deepEqual(await pins(),[{id:second.pageId,title:'New B'},{id:first.pageId,title:doc.title}])
  assert.deepEqual(await copy.call('chatPins',{botId:'n'}),[])
  await copy.call('remove',{pageId:second.pageId,expected:2})
  assert.equal((await pins()).length,1)
  await copy.call('pin',{pageId:first.pageId,pinned:false,expected:1,destination:'chat'})
  assert.deepEqual(await pins(),[])
})

test('model edit requires current revision, never leaks a share URL or silently edits a shared page',async t=>{
  const {bot,call,lib}=setup(t)
  const act=bot('nova')
  const {pageId}=await act(doc)
  const link=await call('share',{pageId,expected:1})
  assert.ok(link.shareUrl)
  const result=await act({pageId})
  assert.ok(result.sharedByLink && !JSON.stringify(result).includes(link.shareUrl))
  const edit={pageId,source:'new',version:1}
  await assert.rejects(act(edit),/Revoke/)
  assert.equal((await fetch(link.shareUrl)).status,200)
  await call('private',{pageId})
  assert.equal((await act(edit)).version,2)
  await assert.rejects(act(edit),/current/)
  let calls=0
  await assert.rejects(lib.fromBot(doc,null,()=>({botId:++calls>2?'other':'nova',groupId:null})),/changed/)
  assert.equal((await call('list')).length,1)
})

test('adds scope tables without changing the v1 schema and reads snapshots on a legacy connection',async t=>{
  const {home,bot,call}=setup(t)
  const file=join(home,'hive-pages.sqlite')
  const old=new DatabaseSync(file)
  old.exec("CREATE TABLE pages(id TEXT PRIMARY KEY,version INTEGER NOT NULL,pinned INTEGER NOT NULL,updated INTEGER NOT NULL);"+
    "CREATE TABLE versions(page TEXT REFERENCES pages ON DELETE CASCADE,version INTEGER,title TEXT NOT NULL,body TEXT NOT NULL,PRIMARY KEY(page,version));"+
    "INSERT INTO pages VALUES('prior',1,1,1);")
  old.prepare("INSERT INTO versions VALUES('prior',1,'Legacy',?)").run(JSON.stringify([{kind:'text',text:'private'}]))
  old.close()
  assert.equal((await call('get',{pageId:'prior'})).text,'private')
  await assert.rejects(bot('nova')({pageId:'prior'}),/unavailable/)
  const {pageId}=await bot('nova')(doc)
  const legacy=new DatabaseSync(file)
  try {
    assert.equal(legacy.prepare('SELECT count(*) AS n FROM pages').get().n,2)
    assert.equal(legacy.prepare('SELECT title FROM versions WHERE page=?').get(pageId).title,doc.title)
    legacy.exec("INSERT INTO pages VALUES('legacy-created',1,0,2)")
  }finally{legacy.close()}
})

test('page references preserve escaped titles and skip Markdown examples and fenced code',async()=>{
  const {pageLink,pageLinksAsTitles}=await import('./upstream/page-reference.mjs')
  const row={title:'Q1 [draft] \\ reports',id:'p_1'}
  const link=pageLink(row)
  assert.equal(pageLinksAsTitles(link),row.title)
  for(const code of ['\\[label](page:p)','\x60'+link+'\x60','~~~\n'+link+'\n~~~','> ~~~\n> '+link]){
    const ids=[]
    const text=code+'\n\n'+link
    const rendered=pageLinksAsTitles(text,page=>{ids.push(page.id);return page.title})
    assert.equal(rendered,code+'\n\n'+row.title)
    assert.deepEqual(ids,[row.id])
  }
})
