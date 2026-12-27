import {pageLink} from './upstream/page-reference.mjs'
import {DatabaseSync} from 'node:sqlite'
import {randomUUID} from 'node:crypto'
import {openSync,closeSync,lstatSync} from 'node:fs'
import {join} from 'node:path'
import {collectionSchema,collectionPage} from './collections.mjs'
import {pageRunSchema} from './page-routines.mjs'
import {isKit,readerSchema} from './page-kit.mjs'
import {localLinks} from './page-links.mjs'
import {snapshot,pageTitle,editable} from './page-content.mjs'

import {schema,bind,binding,chatFilter,chatPins,setPin,agentOp} from './chat-pages.mjs'

function open(home){
  const file=join(home,'hive-pages.sqlite')
  try { closeSync(openSync(file,'wx',0o600)) }
  catch(e){if(e.code!=='EEXIST')throw e}
  const info=lstatSync(file)
  if(!info.isFile()||info.nlink!==1)throw Error('Unsafe page store')
  const db=new DatabaseSync(file)
  try{
    db.exec('PRAGMA foreign_keys=ON; PRAGMA secure_delete=ON; PRAGMA trusted_schema=OFF;'+
      'CREATE TABLE IF NOT EXISTS pages (id TEXT PRIMARY KEY,version INTEGER NOT NULL,pinned INTEGER NOT NULL,updated INTEGER NOT NULL);'+
      'CREATE TABLE IF NOT EXISTS versions (page TEXT REFERENCES pages ON DELETE CASCADE,version INTEGER,title TEXT NOT NULL,body TEXT NOT NULL,PRIMARY KEY(page,version));'+schema+readerSchema+collectionSchema+pageRunSchema)
    return db
  }catch(err){db.close();throw err}
}

const revision=(db,id,version)=>db.prepare('SELECT title,body FROM versions WHERE page=? AND version=?').get(id,version)
function detail(db,id,version,links,link=false){
  const row=db.prepare('SELECT * FROM pages WHERE id=?').get(id)
  if(!row) throw Error('Page no longer available.')
  const selected=version??row.version
  const v=revision(db,id,selected)
  if(!v) throw Error('Version not found.')
  const blocks=JSON.parse(v.body)
  const chat=binding(db,id)
  return {...row,...chat,chatPinned:chat?.chatPinnedAt!=null,title:v.title,selected,blocks,text:editable(blocks),shared:!!links.url(id),shareUrl:link?links.url(id):null}
}
function append(db,id,v,doc){
  db.prepare('INSERT INTO versions VALUES(?,?,?,?)').run(id,v,doc.title,JSON.stringify(doc.blocks))
  db.prepare('UPDATE pages SET version=?,updated=? WHERE id=?').run(v,Date.now(),id)
}
function save(db,req,doc,check,scope,agentPin,parse) {
  const {op,id}=req
  db.exec('BEGIN IMMEDIATE')
  try{
    if(op==='create'||op==='new'){
      db.prepare('INSERT INTO pages VALUES(?,1,0,?)').run(id,Date.now())
      append(db,id,1,doc)
      if(scope)bind(db,id,scope)
    }else{
      const row=db.prepare('SELECT version FROM pages WHERE id=?').get(id)
      if(!row || row.version!==req.expected) throw Error('Page changed. Reopen it and try again.')
      if(op==='remove')db.prepare('DELETE FROM pages WHERE id=?').run(id)
      else if(op==='pin')setPin(db,id,req.pinned,req.destination)
      else if(op==='edit'||op==='rename'||op==='restore'){
        const v=revision(db,id,op==='restore'?req.version:row.version)
        if(!v)throw Error('Version not found.')
        append(db,id,row.version+1,{
          title:op==='restore'?v.title:pageTitle(req.title),
          blocks:op==='edit'?parse(req.text).blocks:JSON.parse(v.body),
        })
      }else throw Error('Unknown page command')
    }
    if(agentPin!==undefined && op!=='pin')setPin(db,id,agentPin)
    check()
    db.exec('COMMIT')
  }catch(err){db.exec('ROLLBACK');throw err}
}

