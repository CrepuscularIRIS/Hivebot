import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {existsSync,readFileSync} from 'node:fs'

const host=resolve(process.argv[2])
const file=name=>pathToFileURL(resolve(host,name))
const {teach,withTaughtSkill}=await import(file('teach-skills.mjs'))
assert.deepEqual(readFileSync(file('teach-skills.mjs')),readFileSync(new URL('../../../integrations/rakazo/teach-skills.mjs',import.meta.url)))
const state={bots:{one:{id:'one'},two:{id:'two'}},hiveLessons:{}}
let locked=false,failed=false,lease=1,now=1_000_000
const rt={
  state,botOf:id=>state.bots[id],checkAwake:id=>assert.ok(state.bots[id]),
  chatOf:id=>id+'-dm',selfOf:sid=>sid.split('-')[0],
  readOnly:()=>locked?'locked':undefined,teamWriteLease:()=>lease,assertTeamWriteLease:n=>assert.equal(n,lease),
  async save(spec){
    assert.ok(spec.required&&spec.syncRename)
    const before=JSON.stringify(state)
    const rollback=spec.stage()
    const next=JSON.stringify(state)
    rollback()
    assert.equal(JSON.stringify(state),before)
    if(failed)throw Error('full disk')
    spec.beforeCommit()
    spec.commit()
    assert.equal(JSON.stringify(state),next)
  }
}
const invoke=(op,fields={})=>teach(rt,{botId:'one',op,...fields})
const goal='Weekly board'
const start=()=>invoke('start',{goal})
const snapshot={hash:'1'.repeat(64),summary:'Visible card'}
const call=(op,row,fields)=>invoke(op,{id:row.id,revision:row.revision,...fields})
const append=(row,input)=>call('appendEvent',row,{input})
const original=Date.now
Date.now=()=>now
try{
  const row=await start()
  assert.equal(row.expiresAt-now,600000)
  await assert.rejects(start())
  await assert.rejects(call('snapshot',row,{botId:'two',snapshot}))
  await assert.rejects(append(row,{op:'click',x:960,y:599}))
  await assert.rejects(append(row,{op:'shell'}))
  await call('snapshot',row,{snapshot:{hash:'0'.repeat(64)}})
  assert.throws(()=>withTaughtSkill(rt,'one-dm','hello'))
  for(const input of [
    {op:'click',right:true,x:10,y:22},{op:'drag',x:10,y:5,end:{x:20,y:100}},
    {op:'scroll',down:true,x:2,y:4},{op:'key',key:'shift+Tab'},
    {op:'text',text:'PROTECTED'},{op:'text',sensitive:false,text:'Hello.'},
    {op:'text',sensitive:false,text:'password: EXAMPLE_ONLY'},{op:'key',key:'Return'}
  ])await append(row,input)
  await call('snapshot',row,{snapshot})
  assert.deepEqual(await invoke('list'),[])
  const restart={...rt,state:structuredClone(state)}
  const recovered=await teach(restart,{op:'list',botId:'one'})
  assert.equal(recovered[0].status,'draft')
  assert.doesNotMatch(JSON.stringify(state),/PROTECTED|EXAMPLE_ONLY|controlLeaseId|"events":/)
  failed=true
  await assert.rejects(call('stop',row,{snapshot}),/full disk/)
  failed=false
  const draft=await call('stop',row,{snapshot:{hash:'2'.repeat(64)}})
  assert.equal(draft.snapshots.length,3)
  assert.deepEqual(await call('stop',row),draft)
  const {playbook}=draft
  assert.match(playbook.howToCheck,/Visible card/)
  const steps=playbook.steps.join(' ')
  for(const term of ['right button','Drag left','Scroll down 2 times','shift+Tab','redacted input','Hello.','Return'])assert.ok(steps.includes(term),term)
  assert.match((await call('testRun',draft)).prompt,/safe test run/)
  await assert.rejects(call('run',draft))
  assert.equal(withTaughtSkill(rt,'one-dm','Use Weekly board'),'Use Weekly board')
  console.log('PASS ordered gestures, input protection, checkpoint restore, failed final save, idempotent stop and safe test')
  const name='Board audit'
  const writes=await Promise.allSettled([call('save',draft,{name,playbook}),call('save',draft,{name,playbook})])
  assert.deepEqual(writes.map(w=>w.status),['fulfilled','rejected'])
  const saved=writes[0].value
  assert.equal(saved.status,'saved')
  const prompt='Please use Board audit today'
  assert.equal(withTaughtSkill(rt,'one-dm',prompt),prompt+'\n\n'+(await call('run',saved)).prompt)
  for(const text of ['Board audit','run Board audits','Run taught skill: Board audit'])assert.equal(withTaughtSkill(rt,'one-dm',text),text)
  for(const sid of ['two-dm','one-other','room'])assert.equal(withTaughtSkill(rt,sid,prompt),prompt)
  state.bots.one.private=true
  assert.equal(withTaughtSkill(rt,'one-dm',prompt),prompt)
  assert.deepEqual(await invoke('list'),[])
  state.bots.one.private=false
  assert.deepEqual(await invoke('list',{botId:'two'}),[])
  locked=true
  await assert.rejects(call('remove',saved))
  locked=false
  await assert.rejects(call('updateDraft',saved,{name,playbook:{...playbook,approvalBoundaries:''}}))
  const edited=await call('updateDraft',saved,{name,playbook:{...playbook,steps:['Check rows.']}})
  assert.equal(edited.status,'draft')
  const undone=await call('undo',edited)
  assert.equal(undone.status,'saved')
  assert.deepEqual(undone.playbook,playbook)
  await call('remove',undone)
  assert.deepEqual(await invoke('list'),[])
  console.log('PASS explicit saved invocation, no substring or cross-bot match, stale revision, privacy scope, undo and remove')
  const discard=await start()
  await call('snapshot',discard,{snapshot})
  await call('snapshot',discard,{snapshot})
  await call('discard',discard)
  assert.deepEqual(await invoke('list'),[])
  const inactive=await start()
  now+=60000
  await assert.rejects(append(inactive,{op:'key',key:'Tab'}))
  await call('discard',inactive)
  const long=await start()
  for(let n=0;n<11;n++){now+=50000;await append(long,{op:'key',key:'Tab'})}
  now+=50000
  await assert.rejects(append(long,{op:'key',key:'Tab'}))
  await call('stop',long)
  console.log('PASS snapshot discard, idle timeout and absolute 10 minute expiry independent of fresh input')
}finally{Date.now=original}
if(existsSync(resolve(host,'channel.js'))){
  process.env.DS_BOT_APP='1'
  const {install}=await import(file('channel.js'))
  let phone
  const stub={ctx:{effect(){},on(){}},state:{bots:{},rooms:{},agents:{}},
    chatOf:rt.chatOf,phoneServe:fn=>{phone=fn},readOnly:()=>undefined,load:async()=>{},refresh:async()=>{}}
  install(stub)
  for(const op of ['list','get','start','appendEvent','snapshot','stop','testRun','save','remove']){
    assert.equal((await phone('hive-teach',{op})).error.code,'bot/refused')
    assert.equal((await stub.channelCall('hive-teach',{op},null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  console.log('PASS installed channel denies phones and embedded pages')
}
