import {test} from 'node:test'
import assert from 'node:assert/strict'
import {deliverHelper} from './helper-delivery.mjs'

const args={parent:'dm',id:'child',content:[{type:'text',text:'Continue'}],requestId:'r',
  mode:'queue',files:[],timeZone:'UTC'}

function environment(){
  const prompts=[],pages=[]
  const destination={kind:'subagent',parentSessionId:'dm',childSessionId:'child',mode:'continuable'}
  const catalog={type:'subagent/catalog',data:{childId:'child',mode:'continuable'}}
  const rt={
    ctx:{sessionController:{async page(request){
      pages.push(request)
      assert.deepEqual(request,{address:destination,maxMessages:1})
      return {records:[],hasMore:false,cursor:23}
    }},get(name){
      assert.equal(name,'subagents')
      return {async prompt(request,signal){
        assert.equal(signal.aborted,false)
        prompts.push(request)
        return {messageId:'admitted'}
      }}
    }},
    resolveAgent:async id=>({session:{header:{id}}}),
    readOnly:()=>undefined,groupOwners:new Map(),
    selfOf:id=>id==='dm'?'nova':undefined,
    botOf:id=>id==='nova'?{}:undefined,
    chatOf:()=> 'dm',roomOf:()=>undefined,
    findAdmittedForSend:async()=>({admitted:false}),
    readSessionEvidence:async id=>{
      assert.equal(id,'dm')
      return {status:'ok',events:[catalog]}
    }
  }
  return {rt,prompts,pages,catalog}
}

test('child follow-up uses the typed DSH route, keeps identity, zone, mode and evidence boundary',async()=>{
  const {rt,prompts,pages}=environment()
  for(const mode of ['queue','steer']){
    const requestId=mode
    assert.deepEqual(await deliverHelper(rt,{...args,requestId,mode}),{sessionId:'child',requestId})
    assert.deepEqual(prompts.at(-1),{childSessionId:'child',requestId,content:args.content,delivery:mode,clientTimeZone:'UTC'})
  }
  assert.equal(pages.length,2)
  assert.equal(prompts.length,2)
})

test('refuse the wrong owner, child, mode, group, role, stale or missing records before delivery',async()=>{
  for(const change of [
    ({rt})=>{rt.selfOf=()=>undefined},({rt})=>{rt.botOf=()=>({})},
    ({rt})=>{rt.roomOf=()=>({})},({rt})=>{rt.groupOwners.set('child','room')},
    ({rt})=>{rt.readOnly=()=>true},({rt})=>{rt.chatOf=()=> 'other'},
    ({catalog})=>{catalog.type='user/message'},
    ({catalog})=>{catalog.data.mode='one-shot'},({catalog})=>{catalog.data.mode='external'},
    ({catalog})=>{catalog.data.childId='another'},({rt})=>{rt.readSessionEvidence=async()=>({status:'not_found'})},
    ({rt})=>{rt.ctx.sessionController.page=async()=>{throw Error('subagent/unauthorized')}},
    ({rt})=>{rt.findAdmittedForSend=async()=>{rt.chatOf=()=> 'changed';return {admitted:false}}},
    ({rt})=>{rt.findAdmittedForSend=async()=>({admitted:true,sessionId:'another'})},
  ]){
    const env=environment()
    change(env)
    await assert.rejects(deliverHelper(env.rt,args))
    assert.equal(env.prompts.length,0)
  }
})

test('no duplicate acceptance or silent loss of unsupported attachments',async()=>{
  const {rt,prompts}=environment()
  rt.findAdmittedForSend=async req=>{
    assert.equal(req.targetOnly,true)
    return {admitted:true,sessionId:'child',durable:true,userMessage:true}
  }
  assert.deepEqual(await deliverHelper(rt,args),{alreadyAdmitted:true,durable:true,userMessage:true,sessionId:'child',requestId:'r'})
  await assert.rejects(deliverHelper(rt,{...args,files:[{}]}),/Remove the file/)
  await assert.rejects(deliverHelper(rt,{...args,signal:AbortSignal.abort()}))
  assert.equal(prompts.length,0)
})
