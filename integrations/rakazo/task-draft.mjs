// Companion to DS-Bot's text draft. Never persist the draft, task titles,
// instructions, file data or confirmation. An ID is not an execution grant.
const key = chat => 'hivebot:task-picks:v1:'+chat
const valid = id => typeof id==='string' && /^[-\w]{1,128}$/.test(id)
const nonce = id => typeof id==='string' && /^[\da-f-]{36}$/.test(id)

export function loadPicks(chat,storage){
  if(!valid(chat))return null
  try{
    const value=JSON.parse((storage??globalThis.localStorage).getItem(key(chat)))
    if(!Array.isArray(value?.items)||!value.items.length||value.items.length>64)return null
    if(value.clientNonce!==null&&!nonce(value.clientNonce))return null
    const ids=new Set()
    const items=[]
    for(const {id,revision} of value.items){
      if(!valid(id)||ids.has(id)||typeof revision!=='string'||!/^[\da-f]{64}$/.test(revision))return null
      ids.add(id)
      items.push({id,revision})
    }
    return {items,clientNonce:value.clientNonce}
  }catch{return null}
}

// Compare the previous snapshot before replacing it. A late response from one
// window must not delete a newer selection saved by a different window.
export function writePicks(chat,previous,rows,clientNonce=null,storage){
  if(!valid(chat)||JSON.stringify(loadPicks(chat,storage))!==JSON.stringify(previous))return false
  const items=rows.map(({id,revision})=>({id,revision}))
  try{
    const target=storage??globalThis.localStorage
    if(!items.length)target.removeItem(key(chat))
    else target.setItem(key(chat),JSON.stringify({items,clientNonce}))
    return true
  }catch{return false}
}

export function restorePicks(saved,rows){
  if(!saved||saved.clientNonce!==null)return null
  const result=saved.items.map(ref=>rows.find(row=>row.id===ref.id&&row.revision===ref.revision))
  return result.every(Boolean)?result:null
}
