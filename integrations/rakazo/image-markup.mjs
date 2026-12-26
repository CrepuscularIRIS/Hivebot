// Bind both staged images to the audience that owned the original. Nothing
// gets a permanent file until DS-Bot accepts the send as a user message.
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const invalid=()=>{throw Object.assign(Error('Reopen the picture in its original chat.'),{code:'bot/refused'})}

export function checkPair(images,sessionId,remote){
  const pair=images.find(entry=>entry?.hivePair)?.hivePair
  if(!pair)return
  if(remote||images.length!==2||pair.sessionId!==sessionId||
     images.some((entry,i)=>entry?.hivePair!==pair||entry.hiveIndex!==i))invalid()
  pair.check()
}

export function discardPair(staged,id,ownerMatches){
  const first=staged.get(id)
  if(!first?.hivePair||!ownerMatches(first))return
  for(const key of first.hivePair.ids){
    if(staged.get(key)?.hivePair===first.hivePair)staged.delete(key)
  }
}

export async function preparePair(rt,req,staged,stage,signal,renderer=require('./upstream/page-kit/image-render.cjs')){
  const {id,sessionId,group,artifactId,marks}=req
  if(typeof id!=='string'||!id||typeof sessionId!=='string'||!sessionId||
     typeof group!=='boolean'||typeof artifactId!=='string'||!/^sha256:[0-9a-f]{64}$/.test(artifactId)||
     !Array.isArray(marks)||marks.length>20||!renderer.ImageMarksSchema.safeParse(marks).success)invalid()
  const lease=rt.teamWriteLease()
  const lookup=()=>group?rt.roomOf(id):rt.botOf(id)
  const owner=lookup()
  function check(){
    rt.assertTeamWriteLease(lease)
    if(!owner||owner!==lookup()||owner.id!==id||
       (group?rt.sessionOfRoom(owner):rt.chatOf(id))!==sessionId)invalid()
  }
  check()
  const ids=[]
  const pair={ids,sessionId,check}
  try{
    return await renderer.withMarkupRenderSlot(async()=>{
      signal?.throwIfAborted()
      check()
      const image=await rt.mobileEndpoint('image',{sessionId,attachmentId:artifactId,preview:false})
      check()
      if(!['image/png','image/webp','image/jpeg'].includes(image?.mime)||typeof image.data!=='string')invalid()
      const marked=await renderer.renderImageMarkup(Buffer.from(image.data,'base64'),marks)
      const name=typeof req.name==='string'&&req.name.trim()?req.name:'picture'
      const stem=name.replace(/\.[^.]+$/,'')||'picture'
      const suffix='-marked.'+({'image/png':'png','image/webp':'webp','image/jpeg':'jpg'})[marked.mimeType]
      for(const item of [{mediaType:image.mime,data:image.data,name},
        {mediaType:marked.mimeType,data:Buffer.from(marked.bytes).toString('base64'),name:stem.slice(0,255-suffix.length)+suffix}]){
        signal?.throwIfAborted()
        check()
        const result=await stage(item)
        const key=result?.value?.id
        const entry=staged.get(key)
        if(!result?.ok||!entry)invalid()
        entry.hivePair=pair
        entry.hiveIndex=ids.length
        ids.push(key)
      }
      signal?.throwIfAborted()
      check()
      if(ids.some(key=>staged.get(key)?.hivePair!==pair))invalid()
      return {id:ids[0],images:ids.slice()}
    },signal)
  }catch(error){
    for(const key of ids)staged.delete(key)
    throw error
  }
}
