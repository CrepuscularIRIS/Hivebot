// Only local navigation. No forwarding to websites, plugin handlers, or Electron command lines.
import { randomUUID } from 'node:crypto'
import { readFileSync, unlinkSync } from 'node:fs'
import { join } from 'node:path'
const kinds = new Set(['overview','general','account','appearance','models','bots','groups',
  'schedules','connectors','computer','plugins','usage','shortcuts','browser','capabilities','phone'])
export function parseLink(value, profile) {
  if (typeof value!=='string' || value.length>384 || /[^\x21-\x7e]/.test(value)) return null
  const match=/^hivebot:\/\/(team|preview)\/app(?:\/(g\/)?([A-Za-z0-9_-][A-Za-z0-9_.:-]{0,159}))?\?space=(main|[a-f0-9]{16})(?:&settings=([a-z-]+))?$/.exec(value)
  if (!match || match[1]!==profile) return null
  const [, ,group,id,space,page]=match
  if (page && (id || !kinds.has(page))) return null
  return {space,kind:page?'settings':group?'room':id?'bot':'home',id,page}
}
export function inboxForLinks(profile, clock=Date.now) {
  let item
  const current=()=>item && item.until>clock() ? item : undefined
  return {
    offer(value,activate) {
      if(current())return false
      const target=parseLink(value,profile) ?? {kind:'invalid'}
      if(!activate())return false
      item={value:target.kind==='invalid'?null:value,target,ticket:randomUUID(),until:clock()+120000}
      return true
    },
    peek(){
      const q=current()
      return q?{ticket:q.ticket,target:q.target}:null
    },
    take(ticket,space) {
      const q=current()
      if(!q || q.ticket!==ticket || (space && q.target.space!==space))return null
      item=undefined
      return q
    },
    initial(dir) {
      const path=join(dir,'incoming')
      try{
        const value=readFileSync(path,'utf8')
        unlinkSync(path)
        this.offer(value,()=>true)
      }catch{/* No link on ordinary startup or recovery. */}
    },
  }
}
