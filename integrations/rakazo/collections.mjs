// Local analogue of Rakazo ed5775f apps/api/src/content/page-collections.ts.
// Only the DS desktop can open a grant. The sandbox knows source names, never tickets.
import {calendarSchema,calendar,systemId,timeFor} from './collection-calendar.mjs'
import {recordSchema,configureLinks,recordDetails,linkValues,saveLinks,recordEvent} from './record-links.mjs'
import {createHash,randomUUID} from 'node:crypto'
import {readFileSync} from 'node:fs'

export const collectionSchema=calendarSchema+recordSchema+`
CREATE TABLE IF NOT EXISTS hv_lists (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, fields TEXT NOT NULL,
  archived INTEGER NOT NULL DEFAULT 0, pinned INTEGER NOT NULL DEFAULT 0,
  version INTEGER NOT NULL DEFAULT 1, changes INTEGER NOT NULL DEFAULT 0, updated INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS hv_records (
  parent TEXT REFERENCES hv_lists(id), id TEXT NOT NULL, data TEXT NOT NULL,
  createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL, archived INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(parent,id)
);
CREATE INDEX IF NOT EXISTS hv_records_order ON hv_records(parent,archived,createdAt DESC,id DESC);
`
const select=`SELECT l.*,EXISTS(SELECT 1 FROM hv_calendar WHERE parent=l.id) AS calendar,(SELECT COUNT(*) FROM hv_records WHERE parent=l.id AND archived=0) AS size FROM hv_lists l`
const lists=db=>db.prepare(select+' ORDER BY pinned DESC,updated DESC,id').all().map(expose)
const expose=row=>({...row,fields:JSON.parse(row.fields)})
function load(db,id,archived=false){
  const row=db.prepare('SELECT * FROM hv_lists WHERE id=?').get(id)
  if(!row || (!archived && row.archived))throw Error('List unavailable. Reopen Collections.')
  return expose(row)
}
const labels={
  en:{title:'Title',status:'Status',open:'Open',inProgress:'In progress',done:'Done',notes:'Notes'},
  zh:{title:'标题',status:'状态',open:'待办',inProgress:'进行中',done:'完成',notes:'备注'},
}
function manage(db,api,req){
  const {action,id,expected}=req
  if(action==='record-time'||action?.startsWith('calendar.'))return calendar(db,api,req,load,write)
  if(action==='list')return lists(db)
  if(action==='create'){
    const zh=req.lang==='zh'
    const fields=api.defaultCollectionFields(zh?labels.zh:labels.en,req.status!==false)
    if(req.date)fields.splice(-1,0,{id:'due',type:'date',name:zh?'日期':'Date'})
    const {name}=api.CreateCollectionInput.parse({name:req.name,fields})
    const key=randomUUID()
    db.prepare('INSERT INTO hv_lists(id,name,fields,updated) VALUES(?,?,?,?)')
      .run(key,name,JSON.stringify(fields),Date.now())
    return {id:key,items:lists(db)}
  }
  const row=load(db,id,true)
  const details=()=>({...recordDetails(db,api,row,req.recordId),time:timeFor(db,id,req.recordId),calendar:id===systemId(db)})
  if(action==='record')return details()
  if(expected!==row.version)throw Error('List changed. Reopen Collections.')
  if(action==='record-edit'||action==='record-delete'){
    const before=recordDetails(db,api,row,req.recordId)
    if(req.updatedAt!==before.updatedAt)throw Error('Record changed. Reopen it before saving.')
    const deleting=action==='record-delete'
    if(deleting && req.confirm!==true)throw Error('Confirm deletion.')
    const change=deleting?{kind:'delete',recordId:req.recordId}:{kind:'update',recordId:req.recordId,values:req.values}
    write(db,api,{id,fields:before.fields,can:[change.kind]},{pageId:id,sourceId:'items',change})
    return deleting?{ok:true}:details()
  }
  if(action==='link-field'||action==='unlink-field'){
    configureLinks(db,api,row,req)
  }else if(action==='rename'){
    const {name}=api.UpdateCollectionInput.parse({collectionId:id,name:req.name})
    if(!name)throw Error('Enter a name.')
    db.prepare('UPDATE hv_lists SET name=?,version=version+1,updated=? WHERE id=?').run(name,Date.now(),id)
  }else if(action==='archive' && typeof req.archived==='boolean'){
    if(req.archived&&id===systemId(db))throw Error('The system calendar cannot be archived.')
    db.prepare('UPDATE hv_lists SET archived=?,pinned=0,version=version+1,updated=? WHERE id=?')
      .run(Number(req.archived),Date.now(),id)
  }else if(action==='pin' && !row.archived && typeof req.pinned==='boolean'){
    db.prepare('UPDATE hv_lists SET pinned=?,updated=? WHERE id=?').run(Number(req.pinned),Date.now(),id)
  }else throw Error('Invalid list command.')
  return {id,items:lists(db)}
}

