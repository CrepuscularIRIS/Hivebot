// Only goals started in a template project participate. The host persists
// these fields with its ordinary room state, without a separate scheduler.
export function startFlow(room, goal) {
  if (room.notice?.startsWith('[DS Bot Dev]\nPstack Flow v1 ·')) goal.flow = 1
}

const key = (goal, task) => [goal.id, task.id, task.attempt ?? 0].join('/')

export function bindCard(room, card) {
  const goal = room.goal
  if (goal?.flow !== 1 || goal.status !== 'active') return
  const tasks = goal.stages[goal.current]?.tasks.filter(t => t.botId === card.botId)
  if (!tasks?.length) return
  const id = /^\[(t\d+)\]/.exec(card.goal)?.[1]
  const task = id ? tasks.find(t => t.id === id) : tasks.length === 1 && tasks[0]
  if (!task) return '请在卡片标题开头标明当前任务编号，任选对应的一项 ' + tasks.map(t => '[' + t.id + ']').join(' ')
  card.flowTask = key(goal, task)
}

function cards(room, task) {
  return Object.values(room.tasks ?? {}).filter(c => c.botId === task.botId &&
    c.flowTask === key(room.goal,task) && c.status !== 'cancelled')
}

export function resetEvidence(task) {
  task.attempt = (task.attempt ?? 0) + 1
  delete task.reportedCards
}

// Native report callback only. A manual edit of the goal status is not a receipt.
export function recordReport(room, task) {
  task.reportedCards = cards(room,task).filter(c => c.status === 'done' && c.result?.trim()).map(c => c.id)
}

export function stageError(room, stage) {
  if (room.goal.flow !== 1) return
  const issues = []
  for (const task of stage.tasks) {
    const list = cards(room,task)
    const open = list.find(c => c.status !== 'done' || !c.result?.trim())
    const label = '[' + task.id + '] '
    if (!list.length) issues.push(label + '成员须用 group_task open 开本轮卡并 complete 附结果')
    else if (open) issues.push(label + open.id + ' ' + open.status + '，须完成并记录结果')
    else if (task.botId !== room.admin && (!['reported','done'].includes(task.status) ||
        list.some(c => !task.reportedCards?.includes(c.id)))) {
      issues.push(label + '缺少完成后的成员回报，用 delegate_work 让成员核对并回报现有成果')
    }
  }
  if (issues.length) return 'Pstack Flow v1 · ' + issues.join('。')
}

// Inline the binding, not the member's free-form result, in the Lead ledger.
export function boardLine(room, task) {
  if (room.goal.flow !== 1) return ''
  const list = cards(room,task)
  const closed = list.filter(c => c.status === 'done' && c.result?.trim())
  const reported = list.length && closed.length === list.length &&
    (task.botId === room.admin || closed.every(c => task.reportedCards?.includes(c.id)))
  return ' · 看板 ' + closed.length + '/' + list.length + (reported ? ' 已齐' : ' 未齐')
}
