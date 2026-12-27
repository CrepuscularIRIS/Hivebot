import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {readFileSync,existsSync} from 'node:fs'
const host=resolve(process.argv[2])
const file=name=>pathToFileURL(resolve(host,name))
const {listTemplates,templateKey,fromTemplate,saveTemplate,templateTasks}=await import(file('bot-templates.mjs'))
const {BOT_TEMPLATES,translated}=await import(file('upstream/page-kit/bot-templates.mjs'))
assert.deepEqual(readFileSync(file('bot-templates.mjs')),readFileSync(new URL('../../../integrations/rakazo/bot-templates.mjs',import.meta.url)))
const state={bots:{},capabilities:{items:{}},hiveTemplateTasks:{}}
const entries=state.capabilities.items
let next=0,queue=Promise.resolve(),failNext=false,locked=false,started=0,serverError='',lease=1
const rt={
  state,templateMutation:job=>{
    const waiting=queue.then(job)
    queue=waiting.catch(()=>{})
    return waiting
  },
  chatOf:id=>id+'-dm',teamWriteLease:()=>lease,assertTeamWriteLease:seq=>assert.equal(seq,lease),
  readOnly:()=>locked?'locked':null,checkAwake:id=>assert.ok(!state.bots[id].hiveArchive),
  capabilityLibraryView:()=>Object.values(entries),
  async createBot(input){
    const bot={id:'bot-'+ ++next,name:input.name,role:input.role,instructions:input.instructions,createdAt:next}
    await saveTemplate(rt,bot,input[templateKey])
    return bot
  },
  async save(spec){
    assert.ok(spec.required&&spec.syncRename)
    const before=JSON.stringify(state)
    const revert=spec.stage()
    const snapshot=JSON.stringify(state)
    revert()
    assert.equal(JSON.stringify(state),before)
    if(failNext){failNext=false;throw Error('full disk')}
    spec.beforeCommit()
    spec.commit()
    assert.equal(JSON.stringify(state),snapshot)
  }
}
const list=listTemplates(rt)
assert.equal(list.length,4)
for(const t of BOT_TEMPLATES){
  const item=list.find(i=>i.id===t.id)
  const cn=listTemplates(rt,true).find(i=>i.id===t.id)
  for(const field of ['name','sample','summary']){
    assert.equal(item[field],t[field])
    assert.equal(cn[field],translated[t[field]])
    assert.match(cn[field],/\p{Script=Han}/u)
  }
  assert.ok(item.skillText.includes(t.skills[0].body))
  assert.ok(item.preview.includes(t.instructions))
  assert.ok(item.routine.prompt.includes('@'+item.skill))
}
const create=template=>fromTemplate(rt,{template},{name:template.name,instructions:'mismatch'})
const base=list[0]
await assert.rejects(create({...base,version:0}))
await assert.rejects(create({...base,id:'unknown'}))
locked=true
await assert.rejects(create(base))
locked=false
entries[base.skill]={name:base.skill,kind:'skill',description:'Existing',content:'Keep me'}
await assert.rejects(create(base))
const fresh=listTemplates(rt)[0]
assert.equal(fresh.skill,'morning-briefing-2')
failNext=true
await assert.rejects(create(fresh),/full disk/)
assert.deepEqual(state.bots,{})
assert.deepEqual(state.hiveTemplateTasks,{})
assert.deepEqual(Object.keys(entries),[base.skill])
const [a,b]=await Promise.all([create(fresh),create(fresh)])
assert.equal(a.id,b.id)
assert.equal(a.instructions,base.instructions)
assert.equal(a.description,base.role)
assert.deepEqual(a.capabilities,[fresh.skill])
assert.equal(entries[base.skill].content,'Keep me')
assert.ok(state.hiveTemplateTasks[a.id].prompt.includes('@morning-briefing-2'))
assert.equal((await create({...base,version:0})).id,b.id)
a.hiveArchive='archived'
const again=listTemplates(rt)[0]
assert.equal(again.botId,null)
assert.ok(again.reuse)
const copy=await create(again)
assert.equal(Object.keys(entries).length,2)
assert.notEqual(copy.id,a.id)
console.log('PASS four pinned templates and Chinese translations, stale preview, skill collision, disk rollback, concurrent create, archive/reuse')
const inbox=await create(list[1])
const times=state.hiveTemplateTasks[inbox.id]
const monday=Date.parse('2027-01-04T00:00:00Z')
const {createRequire}=await import('node:module')
const require=createRequire(file('bot-templates.mjs'))
const {createCronScheduleRecord,resolveRecurringOccurrence}=await import(pathToFileURL(require.resolve('@deepseek-ai/dsh-schedule')))
const morning=createCronScheduleRecord('schedule-a','work',{expression:times.expression,time_zone:'UTC'},monday,'Triage')
assert.equal(morning.scheduledAt,'2027-01-04T08:00:00.000Z')
assert.equal(resolveRecurringOccurrence(morning,Date.parse(morning.scheduledAt)).nextScheduledAt,'2027-01-04T15:00:00.000Z')
console.log('PASS DSH evaluates combined inbox schedule at 08:00 and 15:00 on Monday')
const active=[]
const service={catalog:async()=>active,edit(){},async create(input){
  started++
  if(serverError==='before')throw Error('DSH error')
  const created={kind:'cron',id:'schedule-'+started,title:input.title,prompt:input.prompt,target:input.target,
    expression:input.timing.cron.expression,timeZone:input.timing.cron.time_zone}
  active.push(created)
  if(serverError==='after')throw Error('response lost')
  if(serverError==='commit')failNext=true
  return created
}}
const tasks=templateTasks(rt,()=>service,task=>task)
const get=bot=>tasks.project({tasks:[]}).tasks.find(task=>task.botId===bot.id)
const item=get(copy)
assert.equal(started,0)
assert.equal(item.status,'paused')
await assert.rejects(tasks.change({...item,sessionId:'wrong'},'delete'))
await assert.rejects(tasks.change({...item,active:false},'resume'))
await assert.rejects(tasks.change({...item,when:{kind:'cron',expression:'bad'}},'edit'))
await tasks.change({...item,title:'Edited'},'edit')
await assert.rejects(tasks.change(item,'edit'))
assert.equal(get(copy).title,'Edited')
const resume=()=>tasks.change({...get(copy),active:true},'resume')
serverError='before'
await assert.rejects(resume(),/DSH error/)
assert.ok(!get(copy).starting)
serverError='commit'
await assert.rejects(resume(),/full disk/)
assert.ok(get(copy).starting)
serverError=''
await resume()
assert.equal(get(copy),undefined)
assert.equal(active.length,1)
assert.equal(copy.hiveTemplate.taskId,active[0].id)
serverError='after'
const results=await Promise.allSettled([1,2].map(()=>tasks.change({...get(inbox),active:true},'resume')))
assert.equal(results.filter(i=>i.status==='fulfilled').length,1)
assert.equal(active.length,2)
assert.equal(get(inbox),undefined)
const extra=await create(list[2])
await tasks.change(get(extra),'delete')
assert.equal(extra.hiveTemplate.taskId,null)
assert.equal(get(extra),undefined)
console.log('PASS paused ownership, invalid cron, stale edit, explicit start, DSH rejection, lost reply and failed acknowledgement without duplicate, delete')

if(existsSync(resolve(host,'channel.js'))){
  process.env.DS_BOT_APP='1'
  const {install}=await import(file('channel.js'))
  let phone
  const stub={ctx:{effect(){},on(){}},state:{bots:{},rooms:{},agents:{},capabilities:state.capabilities},chatOf:rt.chatOf,phoneServe:fn=>{phone=fn},readOnly:()=>undefined,
    capabilityLibraryView:rt.capabilityLibraryView,load:async()=>{},refresh:async()=>{}}
  install(stub)
  for(const endpoint of ['bot-templates','create-bot']){
    const args={template:base,name:'Other'}
    assert.equal((await phone(endpoint,args)).error.code,'bot/refused')
    assert.equal((await stub.channelCall(endpoint,args,null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  const rows=await stub.channelCall('bot-templates',{zh:true})
  assert.ok(rows.ok,JSON.stringify(rows.error))
  assert.equal(rows.value[0].name,'晨间简报')
  console.log('PASS installed desktop lists templates, phone and embedded page cannot list or create')
}
