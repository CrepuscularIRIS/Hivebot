// Exercise the installed renderer. Use DS-Bot-shaped history pages to force
// pagination and error cases that are expensive to produce via the desktop.
import {strict as assert} from 'node:assert'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const require=createRequire(import.meta.url)
const kit=require(resolve(process.argv[2],'compiler.cjs'))
const installed=process.argv[3]
const {exportConversation}=await import(installed?pathToFileURL(resolve(installed,'chat-export.mjs')):'../../../integrations/rakazo/chat-export.mjs')
const redact=installed?(await import(pathToFileURL(resolve(installed,'../shared/secret-mask.js')))).redactSecretsForLog:
  text=>text.replace(/sk-[a-z0-9]{20,}/g,'sk-[hidden]')
const bot={id:'b',name:'测试 Ａ'},room={id:'g',name:'🧩'}
const privateReq={id:'b',group:false,sessionId:'new'},groupReq={id:'g',group:true,sessionId:'public'}
const start=Date.parse('2026-09-21T12:48:09Z')
const user={kind:'user',time:start,text:'First prompt',seq:1}
const reply={kind:'bot',time:start,text:'Second',seq:2}
const token='sk-'+'0123456789'.repeat(3)
const fixture=()=>({
  state:{exchangeTurns:{old:[11]}},teamWriteLease:()=>1,assertTeamWriteLease:n=>assert.equal(n,1),
  botOf:id=>id==='b'?bot:undefined,roomOf:id=>id==='g'?room:undefined,
  chatOf:()=> 'new',sessionOfRoom:()=> 'public',
  partsOf:(b,g)=>g?[{sessionId:'public'}]:[{sessionId:'old'},{sessionId:'new'}],
  redactGroupVault:(id,s)=>s.replaceAll('private-value','[vault]'),
  chatPage:async(id,cursor)=>{
    assert.equal(id,'b')
    if(!cursor)return {sessionId:'new',items:[{...reply,text:'Final '+token}],cursor:{part:1,beforeSeq:2}}
    if(cursor.part===1)return {sessionId:'new',items:[{...user,text:'Next'}],cursor:{part:0}}
    return {sessionId:'new',items:[
      {...user,fileRefs:[{name:'C:\\hidden\\brief.txt',path:'internal'}],imageRefs:[{name:'../../photo.png'}]},
      {...reply,turn:3},{...reply,turn:3,text:'   More'},
      {...reply,text:'private relay',turn:11},{kind:'step',text:'internal tool'},
      {kind:'answer',text:'private-value',answers:['private']},{kind:'thinking',text:'internal thought'},
    ],cursor:null}
  },
  hiveExportRoom:async(id,cursor)=>({roomId:id,items:[
    {...user,text:'private-value'},{...reply,name:'Kay',text:'OK',files:[{name:'report.pdf'}]},
    {...reply,name:'Hidden',text:'pending',live:true},{...user,pending:true,text:'queued'}],cursor:null}),
})
const run=(rt=fixture(),req=privateReq,signal,lib=kit)=>exportConversation(rt,req,redact,signal,lib)
const file=await run()
assert.equal(file.fileName,'测试-a-chat.md')
assert.equal(file.markdown,'# 测试 Ａ\n\n**You** · 2026-09-21 12:48 UTC\n\nFirst prompt\n\n- photo.png\n- brief.txt\n\n**测试 Ａ** · 2026-09-21 12:48 UTC\n\nSecond\n\n   More\n\n**You** · 2026-09-21 12:48 UTC\n\nNext\n\n**测试 Ａ** · 2026-09-21 12:48 UTC\n\nFinal sk-[hidden]\n')
console.log('PASS three pages, two parts, oldest first, same-message blocks, NFKC, UTC, names only, no private turns, secret or tool activity')
const group=await run(fixture(),{...groupReq,zh:true})
assert.equal(group.fileName,'chat.md')
assert.equal(group.markdown,'# 🧩\n\n**我** · 2026-09-21 12:48 UTC\n\n[vault]\n\n**Kay** · 2026-09-21 12:48 UTC\n\nOK\n\n- report.pdf\n')
console.log('PASS group authors, vault masking, Chinese self label, no live or queued rows')
for(const patch of [{id:'elsewhere'},{group:true},{sessionId:'old'}])await assert.rejects(run(fixture(),{...privateReq,...patch}),{exportCode:'changed'})
for(const patch of [{chatOf:()=> 'another'},{botOf:()=>({...bot})},{partsOf:()=>[{sessionId:'new'}]},
    {assertTeamWriteLease:()=>{throw Error('team changed')}}]){
  const rt=fixture(),page=rt.chatPage
  rt.chatPage=async(...args)=>{Object.assign(rt,patch);return page(...args)}
  await assert.rejects(run(rt),/changed|unavailable/)
}
const bad=fixture()
bad.chatPage=async()=>({sessionId:'new',items:[user],cursor:{part:1}})
await assert.rejects(run(bad),{exportCode:'history'})
bad.chatPage=async()=>({sessionId:'new',items:[{...user,sessionId:'foreign'}]})
await assert.rejects(run(bad),{exportCode:'changed'})
bad.hiveExportRoom=async()=>{throw Error('unreadable')}
await assert.rejects(run(bad,groupReq),/unreadable/)
await assert.rejects(run(fixture(),privateReq,AbortSignal.abort()),{name:'AbortError'})
console.log('PASS stale ownership, inaccessible room, team lease, foreign row, loop, abort and missing segment fail closed')
assert.equal(kit.EXPORT_MAX_MESSAGES,20000)
assert.equal(kit.MAX_RPC_RESPONSE_BYTES,16777216)
const big=fixture()
big.chatPage=async()=>({sessionId:'new',items:Array(20001).fill(user)})
await assert.rejects(run(big),{exportCode:'long'})
big.chatPage=async()=>({sessionId:'new',items:[{...user,text:'"'.repeat(180)}]})
await assert.rejects(run(big,privateReq,undefined,{...kit,MAX_RPC_RESPONSE_BYTES:350}),{exportCode:'long'})
console.log('PASS actual 20,001 messages refused and escaped response bounded, original 16 MiB limit checked')
