// No persistent cache. Pagination and export always reuse the filter and scope
// bound to this window's current organization by the main process.
import {randomUUID} from 'node:crypto'
import {writeFile} from 'node:fs/promises'
import {isAbsolute} from 'node:path'

const outcomes=['success','denied','failure']
const labels=['connectorId','connectionId','provider','serverId','id','botId','name','decision']
const paths=new Set(['/rpc/audit/events'])

export async function audit(state,previous,req,rpcFor,check,text,load,download){
  const {snapshot}=previous
  const {auditSpace:space,org}=snapshot
  check(space,'orgAccess')
  const scoped=row=>row?.organizationId===org.organizationId && (org.manage || row.actorId===state.user)
  const old=previous.audit
  const filter=req.op==='filterAudit'?{}:old?.filter??{}
  if(req.op!=='openAudit')check(old,'orgChanged')
  if(req.op==='filterAudit'){
    for(const key of ['action','actorId','actorLabel','outcome','spaceId','from','to']){
      const value=req.filter?.[key]
      if(!value)continue
      check(text(value,key==='actorLabel'?200:128),'auditInput')
      if(key==='outcome')check(outcomes.includes(value),'auditInput')
      if(key==='from'||key==='to')check(Number.isFinite(Date.parse(value)) &&
        new Date(value).toISOString()===value,'auditInput')
      if(key==='actorId' && !org.manage)check(value===state.user,'orgAccess')
      filter[key]=value
    }
    check(!filter.from || !filter.to || filter.from<filter.to,'auditInput')
  }
  let notice
  if(req.op==='exportAudit'){
    check(typeof state.pickAudit==='function','auditSave')
    const path=await state.pickAudit()
    if(!path)notice='canceled'
    else{
      check(isAbsolute(path) && path.endsWith('.jsonl'),'auditSave')
      // The native picker can stay open across a role or membership change.
      check((await load(org.organizationId)).ticket===previous.ticket,'orgChanged')
      const raw=await download(state,space,filter)
      check(!raw || raw.endsWith('\n'),'invalid')
      for(const line of raw.split('\n')){
        if(!line)continue
        const row=JSON.parse(line)
        check(scoped(row) && text(row.id) && text(row.action),'orgAccess')
      }
      check(!state.abort.signal.aborted,'closed')
      // Never overwrite an existing file, including a symbolic link.
      try{await writeFile(path,raw,{flag:'wx',mode:0o600})}catch{check(false,'auditSave')}
      notice='saved'
    }
  }
  const more=req.op==='moreAudit'
  if(more)check(old.next,'orgChanged')
  const page=await rpcFor(state,{space},paths).audit.events({...filter,limit:50,...(more?{cursor:old.next}:{})})
  check(Array.isArray(page?.events) && page.events.length<=50,'invalid')
  const events=more?[...old.events]:[]
  const seen=new Set(events.map(row=>row.id))
  for(const row of page.events){
    check(scoped(row),'orgAccess')
    check(text(row.id,128) && !seen.has(row.id) && text(row.action) && outcomes.includes(row.outcome) &&
      text(row.createdAt) && Number.isFinite(Date.parse(row.createdAt)),'invalid')
    seen.add(row.id)
    const meta=row.metadata??{}
    const role=text(meta.previousRole)&&text(meta.newRole)?meta.previousRole+' → '+meta.newRole:null
    const details=[row.targetLabel||row.targetId||row.targetType,role,...labels.map(k=>meta[k])]
    const actor=[row.actorLabel,row.actorId,row.actorType].find(v=>text(v))
    events.push({id:row.id,action:row.action,outcome:row.outcome,createdAt:row.createdAt,actor,
      details:[...new Set(details.filter(v=>text(v)))]})
  }
  const next=page.nextCursor
  check(next===null || text(next,128) && next===page.events.at(-1)?.id,'invalid')
  const ticket=req.poll===true && old ? previous.ticket : randomUUID()
  state.org={snapshot,ticket,audit:{events,next,filter}}
  return {ticket,audit:{organizationId:org.organizationId,name:org.name,manage:org.manage,
    events,more:!!next,filter,notice}}
}
