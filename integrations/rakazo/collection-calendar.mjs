// Private desktop calendar. Time columns are never page values or page grants.
import {randomUUID} from 'node:crypto'

export const calendarSchema=`
CREATE TABLE IF NOT EXISTS hv_calendar(
  singleton INTEGER PRIMARY KEY CHECK(singleton=1),
  parent TEXT NOT NULL UNIQUE REFERENCES hv_lists(id)
);
CREATE TABLE IF NOT EXISTS hv_times(
  parent TEXT NOT NULL,item TEXT NOT NULL,startsAt TEXT NOT NULL,endsAt TEXT,allDay INTEGER NOT NULL,
  PRIMARY KEY(parent,item),
  FOREIGN KEY(parent,item) REFERENCES hv_records(parent,id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS hv_by_time ON hv_times(startsAt,item);
`
export const systemId=db=>db.prepare('SELECT parent FROM hv_calendar').get()?.parent
export function timeFor(db,id,key){
  const time=db.prepare('SELECT startsAt,endsAt,allDay FROM hv_times WHERE parent=? AND item=?').get(id,key)
  return time?{...time,allDay:!!time.allDay}:null
}
function ensure(db,api){
  let id=systemId(db)
  if(!id){
    id=randomUUID()
    db.prepare('INSERT INTO hv_lists(id,name,fields,updated) VALUES(?,?,?,?)')
      .run(id,'Calendar',JSON.stringify(api.DEFAULT_CALENDAR_FIELDS),Date.now())
    db.prepare('INSERT INTO hv_calendar VALUES(1,?)').run(id)
  }
  return id
}
function setTime(db,id,key,time){
  if(!time){
    db.prepare('DELETE FROM hv_times WHERE parent=? AND item=?').run(id,key)
    return
  }
  const start=new Date(time.startsAt).toISOString(),end=time.endsAt?new Date(time.endsAt).toISOString():null
  if(end && end<start)throw Error('End time must not precede start time.')
  db.prepare('INSERT OR REPLACE INTO hv_times VALUES(?,?,?,?,?)').run(id,key,start,end,Number(time.allDay))
}
function asEntry(api,row,system){
  const values=JSON.parse(row.data)
  const entry=api.CalendarEntrySchema.parse({
    id:'rec:'+row.id,source:'collection',recordId:row.id,collectionId:row.parent,
    title:api.collectionRecordTitle(JSON.parse(row.fields),{values},'Untitled'),
    startsAt:row.startsAt,endsAt:row.endsAt,allDay:!!row.allDay,
    notes:typeof values.notes==='string'&&values.notes.trim()?values.notes:null,
    status:['planned','done','cancelled'].includes(values.status)?values.status:null,
    editable:row.parent===system,routineId:null,botId:null,meetingSessionId:null
  })
  return {...entry,updatedAt:row.updatedAt,collectionName:row.name}
}
const projection='SELECT r.id,r.parent,r.updatedAt,r.data,l.fields,l.name,t.startsAt,t.endsAt,t.allDay '
const live=`FROM hv_times t JOIN hv_records r ON r.parent=t.parent AND r.id=t.item
  JOIN hv_lists l ON l.id=r.parent WHERE r.archived=0 AND l.archived=0 `
