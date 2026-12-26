// Local relation graph. Keep record ids outside hv_records.data, so old builds
// cannot publish linked data as a plain field or destroy it on a text edit.
import {randomUUID} from 'node:crypto'

export const recordSchema=`
CREATE TABLE IF NOT EXISTS hv_links(
  parent TEXT NOT NULL, item TEXT NOT NULL, field TEXT NOT NULL,
  target TEXT NOT NULL, destination TEXT NOT NULL,
  PRIMARY KEY(parent,item,field,destination),
  FOREIGN KEY(parent,item) REFERENCES hv_records(parent,id) ON DELETE CASCADE,
  FOREIGN KEY(target,destination) REFERENCES hv_records(parent,id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS hv_backlinks ON hv_links(target,destination);
CREATE TABLE IF NOT EXISTS hv_events(
  id TEXT PRIMARY KEY, parent TEXT NOT NULL, item TEXT NOT NULL, kind TEXT NOT NULL,
  sourceId TEXT NOT NULL, occurredAt TEXT NOT NULL,
  UNIQUE(parent,item,kind,sourceId),
  FOREIGN KEY(parent,item) REFERENCES hv_records(parent,id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS hv_recent ON hv_events(parent,item,occurredAt DESC);
`

export function configureLinks(db,api,row,req){
  if(row.archived)throw Error('List unavailable.')
  let fields=row.fields
  if(req.action==='link-field'){
    const target=db.prepare('SELECT id FROM hv_lists WHERE id=? AND archived=0').get(req.target)
    if(!target)throw Error('Target list unavailable.')
    const linked=fields.filter(f=>f.type==='relation')
    if(linked.length>=7)throw Error('A list can connect to at most seven other lists.')
    if(linked.some(f=>f.targetCollectionId===target.id))throw Error('Already connected.')
    const field={id:'link-'+randomUUID(),name:req.name,type:'relation',targetCollectionId:target.id}
    fields=[...fields,field]
  }else{
    const field=fields.find(f=>f.type==='relation' && f.id===req.field)
    if(!field)throw Error('No such link field.')
    if(req.confirm!==true)throw Error('Confirm removing this link field.')
    fields=fields.filter(f=>f!==field)
    db.prepare('DELETE FROM hv_links WHERE parent=? AND field=?').run(row.id,field.id)
  }
  const next=api.UpdateCollectionInput.parse({collectionId:row.id,fields})
  if(new Set(next.fields.map(f=>f.name.toLowerCase())).size!==fields.length)throw Error('Choose a unique field name.')
  db.prepare('UPDATE hv_lists SET fields=?,version=version+1,updated=? WHERE id=?')
    .run(JSON.stringify(next.fields),Date.now(),row.id)
}

// Use a single batched query per page. A page sees a relation only through
// another declared source. Its field metadata never contains the target UUID.
export function linkValues(db,shown,rows){
  const allowed=new Set(shown.fields.filter(f=>f.type==='relation' && f.source).map(f=>f.id))
  if(!allowed.size||!rows.length)return rows
  const edges=db.prepare(`SELECT e.item,e.field,e.destination FROM hv_links e
    JOIN hv_records r ON r.parent=e.target AND r.id=e.destination AND r.archived=0
    JOIN hv_lists l ON l.id=e.target AND l.archived=0
    WHERE e.parent=? AND e.item IN (`+rows.map(()=>'?').join(',')+') ORDER BY e.rowid')
    .all(shown.id,...rows.map(r=>r.id))
  const byId=new Map(rows.map(r=>[r.id,r.values]))
  for(const edge of edges){
    if(!allowed.has(edge.field))continue
    const values=byId.get(edge.item)
    const ids=values[edge.field]??=[]
    ids.push(edge.destination)
  }
  return rows
}

export function saveLinks(db,fields,parent,item,relations){
  for(const [field,ids] of Object.entries(relations)){
    const target=fields.find(f=>f.id===field && f.type==='relation')?.targetCollectionId
    if(!target)throw Error('Unknown link field.')
    const unique=[...new Set(ids)].filter(id=>id!==item)
    const valid=db.prepare(`SELECT 1 FROM hv_records r JOIN hv_lists l ON l.id=r.parent
      WHERE r.parent=? AND r.id=? AND r.archived=0 AND l.archived=0`)
    if(unique.some(id=>!valid.get(target,id)))throw Error('One or more linked records are unavailable.')
    db.prepare('DELETE FROM hv_links WHERE parent=? AND item=? AND field=?').run(parent,item,field)
    const insert=db.prepare('INSERT INTO hv_links VALUES(?,?,?,?,?)')
    for(const id of unique)insert.run(parent,item,field,target,id)
  }
}

export function recordEvent(db,parent,item,kind,time){
  // Real actions in this profile only. Don't infer events from historical rows.
  db.prepare('INSERT INTO hv_events VALUES(?,?,?,?,?,?)')
    .run(randomUUID(),parent,item,kind,randomUUID(),time)
}

function links(db,api,row,recordId,direction){
  const outgoing=direction==='outgoing'
  const [list,key,parent,item]=outgoing?['target','destination','parent','item']:['parent','item','target','destination']
  const linked=db.prepare(`SELECT e.field,r.id,r.data,l.name,l.fields,l.id AS collectionId
    FROM hv_links e JOIN hv_lists l ON l.id=e.`+list+` AND l.archived=0
    JOIN hv_records r ON r.parent=l.id AND r.id=e.`+key+` AND r.archived=0
    WHERE e.`+parent+`=? AND e.`+item+`=? ORDER BY e.rowid`).all(row.id,recordId)
  return linked.map(r=>api.CollectionRecordRelationLinkSchema.parse({
    fieldId:r.field,direction,collectionId:r.collectionId,collectionName:r.name,recordId:r.id,
    title:api.collectionRecordTitle(JSON.parse(r.fields),{values:JSON.parse(r.data)},'Untitled')
  }))
}

export function recordDetails(db,api,row,recordId){
  if(row.archived)throw Error('List unavailable.')
  const record=db.prepare('SELECT * FROM hv_records WHERE parent=? AND id=? AND archived=0').get(row.id,recordId)
  if(!record)throw Error('Record unavailable.')
  const values=JSON.parse(record.data)
  const relations=[...links(db,api,row,recordId,'outgoing'),...links(db,api,row,recordId,'incoming')]
  const activities=db.prepare(`SELECT id,item AS recordId,kind,sourceId,occurredAt,occurredAt AS createdAt
    FROM hv_events WHERE parent=? AND item=? ORDER BY occurredAt DESC,rowid DESC LIMIT 100`)
    .all(row.id,recordId).map(r=>api.CollectionRecordActivitySchema.parse(r))
  return {
    collectionId:row.id,collectionName:row.name,version:row.version,recordId,updatedAt:record.updatedAt,
    title:api.collectionRecordTitle(row.fields,{values},'Untitled'),
    fields:row.fields.filter(f=>f.type!=='relation'),values,relations,activities
  }
}
