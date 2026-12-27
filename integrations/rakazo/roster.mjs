// One list per section. Manual positions survive activity but never follow
// a conversation into a different section. Keep native order until first edit.
export const GROUP_LIMIT = 10
const section = item => item.sectionId ?? null
const rank = item => item.hiveOrder?.section === section(item) &&
  Number.isSafeInteger(item.hiveOrder.index) && item.hiveOrder.index >= 0 ? item.hiveOrder.index : null
const score = item => rank(item) ?? Number.MAX_SAFE_INTEGER
const equal = (a,b) => Array.isArray(a) && a.length === b.length && a.every((x,i) => x === b[i])

export function manualOrder(entries) {
  // Native order already puts pins first. Stable sort keeps the original
  // activity order for all ties and for entries without a manual position.
  return entries.slice().sort((a,b) => a.item.pinned || b.item.pinned
    ? Number(!!b.item.pinned) - Number(!!a.item.pinned) : score(a.item) - score(b.item))
}

export function rowAction(source, dest) {
  if (!source || !dest || source.item.id === dest.item.id || source.item.hidden || dest.item.hidden) return null
  const a = source.item, b = dest.item
  if (source.kind === 'bot' && dest.kind === 'room') {
    if (a.private) return 'private'
    if (!Array.isArray(b.members) || b.members.includes(a.id)) return 'member'
    if (b.members.length >= GROUP_LIMIT) return 'full'
    return 'join'
  }
  if (!!a.pinned !== !!b.pinned) return null
  if (a.pinned) return 'pin'
  if (section(a) !== section(b)) return 'move'
  return 'order'
}

export function joinSnapshot(bot, room) {
  return {
    bot:bot.id, name:bot.name, room:room.id, title:room.name, members:[...room.members].sort(),
    permission:room.permission ?? null, folder:room.workDir ?? null, extra:[...(room.extraDirs ?? [])],
  }
}

export function sameJoin(request, bot, room) {
  if (!request || !bot || !room || rowAction({kind:'bot',item:bot},{kind:'room',item:room}) !== 'join') return false
  const live = joinSnapshot(bot, room)
  return Object.keys(live).every(k => Array.isArray(live[k]) ? equal(request[k],live[k]) : request[k] === live[k])
}

const cohort = (entries,owner) => entries.filter(e => !e.pinned && section(e) === owner)
const fingerprint = items => JSON.stringify(items.map(x=>[x.id,rank(x),!!x.hidden]).sort(([a],[b])=>a<b?-1:a>b?1:0))

export function chatMove(ctx, id, targetId, position) {
  const selected = ctx.order.find(e=>e.item.id === id)?.item
  if (!selected || selected.pinned || selected.hidden || ctx.readOnly) return null
  const owner = section(selected)
  const baseOrder = cohort(ctx.order.map(e=>e.item),owner).filter(e=>!e.hidden).map(e=>e.id)
  const expected = fingerprint(cohort(ctx.allEntries.map(e=>e.item),owner))
  return {list:'chats', moveId:id, targetId, position, sectionId:owner, baseOrder, expected}
}

// The host checks membership, ranks and visibility at staging and again immediately
// before the atomic rename. Hidden and snoozed rows never become drag targets.
export function chatPlan(entries, req, reorder) {
  const owner = req.sectionId
  const invalid = () => { throw new Error('The chat list changed. Drag again.') }
  if (!(owner === null || typeof owner === 'string')) invalid()
  const peers = cohort(entries,owner)
  const ids = req.baseOrder
  if (req.expected !== fingerprint(peers) || !Array.isArray(ids) || ids.length > peers.length) invalid()
  const byId = new Map(peers.map(x=>[x.id,x]))
  const visible = new Map(ids.map((id,i)=>[id,i]))
  if (visible.size !== ids.length || ids.some(id=>!byId.has(id) || byId.get(id).hidden) ||
      !visible.has(req.moveId)) invalid()
  if (req.position === 'reset') return peers.map(item=>({item,next:undefined}))
  if (!visible.has(req.targetId) || !['before','after'].includes(req.position)) invalid()
  const index = item => visible.get(item.id) ?? ids.length
  peers.sort((a,b)=> score(a)-score(b) || index(a)-index(b))
  if (!equal(ids, peers.filter(x=>visible.has(x.id)).map(x=>x.id))) invalid()
  const next = reorder(ids,req.moveId,req.targetId,req.position)
  if (!next) return []
  let i=0
  return peers.map((item,n)=>({
    item:visible.has(item.id) ? byId.get(next[i++]) : item,
    next:{section:owner,index:n},
  }))
}

export function publishOrder(plan) {
  const previous = plan.map(({item})=>({item,next:item.hiveOrder}))
  for (const {item,next} of plan) {
    if (next === undefined) delete item.hiveOrder
    else item.hiveOrder = next
  }
  return () => publishOrder(previous)
}
