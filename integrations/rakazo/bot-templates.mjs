// Trusted catalog only. Never accept skill text or connection settings over IPC.
import {randomUUID} from 'node:crypto'
import {BOT_TEMPLATES,findBotTemplate,translated,botTemplateSkillText,botTemplateInstructionsText} from './upstream/page-kit/bot-templates.mjs'

export const templateKey=Symbol('approved local template')
const refuse=message=>{throw Object.assign(Error(message),{code:'bot/refused'})}
const changed=()=>refuse('The template or its setup changed. Reopen and check it before continuing.')
const used=rt=>Object.values(rt.state.bots).filter(b=>b.hiveTemplate&&!b.hiveArchive)
  .sort((a,b)=>b.createdAt-a.createdAt)
const existing=(rt,id)=>used(rt).find(b=>b.hiveTemplate.id===id)
const keyOf=skill=>skill.name.toLowerCase().replace(/ +/g,'-')
const copy=(text,zh)=>zh&&Object.hasOwn(translated,text)?translated[text]:text
function skillPlan(rt,template){
  const library=rt.capabilityLibraryView()
  return template.skills.map(skill=>{
    const stem=keyOf(skill)
    const same=library.find(item=>item.kind==='skill'&&new RegExp('^'+stem+'(?:-[0-9]+)?$').test(item.name)&&
      item.description===skill.description&&rt.state.capabilities.items[item.name]?.content===skill.body)
    let name=stem
    if(!same)for(let i=2;library.some(item=>item.name===name);i++)name=stem+'-'+i
    return {name:same?.name??name,reuse:!!same,skill}
  })
}
function routineOf(t,plan){
  if(t.routines.length!==1||plan.length!==1)changed()
  const {name,prompt,crons}=t.routines[0]
  // The inbox template has the same minute and days twice. Keep one native
  // task with both hours so enable, edit and deletion apply to both together.
  const times=crons.map(s=>s.split(' '))
  const [minute,,...rest]=times[0]
  if(!times.every(([m,h,...days])=>m===minute&&/^\d+$/.test(h)&&days.join(' ')===rest.join(' ')))changed()
  return {name,prompt:prompt.replace('@'+plan[0].skill.name,'@'+plan[0].name),
    expression:[minute,times.map(time=>time[1]).join(','),...rest].join(' ')}
}
export function listTemplates(rt,zh=false){
  return BOT_TEMPLATES.map(t=>{
    const plan=skillPlan(rt,t),routine=routineOf(t,plan)
    return {id:t.id,version:t.version,name:copy(t.name,zh),summary:copy(t.summary,zh),sample:copy(t.sample,zh),
      role:t.description,instructions:t.instructions,preview:botTemplateInstructionsText(t),apps:t.apps,
      skill:plan[0].name,reuse:plan[0].reuse,skillText:botTemplateSkillText(plan[0].skill),
      routine,botId:existing(rt,t.id)?.id??null}
  })
}

// Use the native capability queue for conflict/reuse checks through commit.
// Idempotence is scoped to the team and the active (non-archived) copy.
export async function fromTemplate(rt,body,options){
  const input=body.template,t=findBotTemplate(input?.id)
  if(!t||!rt.templateMutation||!options.name?.trim())changed()
  return rt.templateMutation(async()=>{
    const prior=existing(rt,t.id)
    if(prior)return prior
    const lease=rt.teamWriteLease()
    if(input.version!==t.version||rt.readOnly()!=null)changed()
    const plan=skillPlan(rt,t)
    if(input.skill!==plan[0].name||input.reuse!==plan[0].reuse)changed()
    const {name,expression,prompt}=routineOf(t,plan)
    const {createCronScheduleRecord}=await import('@deepseek-ai/dsh-schedule')
    const zone=Intl.DateTimeFormat().resolvedOptions().timeZone
    const record=createCronScheduleRecord('template-'+randomUUID(),prompt,{expression,time_zone:zone},Date.now(),name)
    rt.assertTeamWriteLease(lease)
    return rt.createBot({...options,role:t.description,instructions:t.instructions,[templateKey]:{t,plan,record,lease}})
  })
}

// Roster has constructed the Session, but no saved bot, skill or timer exists
// yet. Publish all three in one DS-Bot transaction before its greeting.
export async function saveTemplate(rt,bot,{t,plan,record,lease}){
  const {state}=rt
  const items=state.capabilities.items
  const now=Date.now()
  const additions={}
  for(const {skill,name,reuse} of plan){
    if(!reuse)additions[name]={name,kind:'skill',description:skill.description,content:skill.body,
      createdBy:null,createdAt:now,updatedAt:now}
  }
  bot.capabilities=plan.map(p=>p.name)
  bot.description=t.description
  bot.hiveTemplate={id:t.id,version:t.version,skill:plan[0].name,apps:t.apps,taskId:record.id}
  const paused={...record,updatedAt:new Date(now).toISOString()}
  function check(){
    if(rt.readOnly()!=null||items!==state.capabilities.items||state.bots[bot.id]||existing(rt,t.id))changed()
    const fresh=skillPlan(rt,t)[0]
    if(fresh.name!==plan[0].name||fresh.reuse!==plan[0].reuse)changed()
  }
  function commit(){
    state.bots[bot.id]=bot
    Object.assign(items,additions)
    state.hiveTemplateTasks={...state.hiveTemplateTasks,[bot.id]:paused}
  }
  await rt.save({required:true,syncRename:true,lease,beforeCommit:check,commit,stage(){
    check()
    const saved=state.hiveTemplateTasks
    commit()
    return ()=>{
      delete state.bots[bot.id]
      for(const key of Object.keys(additions))delete items[key]
      state.hiveTemplateTasks=saved
    }
  }})
}

