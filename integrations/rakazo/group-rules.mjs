import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)
export const upstreamRules = () => require('./upstream/page-kit/compiler.cjs')

export function groupSnapshot(state, room) {
  return {
    id:room.id, name:room.name, admin:room.admin, phase:room.hiveArchive,
    members:room.members.map(botId => {
      const bot = Object.hasOwn(state.bots,botId) && state.bots[botId]
      if (!bot) throw new Error('Group membership changed. Refresh the preview.')
      return {botId, bot:{name:bot.name, archivedAt:bot.hiveArchive ?? null}}
    })
  }
}

export function removalPlan(state, id, rules) {
  const groups = Object.values(state.rooms).filter(r => r.members.includes(id))
    .map(room => groupSnapshot(state, room)).sort((a,b)=>a.id.localeCompare(b.id))
  const dissolved = new Set(rules.groupsDissolvedByRemovingBot(groups,id).map(r=>r.id))
  return {groups, dissolved}
}

export function duplicatePlan(state, room, rules) {
  const {members} = groupSnapshot(state,room)
  if (room.hiveArchive || members.length < rules.GROUP_MEMBER_MIN || members.length > rules.GROUP_MEMBER_MAX ||
    members.some(({botId,bot})=> !rules.canJoinGroup({
      archivedAt:bot.archivedAt, access:state.bots[botId].private ? 'selected' : 'space'
    }))) throw new Error('A copy needs 2–10 active, non-private Bots. Check group membership first.')
  // DS-Bot has unique 60-code-unit group titles. Keep the suffix for long titles.
  const copy = rules.duplicateBotName(room.name) || 'Group copy'
  const occupied = new Set(Object.values(state.rooms).map(r=>r.name.toLowerCase()))
  for (let i=1;i<=occupied.size+1;i++) {
    const suffix = i===1 ? ' copy' : ' copy '+i
    const name = copy.slice(0,-5).slice(0,60-suffix.length).toWellFormed().trimEnd()+suffix
    if (!occupied.has(name.toLowerCase())) return {name,members:[...room.members]}
  }
}