function range(db,api,req,system){
  const input=api.CalendarRangeInput.parse(req)
  const from=new Date(input.from).toISOString(),to=new Date(input.to).toISOString()
  const scoped=req.id!=null
  const args=[to,from,from]
  if(scoped){
    if(!db.prepare('SELECT id FROM hv_lists WHERE id=? AND archived=0').get(req.id))throw Error('List unavailable.')
    args.push(req.id)
  }
  const rows=db.prepare(projection+live+`AND t.startsAt<? AND (t.endsAt>? OR (t.endsAt IS NULL AND t.startsAt>=?)) `+
    (scoped?'AND t.parent=? ':'')+'ORDER BY t.startsAt,r.id LIMIT 2000').all(...args)
  // Existing Hivebot due-only rows remain visible in their own list, never
  // converted to workspace appointments. Explicit scheduling takes priority.
  if(scoped){
    const due=db.prepare(projection+`FROM hv_records r JOIN hv_lists l ON l.id=r.parent
      LEFT JOIN hv_times t ON t.parent=r.parent AND t.item=r.id
      WHERE r.parent=? AND r.archived=0 AND t.item IS NULL
      AND json_extract(r.data,'$.due') BETWEEN date(?,'localtime') AND date(?,'localtime')
      ORDER BY json_extract(r.data,'$.due'),r.id LIMIT 2000`).all(req.id,from,to)
    for(const row of due){
      row.startsAt=new Date(JSON.parse(row.data).due+'T00:00:00').toISOString()
      if(row.startsAt>=from && row.startsAt<to)rows.push({...row,allDay:true})
    }
    rows.sort((a,b)=>a.startsAt.localeCompare(b.startsAt)||a.id.localeCompare(b.id))
  }
  const entries=[]
  for(const row of rows.slice(0,2000)){
    const entry=asEntry(api,row,system)
    if(input.includeCancelled || entry.status!=='cancelled')entries.push(entry)
    if(entries.length===500)break
  }
  entries.sort((a,b)=>a.startsAt.localeCompare(b.startsAt)||Number(b.allDay)-Number(a.allDay)||a.title.localeCompare(b.title))
  return {entries,limited:entries.length===500||rows.length>=2000}
}

// Run in the same lease-fenced transaction as list writes and activity.
export function calendar(db,api,req,load,write){
  const {action}=req
  const system=systemId(db)
  if(action==='calendar.range')return range(db,api,req,system)
  const create=action==='calendar.createEntry',remove=action==='calendar.deleteEntry',schedule=action==='record-time'
  if(!create&&!remove&&!schedule&&action!=='calendar.updateEntry')throw Error('Invalid calendar command.')
  const id=create?ensure(db,api):schedule?req.id:system
  if(!id || (req.id!=null && req.id!==id))throw Error('Open the original list to edit this record.')
  const list=load(db,id)
  const key=req.recordId
  if(!create){
    const record=db.prepare('SELECT updatedAt FROM hv_records WHERE parent=? AND id=? AND archived=0').get(id,key)
    if(!record||record.updatedAt!==req.updatedAt)throw Error('Entry changed. Reopen before saving.')
    if(schedule && req.expected!==list.version)throw Error('List changed. Reopen before saving.')
  }
  const mutate=change=>write(db,api,{id,fields:list.fields,can:[change.kind]},{pageId:id,sourceId:'items',change})
  if(remove){
    api.DeleteCalendarEntryInput.parse(req)
    if(req.confirm!==true)throw Error('Confirm deletion.')
    mutate({kind:'delete',recordId:key})
    return {ok:true}
  }
  if(schedule){
    if(!req.time && (req.time!==null||id===system))throw Error('Start time required.')
    const time=req.time && api.CreateCalendarEntryInput.parse({...req.time,title:'Schedule'})
    setTime(db,id,key,time)
    mutate({kind:'update',recordId:key,values:{}})
    return {ok:true}
  }
  const input=create?api.CreateCalendarEntryInput.parse(req):api.UpdateCalendarEntryInput.parse(req)
  const old=create?null:timeFor(db,id,key)
  if(!create&&!old)throw Error('Calendar entry unavailable.')
  const values={}
  for(const field of ['title','status','notes'])if(input[field]!==undefined)values[field]=input[field]
  const {record}=mutate(create?{kind:'create',values,clientNonce:randomUUID()}:{kind:'update',recordId:key,values})
  setTime(db,id,record.id,{...old,...input})
  return asEntry(api,db.prepare(projection+live+'AND r.parent=? AND r.id=?').get(id,record.id),id)
}
