import assert from 'node:assert/strict'
import {existsSync,mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

process.env.DS_BOT_APP='1'
const host=resolve(process.argv[2])
const file=name=>pathToFileURL(resolve(host,name)).href
const {reviewQueue,canSuggest,installSuggestions}=await import(file('review-notes.mjs'))
const botId='nova',bot={id:botId,name:'Nova',private:true},sid='chat',exec={agent:{id:sid}}
const state={prefs:{},rooms:{},bots:{nova:bot}}
const rt={state,load:async()=>{},teamTools:[],memoryEnabled:true,botOf:id=>state.bots[id],chatOf:()=>sid,
  selfOf:()=>botId,teamWriteLease:()=>1,assertTeamWriteLease:n=>assert.equal(n,1),checkAwake(){},readOnly(){},
  live:new Map([[sid,{userInput:true}]]),hiveSecretNote:v=>v.includes('protected value')}
let saved=[],memory=[],interrupted=false
async function storage(id,check,run){
  assert.equal(id,botId)
  return run({rows:saved,save:items=>{check();saved=items},approve:(value,rest)=>{
    check()
    if(interrupted)throw Error('disk')
    memory.push(value)
    saved=rest
  }})
}
const request=(args,source)=>reviewQueue(rt,storage,{botId,...args},source)
rt.hiveReview=request
installSuggestions(rt,x=>x,{})
const suggest=async content=>JSON.parse(await rt.teamTools[0].execute({content},exec))
assert.equal(canSuggest(rt,sid),true)
assert.equal(canSuggest(rt,'other'),false)
for(const field of ['groupOwners','taskOwners']){
  rt[field]=new Map([[sid,{}]])
  assert.equal(canSuggest(rt,sid),false)
  delete rt[field]
}
bot.private=false
assert.equal(canSuggest(rt,sid),false)
assert.ok((await suggest('no')).error)
bot.private=true
rt.live.get(sid).userInput=false
assert.ok((await suggest('automatic')).error)
rt.live.get(sid).userInput=true
for(const content of ['','x'.repeat(1001),'protected value','ghp_'+'a5Bc9X'.repeat(6)]){
  assert.ok((await suggest(content)).error)
}
assert.equal(saved.length,0)
assert.throws(()=>request({op:'suggest',content:'forged'}))
assert.throws(()=>request({op:'review'},exec))
assert.throws(()=>request({op:'list',botId:'constructor'}))
assert.throws(()=>request({op:'list'},exec))
assert.ok((await suggest('x'.repeat(1000))).ok)
for(let n=1;n<10;n++)assert.ok((await suggest('Item '+n)).ok)
assert.match((await suggest(' Item 1 ')).note,/already/)
assert.ok((await suggest('Item 11')).error)
const {suggestions}=await request({op:'list'})
assert.equal(suggestions.length,10)
assert.ok(suggestions.every(s=>s.mine&&!s.sourceThreadId&&!s.proposerUserId))
assert.deepEqual(memory,[])
const decision={op:'review',suggestionId:suggestions[1].id,decision:'approve',content:'Reviewed'}
for(const content of [' ','protected value','x'.repeat(1001)])await assert.rejects(request({...decision,content}))
interrupted=true
await assert.rejects(request(decision),/disk/)
assert.equal(saved.length,10)
interrupted=false
await request(decision)
assert.deepEqual(memory,['Reviewed'])
await assert.rejects(request(decision),/already/)
await request({...decision,suggestionId:suggestions[0].id,decision:'reject'})
assert.equal(saved.length,8)
assert.deepEqual(memory,['Reviewed'])
console.log('PASS pinned proposal limits, duplicate at capacity, edited approval, reject, failed write, stale decision, secret and caller isolation')

if(existsSync(resolve(host,'channel.js'))){
  const {install}=await import(file('channel.js'))
  let phone
  const stub={ctx:{effect(){},on(){}},state:{bots:{},rooms:{},agents:{}},chatOf:id=>id,
    phoneServe:fn=>{phone=fn},readOnly:()=>undefined,load:async()=>{},refresh:async()=>{}}
  install(stub)
  for(const op of ['list','review','suggest']){
    assert.equal((await phone('hive-suggestions',{op})).error.code,'bot/refused')
    assert.equal((await stub.channelCall('hive-suggestions',{op},null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  console.log('PASS installed dispatcher denies phone and embedded page')

  const home=mkdtempSync(join(tmpdir(),'review-check-'))
  const folder=join(home,'memory/bots/nova')
  const pending=join(home,'memory/pending.json')
  const {install:memoryInstall}=await import(file('memory.js'))
  function start(){
    const host={...rt,home,config:{memoryReview:false},teamTools:[],ctx:{effect(){},on(){}},warn(){},
      isPrivate:()=>true,roomOf(){},groupOwners:new Map(),pastOwners:new Map(),taskOwners:new Map()}
    memoryInstall(host)
    return host
  }
  try{
    const a=start()
    const propose=()=>a.hiveReview({op:'suggest',botId,content:'Use SI units.'},exec)
    const [x,y]=await Promise.all([propose(),propose()])
    assert.ok(x.ok&&y.ok)
    const list=host=>host.hiveReview({op:'list',botId}).then(result=>result.suggestions)
    const rows=await list(a)
    assert.equal(rows.length,1)
    const decide={botId,op:'review',suggestionId:rows[0].id,decision:'approve'}
    a.assertTeamWriteLease=()=>{
      if(existsSync(pending)&&existsSync(join(folder,'MEMORY.md')))throw Error('writer interrupted')
    }
    await assert.rejects(a.hiveReview(decide),/writer interrupted/)
    assert.ok(existsSync(pending))
    assert.equal(JSON.parse(readFileSync(join(folder,'hive-suggestions.json'))).length,1)
    const b=start()
    assert.deepEqual(await list(b),[])
    assert.ok(!existsSync(pending))
    assert.equal((readFileSync(join(folder,'MEMORY.md'),'utf8').match(/Use SI units/g)||[]).length,1)
    await assert.rejects(b.hiveReview(decide),/already/)
    await b.hiveReview({op:'suggest',botId,content:'Review twice.'},exec)
    const [row]=await list(b)
    const result=await Promise.allSettled(['reject','approve'].map(decision=>
      b.hiveReview({...decide,suggestionId:row.id,decision})))
    assert.equal(result.filter(r=>r.status==='fulfilled').length,1)
    assert.deepEqual(await list(b),[])
    console.log('PASS native writer serializes parallel proposals and reviews, interruption after MEMORY.md recovered both files on next host')
  }finally{rmSync(home,{recursive:true,force:true})}
}
