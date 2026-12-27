// Desktop-only adapter. No new store, network, model requests or paths.
function refuse(message='Invalid memory request'){
  throw Object.assign(new Error(message),{code:'bot/refused'})
}
export function selectNote(body,entries,project){
  const matches=entries.filter(e=>e.id===body.id && e.text===body.text &&
    (e.topic??null)===body.topic && project(e.text)===e.text && project(e.topic)===e.topic)
  if(matches.length!==1)refuse('Memory changed or protected. Reopen the list and try again.')
  return matches[0]
}
export function markdown(entries,scope,secret){
  const files=new Map()
  const plain=value=>value.replace(/[\r\n]+/g,' ').replace(/[\\\x60*_[\]<>|#!&]/g,'\\$&')
  for(const row of entries){
    if(row.scope!==scope||row.expired)continue
    if(secret(row.text)||row.topic&&secret(row.topic))refuse('Protected memory cannot be exported.')
    const key=row.topic??null
    if(!files.has(key))files.set(key,[])
    files.get(key).push('- '+plain(row.text))
  }
  if(!files.size)refuse('No current notes to export.')
  return Array.from(files,([topic,lines])=>'# '+(topic===null?'MEMORY':plain(topic))+'.md\n\n'+lines.join('\n')).join('\n\n')+'\n'
}
export async function notes(rt,body){
  if(!rt.memoryEnabled||rt.readOnly()!=null||!body)refuse()
  const {botId,roomId,scope,op,text,id,topic,next}=body
  const group=scope==='group'
  if(!['own','team','group'].includes(scope)||
    typeof (group?roomId:botId)!=='string'||(group?botId:roomId)!==undefined)refuse()
  const target=group?{roomId}:{botId}
  if(!group)rt.checkAwake(botId)
  const lease=rt.teamWriteLease()
  await rt.loadSecrets?.()
  rt.assertTeamWriteLease(lease)
  if(group&&rt.groupVaultUnavailable?.())refuse('Unlock the vault first.')
  const data={...target,scope}
  if(op==='export'){
    const view=await rt.memoryEndpoint('memory-view',target)
    rt.assertTeamWriteLease(lease)
    return {markdown:markdown(view.entries,scope,rt.hiveSecretNote)}
  }
  const valid=value=>typeof value==='string'&&value.trim()&&!/[\r\n]/.test(value)
  if(!valid(text))refuse()
  if(op==='add')return rt.memoryAdd({...data,text})
  if(typeof id!=='string'||!id||(topic!==null&&!valid(topic)))refuse()
  const item={...data,text,id,topic}
  if(op==='edit'&&valid(next))return rt.memoryEdit({...item,next},true)
  if(op==='remove')return rt.hiveForgetNote(item)
  refuse()
}
