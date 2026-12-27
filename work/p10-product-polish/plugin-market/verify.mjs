import assert from 'node:assert/strict'
import {existsSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
process.env.DS_BOT_APP='1'
const host=resolve(process.argv[2])
const file=name=>pathToFileURL(resolve(host,name)).href
const {marketHost,githubText}=await import(file('plugin-market.mjs'))
const lead={capabilities:['kept'],packs:['group']}
const items={group:{kind:'pack',name:'group',items:['kept']}}
let lease=1,requests=0,failed=false,writes=0
const rt={state:{bots:{lead}},teamWriteLease:()=>lease,assertTeamWriteLease:l=>assert.equal(l,lease),readOnly(){}}
const run=marketHost(rt,{
  library:()=>items,build:def=>({...def,approved:true}),serialize:fn=>fn(),
  async commit({apply,rollback}){
    const before=structuredClone({items,lead})
    apply()
    rollback()
    assert.deepEqual({items,lead},before)
    if(failed)throw Error('disk')
    apply()
    writes++
  },
  reconcile(){},read:async()=>{requests++;throw new TypeError('fetch failed')}
})
const source='example:mcp-server'
assert.equal((await run({op:'catalog'})).entries.length,4)
assert.deepEqual((await run({op:'catalog',query:'hell wor'})).entries.map(e=>e.source),['example:hello-world'])
const curated=await run({op:'preview',source:'rakazo://skills/find-skills'})
assert.equal(curated.preview.components[0].name,'find-skills')
assert.equal((await run({op:'preview',source:curated.preview.fetchSource})).preview.digest,curated.preview.digest)
const url='https://github.com/elie222/rakazo#examples/plugins/hello-world'
assert.equal((await run({op:'preview',source:url})).reason,'network')
assert.equal(requests,0)
for(const u of ['http://raw.githubusercontent.com/file','https://user@api.github.com/repos/a/b/commits','https://example.com','https://api.github.com/user'])
  await assert.rejects(githubText(u,100),{market:'source'})
for(let i=0;i<2;i++){
  const data=await run({op:'catalog',online:true})
  assert.deepEqual(data.unavailable.sort(),['Cursor','xAI'])
  assert.equal(data.entries.length,5)
  assert.equal(data.incomplete,true)
  assert.equal(requests,2*(i+1))
}
assert.equal((await run({op:'preview',source:url,online:true})).ok,false)
console.log('PASS local search, pinned curated skill, opt-in GitHub, failed catalog retry, origin restrictions')
async function plan(){
  const {token,revision,preview}=await run({op:'preview',source})
  assert.deepEqual(preview.components.map(c=>c.name),['search-docs','docs'])
  assert.ok(!JSON.stringify(preview).includes('Read relevant results'))
  return {op:'apply',source,token,revision,digest:preview.digest,parts:['skills','connector']}
}
const expired=await plan()
const clock=Date.now
try{
  Date.now=()=>clock()+600001
  assert.equal((await run(expired)).reason,'stale')
}finally{Date.now=clock}
const old=await plan()
lease++
assert.equal((await run(old)).ok,false)
const p=await plan()
for(const diff of [{source:'other'},{digest:'other'},{token:'forged'},{revision:null}])
  assert.equal((await run({...p,...diff})).reason,'stale')
for(const parts of [[],['other'],['skills','skills']])
  assert.equal((await run({...p,parts})).reason,'format')
items.docs={kind:'skill',name:'docs',content:'personal'}
assert.equal((await run(p)).reason,'stale')
assert.equal((await run(await plan())).reason,'conflict')
assert.equal(items.docs.content,'personal')
assert.equal(items['search-docs'],undefined)
delete items.docs
failed=true
assert.equal((await run(p)).ok,false)
assert.equal(writes,0)
assert.deepEqual(Object.keys(items),['group'])
failed=false
assert.equal((await run(p)).ok,true)
assert.equal((await run(p)).ok,false)
assert.equal(items.docs.hiveManaged,true)
assert.deepEqual(lead.capabilities,['kept'])
assert.equal((await run({op:'list'})).installed.length,1)
items.docs.hivePackage.digest='changed'
assert.equal((await run(await plan())).reason,'version')
items.docs.hivePackage.digest=p.digest
console.log('PASS expiry, team change, stale library, digest, forged parts, version, conflict, rollback and retry')
items.group.items.push('docs','search-docs')
lead.capabilities.push('docs','search-docs')
const change={...await plan(),parts:['skills']}
assert.equal((await run(change)).ok,true)
assert.deepEqual(items.group.items,['kept','search-docs'])
const remove={op:'remove',source,revision:(await run({op:'list'})).revision}
failed=true
assert.equal((await run(remove)).ok,false)
assert.deepEqual(lead.capabilities,['kept','search-docs'])
assert.ok(items['search-docs'])
failed=false
assert.deepEqual((await run(remove)).installed,[])
assert.deepEqual(lead,{capabilities:['kept'],packs:['group']})
assert.deepEqual(items.group.items,['kept'])
assert.equal(writes,3)
console.log('PASS partial change, pack and Bot references, failed delete rollback and confirmed removal')
if(existsSync(resolve(host,'channel.js'))){
  const {install}=await import(file('channel.js'))
  let phone
  const stub={ctx:{effect(){},on(){}},state:{bots:{},rooms:{},agents:{}},chatOf:id=>id,
    phoneServe:fn=>{phone=fn},readOnly:()=>undefined,load:async()=>{},refresh:async()=>{}}
  install(stub)
  for(const op of ['catalog','preview','apply','remove']){
    assert.equal((await phone('hive-market',{op})).error.code,'bot/refused')
    assert.equal((await stub.channelCall('hive-market',{op},null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  console.log('PASS installed dispatcher denies phone and embedded page')
}
