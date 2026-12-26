import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
import {blocks} from './chat-products.mjs'

const require = createRequire(import.meta.url)
const compiler = () => require('./upstream/page-kit/compiler.cjs')
const invalid = () => { throw new Error('Conversation unavailable. Reopen the chat.') }
const take = 40
const digest = value => createHash('sha256').update(JSON.stringify(value)).digest('hex')
const pair = (m,a,b) => m && (m.from===a && m.to===b || m.from===b && m.to===a)
const safeHead = (s,n) => s.slice(0,n).toWellFormed()

// Only the delivered subset of the DS-Bot pair ledger is visible. A room
// transcript, an unrelated DM or a tool invocation is never appended here.
export async function peerHistory(rt, {a,b,op,before,version,id}, mask, getKit=compiler) {
  const {bots} = rt.state
  function known(key) {
    if (typeof key!=='string' || !Object.hasOwn(bots,key) || rt.deletingBots?.has(key)) invalid()
    return bots[key]
  }
  const mine = known(a)
  if (op==='list') {
    const latest = [], counts = new Map()
    for (const [other,bot] of Object.entries(bots)) {
      if (a===other || rt.deletingBots?.has(other)) continue
      const {last,size} = rt.peerLog(a,other)
      if (!pair(last,a,other)) continue
      counts.set(other,size)
      const text = mine.private || bot.private ? '' : safeHead(mask(last.text ?? ''),150)
      latest.push({id:last.id,createdAt:new Date(last.time).toISOString(),
        blocks:[last.from===a
          ? {kind:'bot_message_sent',toBotId:other,toBotName:bot.name,text}
          : {kind:'bot_message_received',fromBotId:other,fromBotName:bot.name,text}]})
    }
    return getKit().peerConversations(latest).map(({peerBotId,lastText,lastAt})=>({
      id:peerBotId,text:lastText,at:lastAt,count:counts.get(peerBotId)
    }))
  }
  const other = known(b)
  if (a===b) invalid()
  if (op==='whole') {
    const record = rt.exchangeOf(id,a,b)
    if (!pair(record,a,b)) invalid()
    const result = await rt.exchangeText(record)
    if (mine!==known(a) || other!==known(b) || !pair(rt.exchangeOf(id,a,b),a,b)) invalid()
    const text=mask(result.text)
    return {text,whole:result.whole===true,redacted:text!==result.text}
  }
  if (op!=='page') invalid()
  const {rows,size,last} = rt.peerLog(a,b)
  const stamp = digest([a,b,size,last?.id,last?.time,last?.text])
  if (before===undefined && version===stamp) return {unchanged:true,version:stamp}
  if (before!==undefined && (version!==stamp || !Number.isSafeInteger(before) || before<1 || before>=size)) invalid()
  const end = before ?? size, start = Math.max(0,end-take)
  const messages = rows(start,end).map(m=>{
    if (!pair(m,a,b) && !(m.from==='user' && (m.to===a || m.to===b))) invalid()
    const full = mask(m.text ?? ''), text = safeHead(full,2000)
    const visible = {id:m.id,from:m.from,to:m.to,time:m.time,text,role:m.role,workRef:m.workRef}
    if (m.length || text.length<full.length) {
      if (m.files?.length && m.length) visible.document=true
      visible.length=m.length ?? full.length
      visible.displayLength=m.displayLength
    }
    // Peer cards are read-only. Never hand attachments, link targets or a
    // direct chat's shopping/cart capability to an exchange.
    if (text.includes('products')) {
      visible.cards=blocks(text,mask,getKit()).map(({raw,items})=>({
        raw,items:items.map(({title,store,price,variant,badge})=>({title,store,price,variant,badge}))
      }))
    }
    return visible
  })
  return {messages,olderCursor:start || null,version:stamp}
}
