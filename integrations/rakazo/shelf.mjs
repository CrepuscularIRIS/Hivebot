// Only store sidebar preferences, never conversation contents.
export const shelfId=({kind,item})=>kind+':'+item.id
export function visible(entries,records,inbox,now) {
  return entries.filter(entry=>{
    const {kind,item}=entry
    const value=records[shelfId(entry)]
    if(value!=='archive' && !(value>now))return true
    return inbox.some(row=>kind==='room'?row.roomId===item.id:row.botId===item.id)
  })
}
export function update(records,id,action,now=Date.now()) {
  if(!/^(?:bot|room):[^\x00-\x1f]{1,200}$/.test(id))throw Error('Invalid chat')
  const next=Object.fromEntries(Object.entries(records).filter(([,v])=>v==='archive'||v>now))
  if(action==='restore')delete next[id]
  else if(action==='archive')next[id]='archive'
  else if(action==='hour'||action==='day')next[id]=now+(action==='day'?24:1)*3600000
  else throw Error('Invalid action')
  if(Object.keys(next).length>5000)throw Error('Shelf full')
  return next
}