export function pageLibrary(home,source,guard,kit,runRoutine){
  const parse=kit?.parse??snapshot
  const links=localLinks(guard)
  let closed=false, tail=Promise.resolve()
  async function handle(req,lease,context){
    const scope=context?.()
    if(context && !scope?.botId) throw Error('Invalid page scope.')
    const check=()=>{
      if(closed)throw Error('Host closed')
      guard(lease)
      if(context){
        const active=context()
        if(active.botId!==scope.botId || active.groupId!==scope.groupId)throw Error('Chat changed.')
      }
    }
    check()
    const agentPin=context?req.pin:undefined
    const reply=!context && req.op==='create'?snapshot(await source(req)):null
    check()
    const db=open(home)
    try{
      if(context){
        req=agentOp(db,links,req,scope)
        if(req.result)return req.result
      }
      const {op}=req
      if(kit && !context && typeof op==='string'){
        if(op==='collections'||op.startsWith('lists-'))return kit.lists.request(db,req,check)
        if(op==='collection-view'){
          const view=await kit.frame(db,collectionPage(db,req),req)
          check()
          return view
        }
      }
      const creating=op==='create'||op==='new'
      const id=creating?randomUUID():req.pageId
      if(op==='chatPins')return chatPins(db,req)
      if(op!=='list' && typeof id!=='string')throw Error('Invalid page')
      const doc=op==='new'?{...parse(req.text),title:pageTitle(req.title)}:reply
      if(op==='list'){
        const rows=db.prepare('SELECT p.id,p.version,pinned,updated,title,c.botId,c.groupId,c.chatPinnedAt FROM pages p '+
          'JOIN versions v ON v.page=p.id AND v.version=p.version LEFT JOIN page_chat c ON c.page=p.id '+
          'LEFT JOIN page_order o ON o.page=p.id ORDER BY pinned DESC,CASE WHEN pinned=1 THEN o.position END,updated DESC,p.id DESC').all()
          .filter(chatFilter(req))
        const summary=row=>({...row,chatPinned:row.chatPinnedAt!==null,shared:!!links.url(row.id)})
        if(req.limit===undefined && !req.query && !req.cursor)return rows.map(summary)
        const limit=req.limit??60,query=req.query??''
        if(!Number.isInteger(limit)||limit<1||limit>60||typeof query!=='string'||Array.from(query).length>200)
          throw Error('Invalid page search.')
        const term=query.trim().toLowerCase()
        const found=rows.filter(row=>row.title.toLowerCase().includes(term))
        const at=req.cursor?found.findIndex(row=>row.id===req.cursor)+1:0
        if(req.cursor && !at)throw Error('Page list changed. Refresh it.')
        const items=found.slice(at,at+limit).map(summary)
        return {items,nextCursor:at+limit<found.length?items.at(-1).id:null}
      }
      if(kit&&!context&&typeof op==='string'&&op.startsWith('routine-')){
        const page=detail(db,id,req.version,links)
        if(!runRoutine||!isKit(page)||!kit.routineId(req.routineId))throw Error('Invalid page task.')
        return await runRoutine(db,page,req,check)
      }
      if(kit && !context && (op==='frame'||op==='frame-state')){
        const page=detail(db,id,req.version,links)
        if(op==='frame-state')return kit.save(db,page,req,check)
        const view=await kit.frame(db,page,req)
        check()
        return view
      }
      if(op==='get'){
        const page=detail(db,id,req.version,links,req.link===true)
        if(context)return {pageId:id,title:page.title,version:page.version,source:page.text,sharedByLink:page.shared}
        return page
      }
      if(op==='share'||op==='private'){
        const page=detail(db,id,null,links)
        if(op==='private')links.revoke(id)
        else{
          if(page.version!==req.expected)throw Error('Page changed. Reopen it and try again.')
          if(isKit(page))throw Error('Interactive pages are local to this profile.')
          await links.publish(page,lease)
        }
        return {...page,shared:!!links.url(id),shareUrl:links.url(id)}
      }
      save(db,{...req,id},doc,check,scope,agentPin,parse)
      // A published revision never silently gains new text. Re-share explicitly.
      if(op!=='pin')links.revoke(id)
      if(context){
        const {title,version,pinned}=detail(db,id,null,links)
        return {pageId:id,title,version,pinned:!!pinned,mention:pageLink({title,id})}
      }
      return op==='remove'?{ok:true}:detail(db,id,null,links)
    }finally{db.close()}
  }
  function enqueue(req,lease,context){
    const run=tail.then(()=>handle(req,lease,context))
    tail=run.catch(()=>{})
    return run
  }
  // Only the local host calls this, never a page operation or a model tool.
  let batches=Promise.resolve()
  return {
    // Nested event lookups in page/mention runs must not wait on their own
    // receipt queue. Only synchronous reads and single-row writes are allowed.
    withEventRows(work){
      if(closed)throw Error('Host closed')
      const db=open(home)
      try{return work(db)}finally{db.close()}
    },
    withReceipts(work){
      const run=batches.then(async()=>{
        if(closed)throw Error('Host closed')
        const db=open(home)
        try{return await work(db)}finally{db.close()}
      })
      batches=run.catch(()=>{})
      return run
    },
    request:(req,lease)=>enqueue(req,lease),
    fromBot:(args,lease,context)=>enqueue(args,lease,context),
    dispose(){closed=true;links.dispose();kit?.dispose()},
  }
}
