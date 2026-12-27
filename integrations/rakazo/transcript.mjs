// Bridge Rakazo's scroll geometry to DS-Bot's session, event and live turn keys.
// There is no event ID until a streaming response is committed.
const rows=node=>Array.from(node?.querySelectorAll?.('[data-bt-message-role]') ?? [])
const liveKey=d=>JSON.stringify([d.btMessageSession,d.btMessageRole,d.btMessageTurn])
const key=d=>d.btMessageId ? JSON.stringify([d.btMessageSession,d.btMessageRole,d.btMessageId]) : liveKey(d)

export function beforeSend(node){
  return new Set(rows(node).map(row=>key(row.dataset)))
}

export function replyLimit(node,request,scroll){
  if(!request.current)return null
  const messages=rows(node)
  const first=messages.findLastIndex(({dataset:d})=>request.current.has(key(d)) || request.current.has(liveKey(d)))+1
  // Ignore older pages, cached sessions and any pre-send welcome message.
  const prompt=messages.findIndex(({dataset:d},i)=>i>=first && d.btMessageRole==='prompt')
  if(prompt<0)return null
  const row=messages.find(({dataset:d},i)=>i>prompt && d.btMessageRole==='response')
  if(!row)return null
  const top=parseFloat(getComputedStyle(node).scrollPaddingTop)||0
  return scroll.replyStartScrollTop(node,row,top)
}

// Capture on receipt, not when dispatching the request. The reader may have
// scrolled during the fetch. DOM offsets are relative to nested DS-Bot rows,
// so map them to a common space before consulting firstVisibleTranscriptRow.
const saved=new WeakMap()
export function beforePrepend(node,keep,scroll){
  const distance=node.scrollHeight-node.scrollTop
  saved.delete(keep)
  if(node.getAttribute?.('data-bt-following-tail')!=='false')return distance
  const origin=node.getBoundingClientRect().top
  const padding=parseFloat(getComputedStyle(node).scrollPaddingTop)||0
  const items=rows(node).filter(el=>el.dataset.btMessageId)
  const anchor=scroll.firstVisibleTranscriptRow({
    scrollTop:padding,
    *querySelectorAll(){
      for(const el of items){
        const rect=el.getBoundingClientRect()
        if(rect.height)yield {el,offsetTop:rect.top-origin,offsetHeight:rect.height}
      }
    }
  })
  if(anchor)saved.set(keep,{node,distance,id:key(anchor.el.dataset),y:anchor.offsetTop})
  return distance
}

export function afterPrepend(node,keep){
  const anchor=saved.get(keep)
  saved.delete(keep)
  if(anchor?.node===node && anchor.distance===keep.current){
    const row=rows(node).find(el=>key(el.dataset)===anchor.id)
    if(row){
      const rect=row.getBoundingClientRect()
      if(rect.height)return node.scrollTop+rect.top-node.getBoundingClientRect().top-anchor.y
    }
  }
  // DS-Bot's own estimate still applies for unmounted virtual rows.
  return node.scrollHeight-keep.current
}
