// DSH owns every timer and dispatch. Rakazo computes display dates only.
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const unavailable=()=>{throw Error('Task changed or unavailable. Reopen Scheduled tasks.')}
const valid=date=>Number.isFinite(Date.parse(date))
const maxTasks=200, maxDates=500
function rules(task){
  if(task.kind==='at'||task.kind==='after')return ['@once']
  if(task.kind==='cron')return [task.expression]
  if(!['daily','weekly'].includes(task.kind))return []
  const time=/^(\d\d):(\d\d)(?::\d\d(?:\.\d+)?)?$/.exec(task.time)
  if(!time)return []
  const days=task.kind==='weekly'?task.weekdays.map(d=>d%7).join(','):'*'
  return [Number(time[2])+' '+Number(time[1])+' * * '+days]
}

// DSH skips nonexistent wall times, whereas Rakazo moves them forward.
// DSH also evaluates stepped cron days from the month boundary. Use the
// executing engine's recurrence resolver for cron and DSH-specific rules.
function engineDates(engine,task,from,to){
  if(task.kind==='every'&&task.everySeconds<86400)return []
  if(task.kind==='cron'&&!/^\d+\s+\d+\s/.test(task.expression))return []
  if(!valid(task.scheduledAt))return []
  const date=new Intl.DateTimeFormat('en-CA',{timeZone:task.timeZone||'UTC'})
  const result=[],seen=new Set()
  let at=Date.parse(task.scheduledAt)
  if(at<+from)at=Date.parse(engine.resolveRecurringOccurrence(task,+from-1).nextScheduledAt)
  while(at<+to && result.length<400){
    const key=date.format(at)
    if(seen.has(key))return []
    seen.add(key)
    result.push({startsAt:new Date(at)})
    const next=engine.resolveRecurringOccurrence({...task,scheduledAt:new Date(at).toISOString()},at).nextScheduledAt
    if(!next||Date.parse(next)<=at)break
    at=Date.parse(next)
  }
  return result
}

export function calendarRoutines(api,tasks,input,engine){
  const {from,to}=api.CalendarRangeInput.parse(input)
  const start=new Date(from),end=new Date(to)
  const entries=[]
  let count=0
  for(const task of tasks){
    if(task.status!=='active'||task.mode==='script'||!task.sessionId||(!task.botId&&!task.roomId))continue
    const crons=rules(task)
    const native=['every','rrule','cron'].includes(task.kind)
    if(!native&&!crons[0])continue
    if(++count>maxTasks)break
    const next=valid(task.scheduledAt)?new Date(task.scheduledAt):null
    const routine={id:task.id,botId:task.botId??null,name:task.title,active:true,crons,
      createdAt:valid(task.createdAt)?new Date(task.createdAt):null,endsAt:null,
      nextRunAt:next,timezone:task.timeZone||'UTC'}
    const seconds=['daily','weekly'].includes(task.kind)?Number(task.time.slice(6)||0)*1000:0
    const dates=native?engineDates(engine,task,start,end):
      api.calendarOccurrences(routine,new Date(+start-seconds),new Date(+end-seconds))
    const wall=task.kind==='daily'||task.kind==='weekly'?new Intl.DateTimeFormat('en-GB',{
      hour:'2-digit',minute:'2-digit',hourCycle:'h23',timeZone:routine.timezone}):null
    for(const occurrence of dates){
      if(wall&&wall.format(occurrence.startsAt)!==task.time.slice(0,5))continue
      const startsAt=new Date(+occurrence.startsAt+seconds).toISOString()
      entries.push({...api.CalendarEntrySchema.parse({
        id:'routine:'+task.id+':'+startsAt,source:'routine',routineId:task.id,botId:routine.botId,title:task.title,
        startsAt,endsAt:null,allDay:false,notes:null,status:null,editable:false,
        collectionId:null,recordId:null,meetingSessionId:null
      }),roomId:task.roomId??null})
    }
  }
  entries.sort((a,b)=>a.startsAt.localeCompare(b.startsAt))
  return {entries:entries.slice(0,maxDates),limited:count>maxTasks||entries.length>maxDates}
}