function scope(db,bindings){
  return Object.entries(bindings).map(([source,b])=>{
    const row=load(db,b.collection)
    const fields=row.fields.filter(f=>!b.fields||b.fields.includes(f.id)).map(({targetCollectionId,...f})=>{
      const target=targetCollectionId && Object.keys(bindings).find(key=>bindings[key].collection===targetCollectionId)
      return target?{...f,source:target}:f
    })
    return {source,id:row.id,version:row.version,name:row.name,fields,can:b.allow??[]}
  })
}

function projected(row,shown){
  if(!row||row.archived)return null
  const {id,createdAt,updatedAt}=row, values=JSON.parse(row.data)
  return {id,createdAt,updatedAt,values:Object.fromEntries(shown.fields
    .filter(f=>Object.hasOwn(values,f.id)).map(f=>[f.id,values[f.id]]))}
}
// Match packages/db/src/artifacts/collection-reads.ts, including ties by id.
const pageSize=500
function read(db,api,shown,input){
  const {cursor}=api.ReadPageCollectionInputSchema.parse(input)
  const {id,name,fields,can}=shown
  const args=[id]
  let after=''
  if(cursor){
    const split=cursor.indexOf('_')
    const createdAt=new Date(cursor.slice(0,split))
    if(split<0||Number.isNaN(createdAt.getTime()))throw Error('Invalid list cursor.')
    after=' AND (createdAt,id)<(?,?)'
    args.push(createdAt.toISOString(),cursor.slice(split+1))
  }
  const rows=db.prepare('SELECT * FROM hv_records WHERE parent=? AND archived=0'+after+
    ' ORDER BY createdAt DESC,id DESC LIMIT ?').all(...args,pageSize+1)
  const records=linkValues(db,shown,rows.slice(0,pageSize).map(row=>projected(row,shown)))
  const last=records.at(-1)
  const nextCursor=rows.length>pageSize?last.createdAt+'_'+last.id:null
  return api.PageCollectionReadSchema.parse({name,fields,can,records,nextCursor})
}
function write(db,api,shown,input){
  const {pageId,sourceId,change}=api.WritePageCollectionInputSchema.parse(input)
  const {kind}=change
  if(!shown.can.includes(kind==='restore'?'delete':kind))throw Error('Read only or change not allowed.')
  const creating=kind==='create'
  const key=creating?createHash('sha256').update(JSON.stringify([pageId,sourceId,'local',change.clientNonce]))
    .digest('hex').slice(0,32):change.recordId
  const get=()=>db.prepare('SELECT * FROM hv_records WHERE parent=? AND id=?').get(shown.id,key)
  const prior=get()
  const now=new Date(Math.max(Date.now(),prior?Date.parse(prior.updatedAt)+1:0)).toISOString()
  const result=row=>row&&!row.archived?linkValues(db,shown,[projected(row,shown)])[0]:null
  if(creating && prior)return {record:result(prior)}
  if(!creating && (!prior||prior.archived && kind==='update'))throw Error('Record unavailable.')
  if(kind==='delete'||kind==='restore'){
    db.prepare('UPDATE hv_records SET archived=?,updatedAt=? WHERE parent=? AND id=?')
      .run(Number(kind==='delete'),now,shown.id,key)
  }else{
    for(const field of Object.keys(change.values)){
      const visible=shown.fields.find(f=>f.id===field)
      if(!visible || (visible.type==='relation'&&!visible.source))throw Error('Field not available on this page.')
    }
    const fields=load(db,shown.id).fields
    const {values,relations}=api.parseRecordValues(fields,change.values,{creating})
    if(creating){
      db.prepare('INSERT INTO hv_records(parent,id,data,createdAt,updatedAt) VALUES(?,?,?,?,?)')
        .run(shown.id,key,JSON.stringify(values),now,now)
    }else{
      const merged={...JSON.parse(prior.data),...values}
      db.prepare('UPDATE hv_records SET data=?,updatedAt=? WHERE parent=? AND id=?')
        .run(JSON.stringify(merged),now,shown.id,key)
    }
    saveLinks(db,fields,shown.id,key,relations)
  }
  if(!prior||kind==='update'||prior.archived!==Number(kind==='delete'))
    recordEvent(db,shown.id,key,kind,now)
  db.prepare('UPDATE hv_lists SET changes=changes+1,updated=? WHERE id=?').run(Date.now(),shown.id)
  return api.PageCollectionWriteSchema.parse({record:result(get())})
}

