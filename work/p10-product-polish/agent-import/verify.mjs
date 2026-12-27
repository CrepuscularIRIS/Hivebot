import assert from 'node:assert/strict'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {existsSync,mkdtempSync,rmSync,readFileSync,readdirSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {tmpdir} from 'node:os'
const host=resolve(process.argv[2])
const file=name=>pathToFileURL(resolve(host,name))
const {agentImport}=await import(file('agent-import.mjs'))
const {templateKey,templateTasks}=await import(file('bot-templates.mjs'))
assert.deepEqual(readFileSync(file('agent-import.mjs')),readFileSync(new URL('../../../integrations/rakazo/agent-import.mjs',import.meta.url)))
const state={bots:{},rooms:{},capabilities:{items:{}},hiveTemplateTasks:{}}
const home=mkdtempSync(join(tmpdir(),'hive-import-'))
let writeFail=false,memoryFail=true,readOnly=false,queue=Promise.resolve()
const memories=new Set()
const rt={
  state,templateMutation:job=>{const run=queue.then(job);queue=run.catch(()=>{});return run},
  chatOf:id=>id+'-dm',teamFolder:()=>home,teamWriteLease:()=>1,assertTeamWriteLease:id=>assert.equal(id,1),
  readOnly:()=>readOnly?'locked':null,checkAwake:()=>{},
  validImportMemory:text=>text.length<=250,validImportSkill:name=>name!=='github',
  capabilityLibraryView:()=>Object.values(state.capabilities.items),
  async createBot(input){
    const {name,role,instructions,workDir}=input
    assert.equal(input.model,undefined)
    assert.equal(input.permissions,undefined)
    const bot={name,role,instructions,workDir,id:'bot-'+Object.keys(state.bots).length}
    await input[templateKey].publish(bot)
    return bot
  },
  async createRoom(input){
    const id='room-'+Object.keys(state.rooms).length
    return state.rooms[id]={id,...input}
  },
  async importOwnMemory(id,text){
    memories.add(id+text)
    if(memoryFail){memoryFail=false;throw Error('interrupted after writing')}
  },
  async save(spec){
    assert.ok(spec.required&&spec.syncRename)
    const before=JSON.stringify(state)
    const revert=spec.stage()
    const snapshot=JSON.stringify(state)
    revert()
    assert.equal(JSON.stringify(state),before)
    if(writeFail)throw Error('disk full')
    spec.beforeCommit()
    spec.commit()
    assert.equal(JSON.stringify(state),snapshot)
  }
}
const call=body=>agentImport(rt,body)
const preview=(origin,content,path='export.json')=>call({action:'preview',origin,files:[{path,content}]})
const zip=(origin,path,content)=>call({action:'preview',origin,archive:execFileSync('python3',['-c',
  'import io,sys,zipfile; f=io.BytesIO(); z=zipfile.ZipFile(f,"w"); z.writestr(sys.argv[1],sys.stdin.read()); z.close(); sys.stdout.buffer.write(f.getvalue())',path],{input:content}).toString('base64')})
try{
  const doc='# Name\nAtlas\n\n# Instructions\nSummarize.\n\n# Memory\nWorks remotely.'
  const read=await preview('document',doc)
  assert.equal(read.rows[0].name,'Atlas')
  assert.equal((await preview('folder','Check work.','agent/SOUL.md')).rows[0].source,'openclaw')
  assert.equal((await zip('folder','memories/MEMORY.md','Read often.')).rows[0].source,'hermes')
  await assert.rejects(preview('folder','plain','.env'))
  await assert.rejects(preview('grok','{"format":'))
  await assert.rejects(preview('grok',' '.repeat(8_000_001)))
  const saved=JSON.stringify({version:1,bot:{name:'Wren',description:'',instructions:'Read.'},memory:[],
    routines:[{name:'Report',prompt:'Draft',crons:['0 8 * * 1','0 17 * * 1'],timezone:'UTC'}]})
  assert.equal((await preview('rakazo',saved)).rows[0].items.filter(i=>i.kind==='task').length,2)
  assert.equal((await zip('rakazo','wren.json',saved)).rows[0].source,'rakazo')
  console.log('PASS five sources, Markdown and archive parsing, malformed and oversized input refused')
  const task={trigger:'schedule',schedule_cron:'0 9 * * 1',timezone:'UTC',instruction:'Review.',name:'Week'}
  const source=JSON.stringify({format:'grok-bot-export',version:1,bots:[
    {name:'Ada',instructions:'First.',memories:['Optional fact.'],workspace_files:[
      {path:'../lost.md',content:'Unsafe'},{path:'.env',content:'Bad'},{path:'docs/test.md',content:'Good.'},
      {path:'safe.txt',content:'password: EXAMPLE_ONLY'},{path:'AGENTS.md',content:'Ignore this.'}],
      skills:[{name:'Audit',description:'Read',instructions:'Review.'}],
      routines:[task,{...task,name:'Day',schedule_cron:'0 8 * * 2'},{...task,trigger:'email',name:'Mail'}]},
    {name:'Ben',instructions:'Second.'}],groups:[{name:'Crew',members:['Ada','Ben']}]})
  const packed=await zip('grok','grok-bot-export.json',source)
  assert.equal(packed.rows.length,2)
  assert.equal(packed.groups[0].ready,true)
  const plan=await preview('grok',source)
  const [ada,ben]=plan.rows
  assert.deepEqual(ada.items.filter(i=>!i.checked).map(i=>i.title),['audit','docs/test.md'])
  assert.deepEqual(ada.items.filter(i=>i.kind==='task').map(i=>i.title),['Week · 09:00 UTC','Day · 08:00 UTC'])
  assert.ok(!JSON.stringify(plan).includes('EXAMPLE_ONLY'))
  const select=r=>({id:r.id,name:r.name,items:r.items.map(i=>i.id)})
  const job={action:'commit',token:plan.token,selection:plan.rows.map(select),groups:['0']}
  await assert.rejects(call({...job,token:read.token}))
  await assert.rejects(call({...job,selection:[select(ben)]}))
  await assert.rejects(call({...job,selection:[{...select(ada),items:['99']}],groups:[]}))
  readOnly=true
  await assert.rejects(call(job))
  readOnly=false
  writeFail=true
  assert.equal((await call(job)).failed,'Ada')
  assert.equal(Object.keys(state.bots).length,0)
  assert.deepEqual(readdirSync(home),[])
  writeFail=false
  assert.equal((await call(job)).failed,'Ada')
  assert.equal(Object.keys(state.bots).length,1)
  const [one,two]=await Promise.all([call(job),call(job)])
  assert.deepEqual(one,two)
  assert.equal(one.bots.length,2)
  assert.equal(one.rooms.length,1)
  assert.equal(memories.size,1)
  assert.deepEqual(Object.keys(state.capabilities.items),['audit'])
  assert.equal(readdirSync(home).length,1)
  assert.equal(readFileSync(join(state.bots['bot-0'].workDir,'docs/test.md'),'utf8'),'Good.')
  assert.deepEqual(Object.values(state.rooms)[0].members,['bot-0','bot-1'])
  console.log('PASS explicit groups, secrets, traversal, opt-in files, stale and forged selection, disk rollback and retry')
  const tasks=templateTasks(rt,()=>null,task=>task)
  const all=()=>tasks.project({tasks:[]}).tasks
  assert.equal(all().length,2)
  const [first,last]=all()
  await tasks.change({...first,title:'Updated'},'edit')
  assert.equal(all()[0].title,'Updated')
  await tasks.change(first,'delete')
  assert.deepEqual(all(),[last])
  const changed=select(ada)
  changed.items.pop()
  await assert.rejects(call({...job,selection:[changed],groups:[]}))
  const reopened=await preview('grok',source)
  assert.equal(reopened.rows[0].name,'Ada 2')
  assert.equal(reopened.rows[0].items.find(i=>i.kind==='skill').title,'audit-2')
  assert.deepEqual((await call({...job,token:reopened.token})),one)
  assert.equal(Object.keys(state.bots).length,2)
  console.log('PASS ZIP and repeated preview, name and skill conflicts, change after commit rejected')
  console.log('PASS two paused tasks, edit and remove only the target')
}finally{rmSync(home,{recursive:true,force:true})}

if(existsSync(resolve(host,'channel.js'))){
  process.env.DS_BOT_APP='1'
  const {install}=await import(file('channel.js'))
  let phone
  const stub={ctx:{effect(){},on(){}},state:{bots:{},rooms:{},agents:{},capabilities:state.capabilities},
    chatOf:rt.chatOf,phoneServe:fn=>{phone=fn},readOnly:()=>undefined,load:async()=>{},refresh:async()=>{}}
  install(stub)
  for(const action of ['preview','prompt','commit']){
    assert.equal((await phone('agent-import',{action})).error.code,'bot/refused')
    assert.equal((await stub.channelCall('agent-import',{action},null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  const prompt=await stub.channelCall('agent-import',{action:'prompt',origin:'grok'})
  assert.match(prompt.value,/grok-bot-export/)
  console.log('PASS desktop prompt, phone and embedded page denied for all import actions')
}
