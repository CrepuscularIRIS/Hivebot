import { createHash } from 'node:crypto'
import { readFileSync, writeFileSync, renameSync, existsSync, copyFileSync } from 'node:fs'
import { join } from 'node:path'

const dir = join(process.env.DSBOT_APP, 'resources/app/node_modules/ds-bot/src/host')
const prepare = (name, hash, edits) => {
  const file = join(dir,name)
  const backup = file + '.before-pstack'
  const current = readFileSync(file,'utf8')
  const original = existsSync(backup) ? readFileSync(backup,'utf8') : current
  if (createHash('sha256').update(original).digest('hex') !== hash) throw Error('Unsupported DS Bot build: ' + name)
  let patched = "import * as flow from './pstack-flow.mjs'\n" + original
  for (const [anchor, replacement] of edits) {
    if (patched.split(anchor).length !== 2) throw Error('Unexpected host hook: ' + anchor)
    patched = patched.replace(anchor, () => replacement)
  }
  if (current !== original && current !== patched) throw Error('Unexpected local changes in ' + file)
  return () => {
    if (!existsSync(backup)) writeFileSync(backup, original, {flag:'wx',mode:0o600})
    if (current === patched) return
    writeFileSync(file+'.next',patched,{mode:0o600})
    renameSync(file+'.next',file)
  }
}

const goals = prepare('goals.js','a022a735670bb9e407c8a1b806f1e999517bef6bc61cbf2dd0c41174102ede88',[
  ['next.startedAt = now','next.startedAt = now\n  flow.startFlow(room, next)'],
  ['goal.stages = [...keep, ...replacement]', `if (goal.flow === 1) for (const t of replacement[0].tasks) t.status = 'pending'
    goal.stages = [...keep, ...replacement]`],
  ["stage.status = 'passed'", `const objection = flow.stageError(room, stage)
  if (objection) return {error: objection}
  stage.status = 'passed'`],
  ['if (only !== undefined && task.botId !== only.id) continue',`if (only !== undefined && task.botId !== only.id &&
        !(goal.flow === 1 && task.botId === memberOf('Verify')?.id)) continue
    if (goal.flow === 1) flow.resetEvidence(task)`],
  ['if (task.botId !== botId || task.status !== from) continue',`if (task.botId !== botId) continue
    if (task.status !== from && !(goal.flow === 1 && to === 'working' && ['reported','done'].includes(task.status))) continue
    if (goal.flow === 1) {
      if (to === 'reported') flow.recordReport(room, task)
      else delete task.reportedCards
    }`],
  ['function ledgerLines(goal)', 'function ledgerLines(goal, room)'],
  ['...ledgerLines(goal),', '...ledgerLines(goal, room),'],
  ['return ledgerLines(goal).join', 'return ledgerLines(goal, room).join'],
  ['[${TASK_LABEL[task.status]}]${task.note', '[${TASK_LABEL[task.status]}]${flow.boardLine(room, task)}${task.note'],
  ['const idTag = (botCounts.get(task.botId) ?? 0) > 1 && task.id', 'const idTag = (goal.flow === 1 || (botCounts.get(task.botId) ?? 0) > 1) && task.id'],
  ['else for (const task of tasks) lines.push(`Your task in it:', `else if (goal.flow === 1) {
        for (const t of tasks) lines.push('[' + t.id + '] ' + t.task + ' (' + TASK_LABEL[t.status] + ')')
        lines.push('Pstack Flow v1 · Use group_task to open a card for each assigned task with its [tN] prefix. Complete it with evidence before reporting. Reuse current cards, open fresh ones for rework.')
      } else for (const task of tasks) lines.push(\`Your task in it:`],
])
const board = prepare('tasks.js','8c9d766d862d6fe2e6e155e4ac2eb906e6d168ad8d7fc393ab2c1eae4d742699',[
  ['tasksOf(room)[task.id] = task',`const error = flow.bindCard(room, task)
    if (error) return {error}
    tasksOf(room)[task.id] = task`]
])
const dest = join(dir,'pstack-flow.mjs')
copyFileSync(new URL('./pstack-flow.mjs',import.meta.url),dest+'.next')
renameSync(dest+'.next',dest)
board()
goals()
