import assert from 'node:assert/strict'
import {existsSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const host=resolve(process.argv[2]||'integrations/rakazo')
const file=name=>pathToFileURL(resolve(host,name)).href
const {selectNote,markdown,notes}=await import(file('memory-notes.mjs'))
const note={scope:'own',topic:null,id:'x',text:'Survey'}
const topic={...note,topic:'Notes',text:'<img> [link](foo)'}
const team={...note,scope:'team',text:'Shared'}
const past={...note,expired:true,text:'Yesterday'}
const view={entries:[note,topic,team,past]}
const pass=value=>value
const secret=text=>text.includes('token')
assert.equal(selectNote(note,[note,topic],pass),note)
for(const pool of [[],[note,note],[topic],[{...note,id:'y'}],[{...note,text:'Survey 2'}],[{...note,topic:'Notes'}]]){
  assert.throws(()=>selectNote(note,pool,pass))
}
assert.throws(()=>selectNote(note,[note],()=>'<protected>'))
assert.equal(markdown(view.entries,'own',secret),'# MEMORY.md\n\n- Survey\n\n# Notes.md\n\n- \\<img\\> \\[link\\](foo)\n')
assert.equal(markdown(view.entries,'team',secret),'# MEMORY.md\n\n- Shared\n')
assert.throws(()=>markdown(view.entries,'group',secret))
for(const key of ['text','topic'])assert.throws(()=>markdown([{...note,[key]:'token'}],'own',secret))
console.log('PASS scoped current Markdown, literal text, secret refusal, exact revision, ambiguous and masked entries refused')

const rt={memoryEnabled:true,readOnly(){},checkAwake(id){assert.equal(id,'lead')},
  teamWriteLease:()=>1,assertTeamWriteLease:n=>assert.equal(n,1),
  hiveSecretNote:secret,memoryAdd:pass,memoryEdit:(body,strict)=>{assert.equal(strict,true);return body},
  hiveForgetNote:pass,memoryEndpoint:(route,body)=>{
    assert.equal(route,'memory-view')
    assert.deepEqual(body,{botId:'lead'})
    return view
  }}
const req={...note,botId:'lead',op:'edit',next:'Updated'}
assert.deepEqual(await notes(rt,{...req,path:'not-used'}),{...note,botId:'lead',next:'Updated'})
assert.equal((await notes(rt,{...req,op:'export',scope:'team'})).markdown,'# MEMORY.md\n\n- Shared\n')
const room={op:'add',scope:'group',text:'Shared',roomId:'room'}
assert.deepEqual(await notes(rt,room),{scope:'group',roomId:'room',text:'Shared'})
await assert.rejects(notes({...rt,groupVaultUnavailable:()=>true},room))
for(const args of [{scope:'group'},{scope:'__proto__'},{roomId:'room'},{op:'bad'},{op:'remove',id:''},
  {next:'a\nb'},{next:''},{topic:undefined},{id:undefined}]){
  await assert.rejects(notes(rt,{...req,...args}))
}
for(const options of [{memoryEnabled:false},{readOnly:()=>true},{checkAwake(){throw Error('asleep')}},
  {assertTeamWriteLease(){throw Error('read only')}}])await assert.rejects(notes({...rt,...options},req))
console.log('PASS strict scope, whitelisted payloads, locked group, disabled memory, asleep, read-only and lost lease')
if(existsSync(resolve(host,'channel.js'))){
  process.env.DS_BOT_APP='1'
  const {install}=await import(file('channel.js'))
  let phone
  const stub={ctx:{effect(){},on(){}},state:{bots:{},rooms:{},agents:{}},
    chatOf:id=>id,phoneServe:fn=>{phone=fn},readOnly:()=>undefined,load:async()=>{},refresh:async()=>{}}
  install(stub)
  for(const op of ['add','edit','remove','export']){
    assert.equal((await phone('hive-notes',{op})).error.code,'bot/refused')
    assert.equal((await stub.channelCall('hive-notes',{op},null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  console.log('PASS installed memory channel denies phones and embedded pages')
}
