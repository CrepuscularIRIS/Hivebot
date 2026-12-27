import assert from 'node:assert/strict'
import {existsSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

process.env.DS_BOT_APP='1'
const host=resolve(process.argv[2]??'integrations/rakazo')
const file=name=>pathToFileURL(resolve(host,name)).href
const {activeNames,registerTool,manage,grantable,accessMode}=await import(file('tool-access.mjs'))
const bot={id:'nova'},other={id:'lead'}
const rt={state:{bots:{nova:bot,lead:other}},botOf(id){return this.state.bots[id]},
  teamWriteLease:()=>1,assertTeamWriteLease:n=>assert.equal(n,1),readOnly(){},checkAwake(){},
  redactSecrets:s=>s.replace('hidden','*')}
const field={name:'field',kind:'mcp',updatedAt:12,approved:false}
const items={field}
const request={name:'field',botId:'nova',revision:12,mode:'off',op:'probe'}
const input={transport:'streamable-http',url:'http://127.0.0.1/mcp?key=private',headers:{Authorization:'Bearer secret'}}
let result={ok:true,closeConfirmed:true,durationMs:5,toolNames:['read','read','map','a.b','secret','private','hidden','\r']}
let calls=0,saved
const ctx={items,host:async()=>({validate:x=>x,probe:async(config,opts)=>{
  calls++
  assert.equal(config,input)
  assert.deepEqual(opts,{timeoutMs:10000,maxPages:16,maxToolNames:512})
  return result
}}),configure:async()=>input,save:async(item,b,names,check)=>{check();saved=names}}
const run=(body={},context=ctx)=>manage(rt,{...request,...body},context)
const deny=body=>assert.rejects(run(body),{code:'bot/refused'})
assert.deepEqual(await run(),{ok:false,stage:'approval'})
field.approved=true
for(const url of ['https://user@server.invalid','http://server.invalid','file:///tmp/a']){
  assert.equal((await run({}, {...ctx,configure:()=>({...input,url})})).stage,'address')
}
assert.equal(calls,0)
for(const body of [{botId:'ghost'},{mode:'always'},{revision:11},{name:'constructor'},{op:'add'}])await deny(body)
rt.readOnly=()=>true
await deny({})
rt.readOnly=()=>undefined
const first=run()
assert.equal((await run()).stage,'busy')
const found=await first
assert.deepEqual(found.tools,[{name:'read',selectable:true},{name:'map',selectable:true},{name:'a.b',selectable:false}])
assert.equal(found.truncated,true)
assert.equal(grantable('field','read_012345abcdef'),false)
assert.equal(grantable('field','z'.repeat(65)),false)
const select={op:'select',token:found.token,tools:['read']}
for(const tools of [['write'],['read','read'],['a.b'],['hidden'],[0],null])await deny({...select,tools})
await deny({...select,botId:'lead'})
await deny({...select,token:null})
items.bundle={kind:'pack',items:['field']}
await deny(select)
delete items.bundle
const now=Date.now
try{
  Date.now=()=>now()+610000
  await deny(select)
}finally{Date.now=now}
assert.equal(saved,undefined)
await run(select)
assert.deepEqual(saved,['read'])
await deny(select)
console.log('PASS desktop probe guards, bounded listing, redaction, token expiry, Bot scope, stale revision and pack refusal')

field.hiveLimits={nova:['read']}
assert.equal(accessMode(bot,field),'selected')
assert.deepEqual(activeNames(bot,items),['field'])
assert.deepEqual(activeNames(other,items),[])
let current=field,ran=0
const add=raw=>registerTool(field,'nova',{name:'mcp__field__'+raw,execute(){ran++}},()=>current,x=>x)
assert.equal(add('map').execute,undefined)
const handle=add('read')
handle.execute()
current={...field,hiveLimits:{nova:['map']}}
assert.throws(()=>handle.execute(),{code:'bot/refused'})
current=undefined
assert.throws(()=>handle.execute(),{code:'bot/refused'})
assert.equal(ran,1)
await run({op:'select',mode:'selected',tools:[]})
assert.deepEqual(saved,[])
delete field.hiveLimits
for(const stage of ['list','connect','close']){
  result={ok:false,closeConfirmed:stage!=='close',stage,message:'secret'}
  assert.deepEqual(await run(),{ok:false,stage})
}
await assert.rejects(run({}, {...ctx,configure:()=>{items.field={...field};return input}}),{code:'bot/refused'})
console.log('PASS change during probe, failed close, offline revoke and previously registered handle blocked')
if(existsSync(resolve(host,'upstream/page-kit/tool-access.mjs'))){
  const {mcpToolAccess}=await import(file('upstream/page-kit/tool-access.mjs'))
  const model={slug:'field',revision:12,organizationTools:['missing']}
  const access=mcpToolAccess(model,[{name:'map'}])
  assert.equal(access.choices.find(x=>x.name==='missing').checked,true)
  assert.deepEqual(access.toggle('missing').names,[])
  console.log('PASS Rakazo offline selection and removal')
}
if(existsSync(resolve(host,'channel.js'))){
  const {install}=await import(file('channel.js'))
  let phone
  const stub={ctx:{effect(){},on(){}},state:{bots:{},rooms:{},agents:{}},chatOf:id=>id,
    phoneServe:fn=>{phone=fn},readOnly:()=>undefined,load:async()=>{},refresh:async()=>{}}
  install(stub)
  for(const op of ['probe','select']){
    assert.equal((await phone('hive-mcp',{op})).error.code,'bot/refused')
    assert.equal((await stub.channelCall('hive-mcp',{op},null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  console.log('PASS installed dispatcher denies phone and embedded page')
}
