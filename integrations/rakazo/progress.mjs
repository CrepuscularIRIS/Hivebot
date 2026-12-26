// Group goals and independent board tasks have different lifecycles.
const rank = ['blocked','review','active']
export function progress(room) {
  const goal = ['drafting','active','paused'].includes(room.goal?.status) ? room.goal : null
  const tasks = Object.values(room.tasks ?? {}).filter(t => rank.includes(t.status))
    .sort((a,b) => rank.indexOf(a.status)-rank.indexOf(b.status) || a.startedAt-b.startedAt)
  const attention = goal?.idle === true || goal?.status === 'paused' || tasks.some(t => t.status !== 'active')
  return {goal, tasks, attention, visible:!!goal || tasks.length > 0}
}
