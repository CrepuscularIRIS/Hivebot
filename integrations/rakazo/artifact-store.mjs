// Explicit local snapshots. No user path or client-supplied bytes enter this store.
import {DatabaseSync} from 'node:sqlite'
import {randomUUID} from 'node:crypto'
import {openSync,closeSync,lstatSync} from 'node:fs'
import {join} from 'node:path'

const limit=2*1024*1024
const refuse=()=>{throw Object.assign(Error('File unavailable. Reopen the library.'),{code:'bot/refused'})}
function open(home){
  const path=join(home,'hive-artifacts.sqlite')
  try{closeSync(openSync(path,'wx',0o600))}catch(err){if(err.code!=='EEXIST')throw err}
  const info=lstatSync(path)
  if(!info.isFile()||info.nlink!==1||(process.platform!=='win32'&&(info.mode&0o077)))refuse()
  const db=new DatabaseSync(path)
  try{
    db.exec(`PRAGMA trusted_schema=OFF; PRAGMA secure_delete=ON;
      CREATE TABLE IF NOT EXISTS copies(
        id TEXT PRIMARY KEY, family TEXT NOT NULL, version INTEGER NOT NULL,
        session TEXT NOT NULL, bot TEXT NOT NULL, room TEXT NOT NULL,
        seq INTEGER NOT NULL, slot INTEGER NOT NULL, name TEXT NOT NULL,
        mime TEXT NOT NULL, description TEXT NOT NULL, at INTEGER NOT NULL,
        restored INTEGER, content BLOB NOT NULL, UNIQUE(family,version));`)
    return db
  }catch(err){db.close();throw err}
}

function scope(rt,session){
  const bot=rt.selfOf(session)??rt.botOf(session)?.id
  const room=(rt.groupOwners.get(session)??rt.pastOwners.get(session))?.roomId??''
  const member=bot&&rt.botOf(bot)
  if(!member||member.hiveArchive)return null
  if(room){
    const group=rt.roomOf(room)
    if(!group||group.hiveArchive||!group.members.includes(bot))return null
  }
  return {bot,room}
}
function visible(rt,row){
  const owner=scope(rt,row.session)
  return owner&&owner.bot===row.bot&&owner.room===row.room
}
const fields='id,family,version,session,bot,room,seq,slot,name,mime,description,at,restored,length(content) AS size'
const list=db=>db.prepare('SELECT '+fields+' FROM copies ORDER BY rowid DESC').all()
const same=(row,target)=>row.session===target.sessionId&&row.slot===target.index&&row.seq===target.seq
function insert(db,row,bytes){
  const total=db.prepare('SELECT count(*) AS n,coalesce(sum(length(content)),0) AS used FROM copies').get()
  if(total.n>=500||total.used+bytes.length>64*1024*1024)refuse()
  const id=randomUUID()
  db.prepare('INSERT INTO copies VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)').run(
    id,row.family,row.version,row.session,row.bot,row.room,row.seq,row.slot,row.name,
    row.mime,row.description,Date.now(),row.restored??null,bytes)
  return id
}
function targetOf(target){
  const {sessionId,seq,index}=target??{}
  if(typeof sessionId!=='string'||!sessionId||!Number.isSafeInteger(seq)||seq<0||
      !Number.isSafeInteger(index)||index<0)refuse()
  return {sessionId,seq,index}
}
async function capture(rt,req){
  const target=targetOf(req.target)
  const owner=scope(rt,target.sessionId)
  if(!owner)refuse()
  // DS-Bot validates the session, delivery event, private paths and file version.
  const chunks=[]
  let offset=0,version,size,name,mime
  for(;;){
    const file=await rt.mobileEndpoint('file-download',{...target,offset,version})
    if(!offset){
      ;({version,size,name,mime}=file)
      if(!version||!Number.isSafeInteger(size)||size>limit||size<0||
          typeof name!=='string'||!name.trim()||name.length>255||/[\\/\x00-\x1f]/.test(name))refuse()
    }
    if(file.version!==version||file.size!==size||file.name!==name||file.mime!==mime)refuse()
    const chunk=Buffer.from(file.bytes,'base64')
    chunks.push(chunk)
    offset+=chunk.length
    if(offset!==file.nextOffset||offset>size||chunks.length>128)refuse()
    if(file.done&&offset===size)break
    if(!chunk.length||offset>=size)refuse()
  }
  const row={...owner,name,mime:mime||'application/octet-stream',session:target.sessionId,
    seq:target.seq,slot:target.index,description:String(req.description??'').slice(0,512)}
  return {row,bytes:Buffer.concat(chunks)}
}

export async function artifacts(rt,req){
  const {op,id}=req
  const write=['save','restore','delete'].includes(op)
  if(write&&rt.readOnly()!=null)refuse()
  const lease=rt.teamWriteLease()
  const copy=op==='save'?await capture(rt,req):null
  rt.assertTeamWriteLease(lease)
  const db=open(rt.home)
  try{
    db.exec(write?'BEGIN IMMEDIATE':'BEGIN')
    const rows=list(db).filter(row=>visible(rt,row))
    const current=rows.find(row=>row.id===id)
    const newest=row=>rows.find(item=>item.family===row.family)
    const content=row=>db.prepare('SELECT content FROM copies WHERE id=?').get(row.id).content
    let selected=null
    if(op==='list'){
      if(req.target)selected=rows.find(row=>same(row,targetOf(req.target)))?.id
    }else if(op==='get'){
      if(!current)refuse()
      return {bytes:Buffer.from(content(current)).toString('base64')}
    }else if(op==='save'){
      const {row,bytes}=copy
      if(!visible(rt,row))refuse()
      const last=rows.find(item=>item.session===row.session&&item.name===row.name)
      selected=last&&same(last,req.target)&&bytes.equals(content(last))?last.id:
        insert(db,{...row,family:last?.family??randomUUID(),version:(last?.version??0)+1},bytes)
    }else if(op==='restore'){
      if(!current||newest(current).id!==req.head||id===req.head)refuse()
      selected=insert(db,{...current,version:newest(current).version+1,restored:current.version},content(current))
    }else if(op==='delete'){
      if(!Array.isArray(req.heads)||!req.heads.length||req.heads.length>100)refuse()
      for(const head of new Set(req.heads)){
        const row=rows.find(item=>item.id===head)
        if(!row||newest(row)!==row)refuse()
        db.prepare('DELETE FROM copies WHERE family=?').run(row.family)
      }
    }else refuse()
    if(write&&rt.readOnly()!=null)refuse()
    rt.assertTeamWriteLease(lease)
    const result=write?list(db).filter(row=>visible(rt,row)):rows
    db.exec('COMMIT')
    return {rows:result,selected}
  }finally{db.close()}
}
