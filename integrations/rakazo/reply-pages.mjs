import {DatabaseSync} from 'node:sqlite'
import {randomUUID} from 'node:crypto'
import {openSync,closeSync,lstatSync} from 'node:fs'
import {join} from 'node:path'
import {localLinks} from './page-links.mjs'
import {snapshot,pageTitle,editable} from './page-content.mjs'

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
      'CREATE TABLE IF NOT EXISTS versions (page TEXT REFERENCES pages ON DELETE CASCADE,version INTEGER,title TEXT NOT NULL,body TEXT NOT NULL,PRIMARY KEY(page,version));')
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
  return {...row,title:v.title,selected,blocks,text:editable(blocks),shared:!!links.url(id),shareUrl:link?links.url(id):null}
}
function append(db,id,v,doc){
  db.prepare('INSERT INTO versions VALUES(?,?,?,?)').run(id,v,doc.title,JSON.stringify(doc.blocks))
  db.prepare('UPDATE pages SET version=?,updated=? WHERE id=?').run(v,Date.now(),id)
}
function save(db,req,doc,check) {
  const {op,id}=req
  db.exec('BEGIN IMMEDIATE')
  try{
    if(op==='create'||op==='new'){
      db.prepare('INSERT INTO pages VALUES(?,1,0,?)').run(id,Date.now())
      append(db,id,1,doc)
    }else{
      const row=db.prepare('SELECT version FROM pages WHERE id=?').get(id)
      if(!row || row.version!==req.expected) throw Error('Page changed. Reopen it and try again.')
      if(op==='remove')db.prepare('DELETE FROM pages WHERE id=?').run(id)
      else if(op==='pin' && typeof req.pinned==='boolean')
        db.prepare('UPDATE pages SET pinned=? WHERE id=?').run(Number(req.pinned),id)
      else if(op==='edit'||op==='rename'||op==='restore'){
        const v=revision(db,id,op==='restore'?req.version:row.version)
        if(!v)throw Error('Version not found.')
        append(db,id,row.version+1,{
          title:op==='restore'?v.title:pageTitle(req.title),
          blocks:op==='edit'?snapshot(req.text).blocks:JSON.parse(v.body),
        })
      }else throw Error('Unknown page command')
    }
    check()
    db.exec('COMMIT')
  }catch(err){db.exec('ROLLBACK');throw err}
}

export function pageLibrary(home,source,guard){
  const links=localLinks(guard)
  let closed=false, tail=Promise.resolve()
  async function handle(req,lease){
    const check=()=>{if(closed)throw Error('Host closed');guard(lease)}
    check()
    const {op}=req
    const creating=op==='create'||op==='new'
    const id=creating?randomUUID():req.pageId
    if(op!=='list' && typeof id!=='string')throw Error('Invalid page')
    const doc=op==='create'?snapshot(await source(req)):op==='new'?
      {...snapshot(req.text),title:pageTitle(req.title)}:null
    check()
    const db=open(home)
    try{
      if(op==='list'){
        const rows=db.prepare('SELECT id,p.version,pinned,updated,title FROM pages p JOIN versions v ON v.page=p.id AND v.version=p.version ORDER BY pinned DESC,updated DESC,id').all()
        const summary=row=>({...row,shared:!!links.url(row.id)})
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
      if(op==='get')return detail(db,id,req.version,links,req.link===true)
      if(op==='share'||op==='private'){
        const page=detail(db,id,null,links)
        if(op==='private')links.revoke(id)
        else{
          if(page.version!==req.expected)throw Error('Page changed. Reopen it and try again.')
          await links.publish(page,lease)
        }
        return {...page,shared:!!links.url(id),shareUrl:links.url(id)}
      }
      save(db,{...req,id},doc,check)
      // A published revision never silently gains new text. Re-share explicitly.
      if(op!=='pin')links.revoke(id)
      return op==='remove'?{ok:true}:detail(db,id,null,links)
    }finally{db.close()}
  }
  return {
    request(req,lease){
      const run=tail.then(()=>handle(req,lease))
      tail=run.catch(()=>{})
      return run
    },
    dispose(){closed=true;links.dispose()},
  }
}
