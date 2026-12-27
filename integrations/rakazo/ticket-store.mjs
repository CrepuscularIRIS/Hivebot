// Adapt Exact mutations to the group ledger. There is no second database.
import {isDeepStrictEqual} from 'node:util'
import {priorities,statuses} from './upstream/page-kit/tickets.mjs'

const bad = message => { throw Object.assign(new Error(message),{code:'bot/refused'}) }
const stale = () => bad('Task changed. Reopen it before saving.')
function text(value,limit,required=false) {
  if(typeof value!=='string' || value.length>limit || (required && !value.trim()) || value.includes('\0'))
    bad('Check the task fields.')
  return value.trim()
}
const line = (s,n) => text(s,n,true).replace(/\s+/g,' ')
const ownerOf = (rt,room,id) => {
  if(!room.members.includes(id) || !Object.hasOwn(rt.state.bots,id)) stale()
  rt.checkAwake(id)
  return rt.state.bots[id]
}
function edit(task,input,op,req,now) {
  const bound=Boolean(task.flowTask)
  if(op==='tickets/comment') {
    const note={at:now,by:'user',text:line(input.body,500)}
    task.notes=[...(task.notes??[]),note].slice(-50)
  } else if(op==='tickets/move') {
    if(bound || task.blocked || typeof input.status!=='string' || !Object.hasOwn(statuses,input.status)) stale()
    const target=input.status
    delete task.result
    delete task.reason
    delete task.boardPending
    if(target==='done') task.result=line(req.result,2000)
    if(target==='closed' && req.reason) task.reason=line(req.reason,500)
    if(target==='todo') task.boardPending=true
    task.status=({doing:'active',todo:'active',closed:'cancelled'})[target]??target
  } else if(op==='tickets/update') {
    const keys=Object.keys(input).filter(k=>k!=='id').sort().join(',')
    if(keys==='archived' && typeof input.archived==='boolean') {
      if(input.archived) task.boardArchivedAt=now
      else delete task.boardArchivedAt
    } else if(keys==='priority' && typeof input.priority==='string' && Object.hasOwn(priorities,input.priority)) {
      task.priority=input.priority
    } else if(!bound && !task.blocked && keys==='assigneeBotId' && ['active','review','blocked'].includes(task.status)) {
      task.botId=text(input.assigneeBotId,256,true)
      task.progress=''
      task.status='active'
      task.boardPending=true
    } else if(!bound && keys==='description,title') {
      task.goal=line(input.title,200)
      task.description=text(input.description,4000)
    } else stale()
  } else stale()
}

export async function saveTicket(rt,req) {
  const {roomId,op,input}=req
  const room=rt.roomOf(roomId)
  if(!room || room.id!==roomId || rt.readOnly()!=null || !input) stale()
  const creating=op==='tickets/create'
  if(creating && (typeof req.nonce!=='string' || !/^[a-f0-9]{8}$/.test(req.nonce))) stale()
  const id=creating?'t_'+req.nonce:op==='tickets/comment'?input.ticketId:input.id
  if(typeof id!=='string'||(!creating && !Object.hasOwn(room.tasks??{},id))) stale()
  const prior=room.tasks?.[id]
  if(creating ? prior!==undefined : !prior || prior.id!==id || !isDeepStrictEqual(JSON.parse(JSON.stringify(prior)),req.before)) stale()
  const now=Math.max(Date.now(),(prior?.updatedAt??0)+1)
  let task
  if(creating) {
    if(typeof input.priority!=='string' || !Object.hasOwn(priorities,input.priority)) stale()
    task={id,botId:text(input.assigneeBotId,256,true),goal:line(input.title,200),
      description:text(input.description,4000),priority:input.priority,boardPending:true,
      status:'active',progress:'',startedAt:now}
  } else {
    task={...prior}
    // Native group_task owns updatedAt. A member update supersedes the
    // pending label without changing the signed Pstack task implementation.
    if(task.boardPending!==task.updatedAt) delete task.boardPending
    edit(task,input,op,req,now)
  }
  if(task.boardPending)task.boardPending=now
  task.updatedAt=now
  const assigning=creating||task.botId!==prior.botId
  const dispatch=assigning && req.dispatch===true
  const check=()=>{
    if(rt.roomOf(roomId)!==room || rt.readOnly()!=null || rt.deletingRooms?.has(roomId)) stale()
    rt.checkAwake(roomId)
    if(assigning && room.goal?.flow===1 && room.goal.status==='active')
      bad('Use group_task during an active Pstack stage.')
    if(assigning) ownerOf(rt,room,task.botId)
    const current=room.tasks?.[id]
    if(creating ? current!==undefined : current!==prior ||
      !isDeepStrictEqual(JSON.parse(JSON.stringify(current)),req.before)) stale()
  }
  const apply=()=>{ (room.tasks??={})[id]=task }
  await rt.save({required:true,syncRename:true,beforeCommit:check,commit:apply,stage(){
    check()
    const previous=room.tasks
    room.tasks={...previous,[id]:task}
    return ()=>{ if(previous) room.tasks=previous; else delete room.tasks }
  }})
  // Assignment is a visible group message using the native admission path.
  // Never send twice on an uncertain acknowledgement or roll back admitted work.
  let uncertain=false
  if(dispatch) {
    try {
      const member=ownerOf(rt,room,task.botId)
      if(rt.roomOf(roomId)!==room || room.tasks[id]!==task) stale()
      const body=[task.goal,task.description].filter(Boolean).join('\n').replaceAll('@','＠')
      await rt.sendUser({sessionId:roomId,content:[{type:'text',
        text:'@'+member.name+' ['+id+'] '+body+'\n请执行这项已有任务，使用 group_task update 和 complete，id 为 '+id+'，不要再开卡。'}]})
    } catch { uncertain=true }
  }
  return {task,uncertain}
}