// DSH rc.5 always activates create(). Until the owner presses Resume the
// record stays in the team store, with no clock, notifications or app access.
export function templateTasks(rt,getService,mask){
  const busy=new Set()
  const isDraft=id=>typeof id==='string'&&id.startsWith('template-')
  function rows(){
    return Object.entries(rt.state.hiveTemplateTasks??{}).flatMap(([key,row])=>{
      const botId=row.botId??key,bot=rt.state.bots[botId]
      if(!bot?.hiveTemplate&&!bot?.hiveImport)return []
      const sessionId=rt.chatOf(botId)
      if(!sessionId)return []
      const task={...row,botId,sessionId,target:{kind:'session',sessionId},status:'paused',state:'paused'}
      return [mask(task,sessionId)]
    })
  }
  function project(view){
    const tasks=rows()
    return tasks.length?{...view,tasks:[...view.tasks,...tasks]}:view
  }
  async function change(body,action){
    const {sessionId,id}=body
    const row=rows().find(t=>t.id===id&&t.sessionId===sessionId)
    if(!row||busy.has(id))changed()
    const {botId}=row
    if(action==='history')return {records:[],earlierRecordsUnavailable:false,earlierRecordsPruned:false}
    const lease=rt.teamWriteLease()
    const key=Object.keys(rt.state.hiveTemplateTasks).find(k=>rt.state.hiveTemplateTasks[k].id===id)
    let prior=rt.state.hiveTemplateTasks[key]
    const check=()=>{
      rt.assertTeamWriteLease(lease)
      rt.checkAwake(botId)
      if(rt.readOnly()!=null||rt.chatOf(botId)!==sessionId||rt.state.hiveTemplateTasks[key]!==prior)changed()
    }
    const bot=rt.state.bots[botId]
    const write=async (next,taskId=next?.id??null)=>{
      const commit=()=>{
        if(bot.hiveTemplate)bot.hiveTemplate={...bot.hiveTemplate,taskId}
        const items={...rt.state.hiveTemplateTasks}
        if(next)items[key]=next
        else delete items[key]
        rt.state.hiveTemplateTasks=items
      }
      await rt.save({required:true,syncRename:true,lease,beforeCommit:check,commit,stage(){
        check()
        const old=rt.state.hiveTemplateTasks,setup=bot.hiveTemplate
        commit()
        return ()=>{rt.state.hiveTemplateTasks=old;bot.hiveTemplate=setup}
      }})
      prior=next
    }
    check()
    busy.add(id)
    try{
      if(action==='delete')return await write(null)
      if(action==='edit'){
        if(body.updatedAt!==prior.updatedAt||prior.starting)changed()
        const {createCronScheduleRecord}=await import('@deepseek-ai/dsh-schedule')
        const when=body.when??prior
        if(when.kind!=='cron')refuse('Use a cron schedule until this template task has started.')
        const title=body.title??prior.title,prompt=body.prompt??prior.prompt
        if(typeof title!=='string'||!title.trim()||title.length>120||typeof prompt!=='string'||
          prior.title!==row.title||prior.prompt!==row.prompt)changed()
        const next=createCronScheduleRecord(id,prompt,{expression:when.expression,time_zone:when.timeZone},Date.now(),title.trim())
        await write({...next,botId,updatedAt:new Date(Math.max(Date.now(),Date.parse(prior.updatedAt)+1)).toISOString()})
        return
      }
      if(action!=='resume'||body.active!==true)changed()
      if(bot.hiveTemplate&&(!bot.capabilities?.includes(bot.hiveTemplate.skill)||rt.state.capabilities.items[bot.hiveTemplate.skill]?.kind!=='skill'))
        refuse('Reattach the template skill before starting this task.')
      const service=getService()
      if(!service?.edit)refuse('Turn on Scheduled tasks first.')
      const matches=t=>t.target?.sessionId===sessionId&&t.kind==='cron'&&t.expression===prior.expression&&
        t.timeZone===prior.timeZone&&t.title===prior.title&&t.prompt===prior.prompt
      const found=(await service.catalog()).filter(matches)
      check()
      if(prior.starting){
        if(found.length!==1)refuse('Check Scheduled tasks before removing this pending copy. The previous start was interrupted.')
        await write(null,found[0].id)
        return
      }
      if(found.length)refuse('An identical schedule already exists. Check it before removing the paused copy.')
      // Record intent first. A lost reply must never schedule a second copy.
      const draft=prior
      await write({...draft,starting:true})
      check()
      if(getService()!==service){await write(draft);changed()}
      let created
      try{
        created=await service.create({title:prior.title,prompt:prior.prompt,target:row.target,
          timing:{kind:'cron',cron:{expression:prior.expression,time_zone:prior.timeZone}}})
      }catch(error){
        // Local service writes are durable before returning. Read back before
        // permitting retry. A failed read preserves the intent for recovery.
        if(service!==getService())changed()
        const saved=(await service.catalog()).filter(matches)
        if(!saved.length){await write(draft);throw error}
        if(saved.length!==1)changed()
        created=saved[0]
      }
      if(!created?.id)changed()
      await write(null,created.id)
    }finally{busy.delete(id)}
  }
  return {project,change,isDraft,busy}
}