// No user-controlled code runs as a trusted list. The only template inputs are
// host-generated list UUIDs and one of two language flags.
export function collectionPage(db,req){
  const row=load(db,req.pageId)
  if(row.version!==req.expected || !/^[a-f0-9-]{36}$/.test(row.id))throw Error('Reopen Collections.')
  const targets=new Set(row.fields.filter(f=>f.type==='relation').map(f=>f.targetCollectionId))
  const linked={}
  for(const id of targets){
    if(id===row.id || !/^[a-f0-9-]{36}$/.test(id) || load(db,id,true).archived)continue
    linked['target'+Object.keys(linked).length]={collection:id,fields:['title']}
  }
  const bindings={items:{collection:row.id,allow:['create','update','delete']},...linked}
  const text=readFileSync(new URL('./collection-view.jsx',import.meta.url),'utf8')
    .replace(/^\/\* page-sources .*\*\//,'/* page-sources '+JSON.stringify(bindings)+' */')
    .replace('IS_ZH',req.lang==='zh'?'true':'false')
  return {...row,title:row.name,blocks:[{kind:'text',kit:true,text}],text,selected:row.version,managed:true}
}
const changed='Access ended. Close and reopen the page.'
export function collections(api){
  const tickets=new Map(), rates=new Map()
  function prune(){
    const now=Date.now()
    for(const [token,t] of tickets)if(t.until<now)tickets.delete(token)
    for(const [id,r] of rates)if(r.until<now)rates.delete(id)
  }
  function prepare(db,page){
    if(page.version!==page.selected)return {}
    const bindings=api().pageCollectionBindings(page.text)
    if(!Object.keys(bindings).length)return {}
    const sources=scope(db,bindings)
    prune()
    if(tickets.size>=64)tickets.delete(tickets.keys().next().value)
    const ticket=randomUUID()
    tickets.set(ticket,{pageId:page.id,version:page.version,managed:!!page.managed,
      sources,mode:page.managed?'edit':null,until:Date.now()+1800000})
    return {ticket,sources}
  }
  function apply(db,req){
    if(req.op==='collections')return manage(db,api(),req)
    prune()
    const grant=tickets.get(req.ticket)
    if(req.op==='lists-close')return tickets.delete(req.ticket)
    if(!grant || grant.pageId!==req.pageId||grant.version!==req.expected||req.version!==grant.version)
      throw Error(changed)
    if(!grant.managed && db.prepare('SELECT version FROM pages WHERE id=?').get(grant.pageId)?.version!==grant.version)
      throw Error(changed)
    const sequence=grant.sources.map(source=>{
      const list=load(db,source.id)
      if(source.version!==list.version)throw Error(changed)
      return list.changes
    }).join(',')
    if(req.op==='lists-connect' && !grant.mode && ['read','edit'].includes(req.mode)){
      grant.mode=req.mode
      return true
    }
    if(!grant.mode)throw Error('Connect this page first.')
    grant.until=Date.now()+1800000
    if(req.op==='lists-follow')return sequence
    const source=grant.sources.find(s=>s.source===req.source)
    if(!source)throw Error('Unknown source.')
    const shown=grant.mode==='edit'?source:{...source,can:[]}
    const base={sourceId:source.source,pageId:grant.pageId}
    const rate=rates.get(grant.pageId)??{reads:0,writes:0,until:Date.now()+60000}
    rates.set(grant.pageId,rate)
    if(req.op==='lists-read'){
      if(++rate.reads>600)throw Error('Too many requests. Try again soon.')
      return read(db,api(),shown,{...base,cursor:req.cursor})
    }
    if(req.op!=='lists-write')throw Error('Invalid list request.')
    if(++rate.writes>120)throw Error('Too many requests. Try again soon.')
    return write(db,api(),shown,{...base,change:req.change})
  }
  return {prepare,request(db,req,check){
    db.exec(req.op==='lists-write'||req.op==='collections'?'BEGIN IMMEDIATE':'BEGIN')
    try{
      const result=apply(db,req)
      check()
      db.exec('COMMIT')
      return result
    }catch(error){db.exec('ROLLBACK');throw error}
  },dispose(){tickets.clear();rates.clear()}}
}