// Resolve a receipt only within its own private session. Never guess by prompt,
// timestamp or title. DS-Bot's visibility projection excludes internal turns.
export async function replyAnchor(rt,sessionId,messageId){
  const read=await rt.readSessionEvidence(sessionId)
  if(read?.status!=='ok'||rt.taskOwners?.has(sessionId))return null
  const {events}=read
  const start=events.findIndex(e=>e.type==='user/message'&&e.data?.id===messageId&&e.data?.source?.kind==='schedule')
  if(start<0)return null
  const rows=rt.displayItems(sessionId,events)
  let found=null
  for(const e of events.slice(start+1)){
    if(e.type==='turn/start'||(e.type==='user/message'&&['user','schedule'].includes(e.data?.source?.kind)))break
    if(e.type!=='assistant/message')continue
    const row=rows.find(r=>r.kind==='bot'&&r.seq===e.seq&&r.text?.trim())
    if(row&&!(rt.state.exchangeTurns?.[sessionId]??[]).includes(row.turn))found='event:'+e.seq
  }
  return found
}

// Only metadata leaves the schedule service. Never return saved prompts or scripts.
export function routines({getService,view,teamTask,timing,ownerOf,mask,locate}){
  const receipts=new Map(),pending=new Set()
  let cache
  return async (req,check)=>{
    const service=getService()
    const {action,id,sessionId}=req
    check()
    if(action==='range'){
      const {tasks}=await view()
      const key=JSON.stringify([req.from,req.to,tasks.map(t=>[t.id,t.updatedAt,t.status,t.scheduledAt,t.title,t.botId,t.roomId])])
      if(cache?.key!==key)cache={key,result:calendarRoutines(require('./upstream/page-kit/compiler.cjs'),tasks,req,
        tasks.some(t=>['cron','rrule','every'].includes(t.kind))?await import('@deepseek-ai/dsh-schedule'):null)}
      return cache.result
    }
    if(!service||!sessionId||!id||typeof id!=='string'||typeof sessionId!=='string')unavailable()
    const task=await teamTask(id,sessionId)
    if(!task||task.target?.kind!=='session'||task.target.sessionId!==sessionId||!ownerOf(sessionId))unavailable()
    if(action==='history'||action==='locate'){
      const page=await service.history({id,limit:20,...(req.before?{before:req.before}:{})})
      if(!Array.isArray(page?.records))unavailable()
      if(action==='locate'){
        if(!req.messageId||!page.records.some(r=>r.targetSessionId===sessionId&&r.messageId===req.messageId))unavailable()
        const anchor=await locate(sessionId,req.messageId)
        check()
        if(!anchor||!ownerOf(sessionId))throw Error('No visible reply yet. Open the chat or try again later.')
        return {messageId:anchor,sessionId,role:'response',anchorPart:sessionId}
      }
      return {records:page.records.map(({messageId,deliveredAt,scheduledAt,targetSessionId})=>
        ({messageId,deliveredAt,scheduledAt,current:targetSessionId===sessionId})),
        earlier:page.earlierRecordsPruned||page.earlierRecordsUnavailable,nextBefore:page.nextBefore}
    }
    const nonce=JSON.stringify([id,sessionId,req.clientNonce])
    if(action==='run'&&receipts.has(nonce))return receipts.get(nonce)
    if(task.status==='ended'||task.updatedAt!==req.updatedAt||service!==getService())unavailable()
    if(pending.has(id))throw Error('A task action is already pending.')
    check()
    pending.add(id)
    try{
      if(action==='edit'){
        const patch={}
        const redact=mask(sessionId)
        for(const field of ['title','prompt']){
          if(!Object.hasOwn(req,field))continue
          if(typeof req[field]!=='string'||!req[field].trim())throw Error('Name and prompt are required.')
          if(field==='title'&&req[field].trim().length>120)throw Error('Name is too long.')
          if(redact&&redact(task[field])!==task[field])throw Error('Cannot replace a protected field.')
          if(req[field].trim()!==task[field])patch[field]=req[field].trim()
        }
        if(req.when!==undefined)patch.timing=timing(req.when)
        if(Object.keys(patch).length){
          const result=await service.edit({id,action:'update',patch,expectedUpdatedAt:task.updatedAt??null})
          if(result?.code)unavailable()
        }
        return view()
      }
      if(action!=='run'||task.status!=='active'||req.confirm!==true||
        typeof req.clientNonce!=='string'||!/^[-a-z0-9]{16,80}$/i.test(req.clientNonce))throw Error('Confirm this run first.')
      const result=await service.run({id})
      if(result?.code==='schedule_execution_pending')throw Error('Already running or recently delivered. Check deliveries.')
      if(result?.code)unavailable()
      const receipt={ok:true}
      receipts.set(nonce,receipt)
      if(receipts.size>500)receipts.delete(receipts.keys().next().value)
      return receipt
    }finally{pending.delete(id)}
  }
}
