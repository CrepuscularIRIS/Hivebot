import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {existsSync} from 'node:fs'

process.env.DS_BOT_APP='1'
const host=resolve(process.argv[2])
const file=name=>pathToFileURL(resolve(host,name)).href
const {marketHost}=await import(file('plugin-market.mjs'))
const search=await import(file('upstream/page-kit/plugin-search.mjs'))
assert.equal(search.SKILL_DIRECTORY_DEBOUNCE_MS,300)
assert.equal(search.skillDirectoryQuery(' word ','word').requested,true)
assert.equal(search.skillDirectoryQuery('words','word').requested,false)
const local=(name,opts={})=>({name,installedSource:name,displayName:name,keywords:[],domains:[],...opts})
const entries=[local('a'),local('b',{featured:false}),local('c',{hasConnector:true})]
assert.deepEqual(search.skillPacks(entries).map(i=>i.name),['a'])
assert.deepEqual(search.skillPacks(entries,'b').map(i=>i.name),['b'])
assert.deepEqual(search.browseSkillPacks(entries,new Set(['a']),'').map(i=>i.name),['b','c'])
assert.deepEqual(search.browseSkillPacks(entries,new Set(['a']),'a'),entries)
let lease=1,requests=0
const items={}
const rt={state:{bots:{}},teamWriteLease:()=>lease,assertTeamWriteLease:l=>assert.equal(l,lease),readOnly(){}}
let respond
const run=marketHost(rt,{
  library:()=>items,read:()=>assert.fail('GitHub must be separate'),
  directoryFetch:async (url,options)=>{
    requests++
    assert.equal(url.origin+url.pathname,'https://skills.sh/api/search')
    assert.equal(url.searchParams.get('limit'),'12')
    assert.equal(url.searchParams.get('q'),'hello world')
    assert.equal(options.redirect,'manual')
    assert.equal(options.credentials,'omit')
    assert.deepEqual(options.headers,{accept:'application/json'})
    assert.ok(options.signal instanceof AbortSignal)
    return respond()
  }
})
const query={op:'directory',online:true,query:' hello world '}
await run({op:'catalog'})
for(const bad of [{query:'x'},{query:' '.repeat(9)},{query:'x'.repeat(101)},{online:1},{online:false},{query:{}}])
  assert.equal((await run({...query,...bad})).ok,false)
assert.equal(requests,0)
const data=[
  {source:'A/Pack',name:'a',installs:1},{source:'a/pack',name:'winner',installs:5.1},
  {source:'../escape',name:'x'},{source:'no/repo/path',name:'invalid'},{source:'ok/empty',name:' '},
  ...Array.from({length:18},(_,i)=>({source:'other/repo'+i,name:'pack'+i}))]
respond=()=>Response.json({skills:data})
const {results}=await run(query)
assert.equal(results.length,12)
assert.equal(results[0].name,'winner')
assert.equal(results[0].installs,5)
assert.equal(results[0].source,'https://github.com/a/pack')
assert.equal(results[1].name,'pack0')
assert.equal(search.filterSkillDirectoryResults(results,new Set([results[0].source])).length,11)
for(const bad of [()=>new Response('redirect',{status:302}),()=>new Response('',{status:429}),
  ()=>new Response('invalid'),()=>Response.json({}),()=>{throw Error('offline')},
  ()=>new Response('{}',{headers:{'content-length':'512001'}}),()=>new Response('x'.repeat(512001))]){
  respond=bad
  assert.deepEqual(await run(query),{ok:false,reason:'directory'})
}
respond=()=>Response.json({skills:[]})
assert.deepEqual(await run(query),{ok:true,results:[]})
respond=()=>{lease++;return Response.json({skills:data})}
assert.equal((await run(query)).ok,false)
console.log('PASS opt-in, debounce, featured and installed packs, local-source exclusion, ranking, malformed results and limits')
console.log('PASS network, redirect, oversized body, malformed JSON, retry, expired team lease')

const sha='a'.repeat(40)
const files={
  'SKILL.md':'---\nname: oak\ndescription: Read the oak record\n---\nUse references/guide.md for details.',
  'references/guide.md':'Sample reference, not part of preview.'
}
const source='https://github.com/example/oak'
let reads=0
const market=marketHost(rt,{
  library:()=>items,build:({name,kind,description,content})=>({name,kind,description,content}),
  serialize:fn=>fn(),commit:async({apply})=>apply(),reconcile(){},
  read:async url=>{
    reads++
    const path=new URL(url).pathname
    if(path.endsWith('/commits'))return JSON.stringify([{sha,commit:{tree:{sha}}}])
    if(path.endsWith('/trees/'+sha))return JSON.stringify({
      tree:Object.entries(files).map(([path,text])=>({path,size:text.length,mode:'100644',type:'blob'}))})
    return files[path.split(sha+'/')[1]]
  }
})
const {preview,token,revision}=await market({op:'preview',source,online:true})
assert.deepEqual(preview.components[0].files,['references/guide.md'])
assert.ok(!JSON.stringify(preview).includes('Sample reference'))
assert.equal(reads,4)
const plan={op:'apply',source,token,revision,digest:preview.digest,parts:['skills']}
assert.equal((await market(plan)).ok,true)
assert.equal(reads,4)
assert.deepEqual(items.oak.hiveResources.files,{'references/guide.md':files['references/guide.md']})
assert.equal(items.oak.hiveResources.document,files['SKILL.md'])
console.log('PASS pinned host preview contains names only, confirmed install retains original document and text without refetch')
if(existsSync(resolve(host,'channel.js'))){
  const {install}=await import(file('channel.js'))
  let phone
  const stub={ctx:{effect(){},on(){}},state:{bots:{},rooms:{},agents:{}},chatOf:id=>id,
    phoneServe:fn=>{phone=fn},readOnly:()=>undefined,load:async()=>{},refresh:async()=>{}}
  install(stub)
  for(const op of ['directory']){
    assert.equal((await phone('hive-market',{op})).error.code,'bot/refused')
    assert.equal((await stub.channelCall('hive-market',{op},null,{validatePageAsk(){}})).error.code,'bot/refused')
  }
  console.log('PASS installed dispatcher denies phone and embedded page')
}
