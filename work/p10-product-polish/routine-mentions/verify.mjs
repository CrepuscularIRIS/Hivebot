import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {resolve,join} from 'node:path'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
const require=createRequire(import.meta.url)
const kit=require(resolve(process.argv[2],'compiler.cjs'))
const load=(name,host=process.argv[3])=>import(host?pathToFileURL(resolve(host,name+'.mjs')):'../../../integrations/rakazo/'+name+'.mjs')
const {routineMentions}=await load('routine-mentions')
const {pageLibrary}=await load('reply-pages')
const home=mkdtempSync(join(tmpdir(),'mention-check-'))
const open=()=>pageLibrary(home,async()=>null,()=>{})
let store=open()
try{
  const chatOwners=new Map([['s1','a'],['s2','b']])
  const rt={chatOwners,botOf:id=>['a','b'].includes(id)?{id,name:id==='a'?'Lead':'Nova'}:null,
    chatOf:id=>id==='a'?'s1':'s2',groupVaultMask:()=>undefined,hivePageStore:()=>store}
  const calls=[]
  const records=[...chatOwners].map(([sessionId,id])=>({id:'task-'+id,title:'Weekly summary',prompt:'Private',
    time:'09:00',weekdays:[1],kind:'weekly',target:{kind:'session',sessionId},status:'active'}))
  const service={catalog:async()=>records,run:async({id})=>{calls.push(id);return {id}}}
  const host=()=>routineMentions(rt,()=>service,s=>s,kit)
  let handler=host()
  const call=(action,args={})=>handler({action:'mention-'+action,chat:'a',...args},()=>{})
  const {rows}=await call('list')
  const original=kit.buildComposerMentionOptions({query:'WEe',bots:[],groups:[],connectors:[],
    routines:records.map((task,i)=>({id:task.id,botId:rows[i].botId,botName:rows[i].bot,name:task.title,crons:['0 9 * * 1']}))})
  assert.equal(original.length,2)
  assert.deepEqual(rows.map(({id,name,subtitle})=>({id,name,subtitle})),original.map(({id,name,subtitle})=>({id,name,subtitle})))
  assert.ok(rows[1].subtitle.includes('Nova')&&!JSON.stringify(rows).includes('Private'))
  console.log('PASS original Rakazo composer matching, duplicate titles and schedules',rows.map(r=>r.subtitle))
  for(const [text,hasAttachments,body,send] of [['@Weekly summary',false,'',false],
    ['@Weekly summary @Weekly summary Text',false,'Text',true],['@Weekly summary',true,'',true]]){
    const plan=kit.resolveComposerSendPlan({text,mentions:[original[1],original[1]],hasAttachments})
    assert.deepEqual(plan.routineIds,['task-b'])
    assert.equal(plan.shouldSend,send)
    assert.equal(plan.trimmed,body)
    assert.ok(plan.shouldRunRoutines)
  }
  console.log('PASS pinned send plan: chip only, repeated chip plus text, attachment only')
  const items=rows.map(({id,revision})=>({id,revision}))
  const {clientNonce}=await call('preview',{items})
  const send=()=>call('run',{items,clientNonce,confirm:true})
  const result={state:'delivered',sent:2}
  assert.deepEqual(await Promise.all([send(),send()]),[result,result])
  store.dispose()
  if(process.argv[4]){
    const old=await load('reply-pages',process.argv[4])
    const prior=old.pageLibrary(home,async()=>null,()=>{})
    await prior.request({op:'list'})
    prior.dispose()
    console.log('PASS previous version reopens profile after mention batch')
  }
  store=open()
  handler=host()
  assert.deepEqual(await send(),result)
  assert.deepEqual(calls,['task-a','task-b'])
  console.log('PASS two bots in one batch, concurrent duplicate and cold replay, real SQLite, recording scheduler')
}finally{store.dispose();rmSync(home,{recursive:true,force:true})}
