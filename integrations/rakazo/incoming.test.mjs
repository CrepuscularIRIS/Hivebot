import { test } from 'node:test'
import assert from 'node:assert/strict'
import { combine, createHandoff, MAX_TEXT, MAX_FILES } from './incoming.mjs'

const empty = {text:'',files:[]}
const file = new File(['sample'],'a.md')
const packet = (extra={}) => new File([JSON.stringify({format:'hivebot-text-1',text:'snippet',...extra})],'A.HiveShare')
test('combine keeps order and never replaces existing files or text',async()=>{
  const draft={text:'old',files:[file]}
  const next=await combine(draft,'new',[packet(),file,packet({text:'last'})])
  assert.deepEqual(next,{text:'old\n\nnew\n\nsnippet\n\nlast',files:[file,file]})
  assert.deepEqual(draft,{text:'old',files:[file]})
})
test('reject invalid, empty or actionable packets as a batch',async()=>{
  for(const invalid of [new File(['{'],'a.hiveshare'),packet({text:' '}),packet({text:'\0'}),
    packet({text:123}),packet({format:'other'}),packet({target:'a'}),packet({send:true}),
    packet({path:'/tmp/demo'}),packet({command:'open'})]){
    await assert.rejects(combine(empty,'new',[file,invalid]),/invalid/)
    assert.deepEqual(empty,{text:'',files:[]})
  }
})
test('aggregate limits also apply across multiple selections',async()=>{
  const full=await combine(empty,'a'.repeat(MAX_TEXT),Array(MAX_FILES).fill(file))
  await assert.rejects(combine(full,'',[file]),/many/)
  await assert.rejects(combine(full,'',[packet()]),/long/)
  await assert.rejects(combine(empty,'',Array(MAX_FILES+1).fill(packet())),/many/)
  await assert.rejects(combine(empty,'',[packet({text:'a'.repeat(256001)})]),/long/)
})
const recipient = (put,options={}) => ({id:'a',part:'1',active:()=>true,put,...options})
test('only the active intended chat and part receive the share, once', async()=>{
  const h=createHandoff(), received=[]
  const put=p=>{received.push(p);return true}
  for(const props of [{id:'b'},{part:'0'},{active:()=>false}]) h.receive(recipient(put,props))
  const done=h.place('a','1',empty,()=>{},500)
  await Promise.resolve()
  assert.deepEqual(received,[])
  h.receive(recipient(put))
  assert.equal(await done,true)
  h.receive(recipient(put))
  await Promise.resolve()
  assert.deepEqual(received,[empty])
})
test('late completion cannot place a cancelled share or unblock a second share',async()=>{
  const h=createHandoff(), received=[]
  h.receive(recipient(p=>{received.push(p);return true}))
  const first=Promise.withResolvers(), second=Promise.withResolvers()
  const placed=h.place('a','1','old',()=>first.promise)
  assert.equal(await h.place('a','1','overlap',()=>{}),false)
  h.cancel()
  assert.equal(await placed,false)
  const next=h.place('a','1','new',()=>second.promise)
  first.resolve()
  await Promise.resolve()
  assert.deepEqual(received,[])
  second.resolve()
  assert.equal(await next,true)
  assert.deepEqual(received,['new'])
})
test('failed navigation, duplicate composers and expired requests cannot write',async()=>{
  const h=createHandoff(), received=[]
  const put=p=>{received.push(p);return true}
  const off=h.receive(recipient(put))
  assert.equal(await h.place('a','1',empty,async()=>{throw Error()}),false)
  const other=h.receive(recipient(put))
  assert.equal(await h.place('a','1',empty,()=>{},10),false)
  off();other()
  assert.equal(await h.place('a','1',empty,()=>{},10),false)
  h.receive(recipient(put))
  await Promise.resolve()
  assert.deepEqual(received,[])
})
test('target errors leave the picker retryable',async()=>{
  const h=createHandoff()
  for (const opts of [{active:()=>{throw Error()}},{put:()=>false},{put:()=>{throw Error()}}]){
    const off=h.receive(recipient(()=>true,opts))
    assert.equal(await h.place('a','1',empty,()=>{}),false)
    off()
  }
  h.receive(recipient(()=>true))
  assert.equal(await h.place('a','1',empty,()=>{}),true)
})
