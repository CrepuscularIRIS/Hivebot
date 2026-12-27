// Local operator only. A lesson owns no tools and grants no computer access.
import {randomUUID} from 'node:crypto'
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const {buildPlaybookFromRecording,formatSkillRunPrompt,promptInvokesSkill,
  sanitizeTeachRecordingEvent,TeachRecordingEventSchema,SkillPlaybookSchema,
  DEFAULT_TEACH_RECORDING_TTL_MS:ttl}=require('./upstream/page-kit/teach-skills.cjs')
const {looksLikeCredential}=require('./upstream/page-kit/agent-import.cjs')
const live=new WeakMap()
const queues=new WeakMap()
const fail=()=>{throw Object.assign(Error('Check the recording or refresh the skill list.'),{code:'bot/refused'})}
const mode=bot=>bot.private===true?'private':'team'
const read=(rt,bot)=>rt.state.hiveLessons?.[bot.id]??[]
const secret=text=>looksLikeCredential(text)||/\b(password|token|api[_-]?key|authorization|secret)\b["']?\s*[:=]\s*\S+|BEGIN [\w ]*PRIVATE KEY/i.test(text)
function clean(value,max){
  if(typeof value!=='string'||!value.trim()||value.length>max||secret(value)||value.includes('\0'))fail()
  return value.trim()
}
function view(row){
  const {previous,...data}=row
  return {...data,canUndo:!!previous}
}
function recording(row){
  return {id:row.id,botId:row.bot.id,expiresAt:row.expiresAt,events:row.events.length-row.snapshots.length,snapshots:row.snapshots.length}
}
function active(rt){
  const row=live.get(rt)
  return row&&row.expiresAt>Date.now()&&row.idle>Date.now()&&rt.state.bots[row.bot.id]===row.bot&&
    !row.bot.hiveArchive&&mode(row.bot)===row.mode?row:null
}
function point(req){
  const {x,y}=req
  if(!Number.isInteger(x)||x<0||x>959||!Number.isInteger(y)||y<0||y>599)fail()
  return {x,y}
}
function eventsFor(req){
  const at=new Date().toISOString()
  const pointer={kind:'pointer',at,button:req.right?'right':'left'}
  switch(req.op){
    case 'drag':return [{...pointer,...point(req),type:'down'},{...pointer,...point(req.end),type:'up'}]
    case 'click':return [{...pointer,...point(req),type:'click'}]
    case 'scroll':return [{kind:'scroll',at,...point(req),type:req.down?'down':'up',text:'2'}]
    case 'key':
      if(!/^(?:Return|Escape|Tab|shift\+Tab|BackSpace|Delete|Home|End|Left|Right|Up|Down|ctrl\+[a-z])$/.test(req.key))fail()
      return [{kind:'key',at,key:req.key}]
    case 'text':{
      const text=req.text
      if(typeof text!=='string'||text.length>512)fail()
      const sensitive=req.sensitive!==false||secret(text)
      return [sanitizeTeachRecordingEvent(text.length===1?{kind:'key',at,key:text,sensitive}:
        {kind:'clipboard',at,text,sensitive})]
    }
    default:fail()
  }
}
function snapshot(row,input){
  if(!input||typeof input.hash!=='string'||!/^[a-f0-9]{64}$/.test(input.hash)||row.snapshots.length>=32)fail()
  const at=new Date().toISOString()
  const summary=input.summary?.trim()?clean(input.summary,240):'Hive Desk · '+input.hash.slice(0,10)
  row.snapshots.push({at,summary,hash:input.hash})
  row.events.push({at,kind:'snapshot',summary})
}
function playbook(value){
  const parsed=SkillPlaybookSchema.safeParse(value)
  if(!parsed.success)fail()
  const result=parsed.data
  if(!result.steps.some(s=>s.trim())||!result.whenToUse.trim()||!result.approvalBoundaries.trim()||
    !result.failureHandling.trim()||JSON.stringify(result).length>24000)fail()
  for(const part of Object.values(result).flat())if(secret(part))fail()
  return result
}
function draft(row){
  const notes=row.snapshots.filter(s=>s.summary!=='Hive Desk · '+s.hash.slice(0,10))
  const book=buildPlaybookFromRecording(row.goal,row.events,notes)
  book.steps=book.steps.map(step=>secret(step)?'Type "[redacted input]".':step)
  return {id:row.id,botId:row.bot.id,mode:row.mode,name:row.goal.slice(0,80),goal:row.goal,
    status:'draft',playbook:playbook(book),eventCount:row.events.length-row.snapshots.length,
    snapshots:[...row.snapshots],startedAt:row.startedAt,stoppedAt:Date.now(),updatedAt:Date.now(),revision:randomUUID()}
}

// Serialize mutations per team. Compare revision again at the store boundary.
export function teach(rt,req){
  const pending=(queues.get(rt)??Promise.resolve()).then(()=>operation(rt,req))
  queues.set(rt,pending.catch(()=>{}))
  return pending
}
async function operation(rt,req){
  const {botId,id,op}=req
  const bot=typeof botId==='string'&&Object.hasOwn(rt.state.bots,botId)&&rt.botOf(botId)
  if(!bot||bot.id!==botId||bot.hiveArchive)fail()
  const scope=mode(bot),items=read(rt,bot),old=items.find(r=>r.id===id&&r.mode===scope)
  // An explicit checkpoint saves only the derived draft. Keep that recovery
  // copy out of the library while its lesson is live.
  const hidden=active(rt)?.id
  if(op==='list')return items.filter(r=>r.mode===scope&&r.id!==hidden).map(view)
  if(op==='get'&&old&&id!==hidden)return view(old)
  if(rt.readOnly()!=null)fail()
  rt.checkAwake(bot.id)
  const lease=rt.teamWriteLease()
  const check=()=>{
    rt.assertTeamWriteLease(lease)
    if(rt.readOnly()!=null||rt.botOf(botId)!==bot||bot.hiveArchive||mode(bot)!==scope||
      (rt.state.hiveLessons?.[botId]??items)!==items)fail()
  }
  const publish=async next=>{
    const commit=()=>{rt.state.hiveLessons={...rt.state.hiveLessons,[botId]:next}}
    await rt.save({required:true,syncRename:true,lease,beforeCommit:check,commit,stage(){
      check()
      const saved=rt.state.hiveLessons
      commit()
      return ()=>{rt.state.hiveLessons=saved}
    }})
  }
  const current=live.get(rt)
  if(op==='start'){
    if(active(rt)||items.length>=100)fail()
    const startedAt=Date.now()
    const row={id:randomUUID(),bot,mode:scope,goal:clean(req.goal,4000),startedAt,
      expiresAt:startedAt+ttl,idle:startedAt+60000,events:[],snapshots:[]}
    live.set(rt,row)
    // Expire orphaned input even if a window vanished before it could stop.
    const recordingId=row.id
    setTimeout(()=>{if(live.get(rt)?.id===recordingId)live.delete(rt)},ttl+60000).unref()
    return recording(row)
  }
  if(current&&current.id===id&&current.bot===bot&&current.mode===scope){
    if(op==='discard'){
      if(old)await publish(items.filter(r=>r!==old))
      live.delete(rt)
      return true
    }
    if(op==='stop'){
      const final={...current,events:[...current.events],snapshots:[...current.snapshots]}
      if(req.snapshot&&active(rt)&&final.snapshots.length<32)snapshot(final,req.snapshot)
      const row=draft(final)
      await publish([row,...items.filter(r=>r!==old)])
      live.delete(rt)
      return view(row)
    }
    if(!active(rt)||current.events.length>=300)fail()
    if(op==='snapshot'){
      const next={...current,events:[...current.events],snapshots:[...current.snapshots]}
      snapshot(next,req.snapshot)
      if(next.snapshots.length>1)await publish([draft(next),...items.filter(r=>r!==old)])
      live.set(rt,next)
      return recording(next)
    }else if(op==='appendEvent'){
      const batch=eventsFor(req.input).map(event=>TeachRecordingEventSchema.parse(event))
      if(current.events.length+batch.length>300)fail()
      current.events.push(...batch)
      current.idle=Date.now()+60000
    }else fail()
    return recording(current)
  }
  if(op==='stop'&&old)return view(old)
  if(!old||old.revision!==req.revision||hidden===id)fail()
  if(op==='remove'){
    await publish(items.filter(item=>item!==old))
    return true
  }
  if(op==='testRun'||op==='run'){
    if(active(rt)||op==='run'&&old.status!=='saved')fail()
    return {sessionId:rt.chatOf(botId),prompt:formatSkillRunPrompt(old.name,old.playbook,op==='testRun')}
  }
  const next={...old,revision:randomUUID(),updatedAt:Date.now()}
  if(op==='undo'&&old.previous){
    Object.assign(next,old.previous)
    delete next.previous
  }else if(op==='save'||op==='updateDraft'){
    const name=clean(req.name,80),book=playbook(req.playbook)
    if(items.some(i=>i!==old&&i.mode===scope&&i.name.toLowerCase()===name.toLowerCase()))fail()
    if(name!==old.name||JSON.stringify(book)!==JSON.stringify(old.playbook))
      next.previous={name:old.name,status:old.status,playbook:old.playbook}
    Object.assign(next,{name,playbook:book,status:op==='save'?'saved':'draft'})
  }else fail()
  await publish(items.map(i=>i===old?next:i))
  return view(next)
}

// Only direct, desktop-authored prompts can request a saved recipe. Never
// infer intent from meeting notes, group messages, helper or remote traffic.
export function withTaughtSkill(rt,sid,text){
  if(!sid||!text||rt.groupOwners?.has(sid)||rt.taskOwners?.has(sid))return text
  const id=rt.selfOf?.(sid),bot=id&&rt.botOf(id)
  if(!bot||bot.hiveArchive||rt.chatOf(id)!==sid)return text
  if(active(rt)?.bot===bot)fail()
  const matches=read(rt,bot).filter(item=>item.mode===mode(bot)&&item.status==='saved'&&promptInvokesSkill(text,item.name))
  if(matches.length!==1)return text
  const skill=matches[0]
  return text+'\n\n'+formatSkillRunPrompt(skill.name,skill.playbook)
}
