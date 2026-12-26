import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const require=createRequire(import.meta.url)
const kit=require(resolve(process.argv[2],'compiler.cjs'))
const {projectImages,skipImage}=await import(process.argv[3]?pathToFileURL(resolve(process.argv[3],'skip-image.mjs')):'../../../integrations/rakazo/skip-image.mjs')
const id='sha256:'+'a'.repeat(64)
const other='sha256:'+'b'.repeat(64)
const req={id:'nova',group:false,seq:4,sessionId:'chat',attachmentId:id}
const rpcId='db516e89-641d-4402-9645-062cb628aa18'
const later='45cd1710-553d-484e-8fa6-35322ae67eba'
const pic={type:'image',attachment:{attachmentId:id,name:'first.png'}}
const second={type:'image',attachment:{attachmentId:other,name:'second.png'}}
const blocks=[{kind:'image',artifactId:id},{kind:'file',artifactId:other},{kind:'image',artifactId:other,skipModel:true}]
for(const [role,who,count] of [['assistant',true,0],['user',false,0],['user',true,1]])
  assert.equal(kit.skippableMessageImages({role,blocks},who).length,count)
const marker=kit.skippedImageMarker(pic.attachment.name)
assert.equal(marker,'[image: first.png (skipped by the sender)]')
console.log('PASS Rakazo sender, role, already skipped and file exclusion, exact upstream marker')
const bot={id:'nova'},room={id:'room'},dm={role:'user',source:{kind:'user',rpcId},content:[pic,second]}
const rt={chatOwners:new Map([['chat','nova']]),teamWriteLease:()=>1,assertTeamWriteLease:n=>assert.equal(n,1),
  botOf:id=>id==='nova'?bot:null,roomOf:id=>id==='room'?room:null,
  partsOf:()=>[{sessionId:'chat',throughSeq:5}],
  readSessionEvidence:async()=>({status:'ok',events:[{type:'user/message',seq:4,data:dm}]}),
  save:async({stage,beforeCommit,commit})=>{stage()();beforeCommit();commit()}}
const project=(messages,sid='chat')=>projectImages(rt,sid,messages,a=>JSON.stringify(a.name),a=>'/elsewhere/'+a.name,kit)
const raw=[dm,{...dm,source:{kind:'user',rpcId:later}},{...dm,role:'tool'}]
assert.equal(project(raw),raw)
for(const patch of [{group:true},{id:'other'},{seq:6},{attachmentId:'sha256:'+'c'.repeat(64)}])
  await assert.rejects(skipImage(rt,{...req,...patch},kit))
for(const change of [{type:'assistant/message'},{data:{source:{kind:'user',rpcId:'api:abc'},content:[pic]}},
  {data:{source:dm.source,content:[{...pic,type:'file'}]}}]){
  const fake={...rt,readSessionEvidence:async()=>({status:'ok',events:[{type:'user/message',seq:4,data:dm,...change}]})}
  await assert.rejects(skipImage(fake,req,kit))
}
await assert.rejects(skipImage({...rt,partsOf:()=>[{sessionId:'chat',throughSeq:3}]},req,kit))
let drift=false
await assert.rejects(skipImage({...rt,botOf:()=>drift?{...bot}:bot,readSessionEvidence:()=>{drift=true;return rt.readSessionEvidence()}},req,kit))
assert.equal(bot.hiveSkipped,undefined)
console.log('PASS wrong owner, missing image, foreign part, file, assistant, external sender and mid-read owner change refused')
await skipImage(rt,req,kit)
await skipImage(rt,req,kit)
assert.equal(bot.hiveSkipped.length,1)
assert.equal(project(raw,'another'),raw)
const next=project(raw)
assert.equal(next[0].content[0].text,marker)
assert.equal(next[0].content[1],second)
assert.equal(next[1],raw[1])
assert.equal(next[2],raw[2])
assert.equal(project(next),next)
assert.equal(project([{...dm,content:[{...pic,offloaded:true}]}])[0].content[0].text,marker)
assert.equal(raw[0].content[0],pic)
console.log('PASS idempotence, offloaded image, sibling photo, duplicate bytes on later turn, original untouched')
const group={...dm,source:{kind:'bot',role:'room',roomId:'room',roomMessageIdentities:['rpc:'+rpcId]}}
const post={...group,content:[{type:'text',text:'Caption\n[Image "first.png" (read-only copy saved at "/elsewhere/first.png"), read by Test:]\nprivate OCR\n[End of image "first.png"]\nOther'},pic,second]}
assert.equal(project([post],'member')[0],post)
await skipImage(rt,{...req,id:'room',group:true},kit)
const masked=project([post],'member')[0]
assert.deepEqual(masked.content,[{type:'text',text:'Caption\n\nOther'},{type:'text',text:marker},second])
const mixed={...group,source:{...group.source,hiveImageOrigins:[rpcId,later]},content:[pic,pic]}
const once=project([mixed],'member')
assert.deepEqual(once[0].content,[{type:'text',text:marker},pic])
assert.equal(project(once,'member'),once)
console.log('PASS group scopes, old relay identity, OCR and path removed, two copies in one relay distinguished')
