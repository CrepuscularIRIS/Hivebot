// Defaults are identities, never endpoints, keys, or a guess based on a display name.
export const groupName = 'Hive Dev'
const notice = '[DS Bot Dev]\nPstack Flow v1 · 由 Hive Plan 制定方案并派工。Hive Code 负责逻辑、缺陷修复和测试，Hive Build 负责模块实现与集成。界面操作交给 Hive Desk，第二方案和架构复核交给 Hive Expert。'
const policy = '按用户授权与原生审批执行。不得代替用户批准操作。只报告已经验证的结果，附证据并说明未验证项。'
export const routes = [
  ['plan','Hive Plan','方案与派工','K3.1 Pro','team-kimi/k3.1-pro',['k3.1-pro','kimi-k3.1-pro'],
    '作为组长，先明确目标、约束、验收标准和实施方案。按群公告分工，用原生团队工具派发具体任务。明确文件归属，避免并发覆盖。复杂决策请 Hive Expert 独立出案。核对成员回报后再汇总。'],
  ['code','Hive Code','代码与测试','DeepSeek V4.1 Flash','team-ds/deepseek-v4.1-flash',['deepseek-v4.1-flash'],
    '负责核心逻辑、排障、补丁和自动化测试。独立复核集成结果，回报复现命令和测试结果。'],
  ['build','Hive Build','实现与集成','GLM 5.4','team-glm/glm-5.4',['glm-5.4'],
    '负责模块编码、跨模块集成和构建。与 Hive Code 划分修改范围，提供变更清单、复验与回滚步骤。'],
  ['desk','Hive Desk','电脑操作','HY 4.1 Flash','opencode-go/hy4-flash',['hy4-flash','hy4-flash-free'],
    '负责 Computer Use。先观察界面，仅在用户已开启电脑操控且批准的范围内操作。需要授权时停下说明，不接触密钥或其他窗口。记录步骤与可见结果。'],
  ['expert','Hive Expert','高级顾问','MiniMax M4','team-m4/MiniMax-M4',['minimax-m4'],
    '与 Hive Plan 一样能够独立分析需求、设计架构与制定完整实施方案。提供第二意见，评估风险、取舍、验证与回滚。受邀时主笔方案，与组长协调，避免重复派工。']
].map(([id,name,role,label,preferred,aliases,mission]) => ({
  id,name,role,label,preferred,aliases,instructions: '[Hivebot Dev v1 / ' + id + ']\n' + mission + policy
}))

export function planTeam(roster, selected = {}) {
  const rows = routes.map(route => {
    const options = (roster.models ?? []).filter(m => m.ref && !m.needsKey &&
      (route.id !== 'desk' || (['opencode-go/hy4-flash','opencode/hy4-flash-free'].includes(m.ref)
        && Array.isArray(m.input) && m.input.includes('image'))))
    const matches = options.filter(m => route.aliases.includes((m.id || m.ref.slice(m.ref.indexOf('/')+1)).toLowerCase()))
    const preferred = matches.find(m => m.ref === route.preferred)
      ?? matches.find(m => m.ref.startsWith('opencode-go/'))
    const ref = selected[route.id] ? options.find(m => m.ref === selected[route.id])?.ref
      : (preferred ?? (matches.length === 1 ? matches[0] : undefined))?.ref
    const existing = (roster.bots ?? []).filter(b => b.name === route.name)
    const bot = existing[0]
    const conflict = existing.length > 1 || !!bot && (!bot.id || bot.private || bot.blocked ||
      bot.instructions !== route.instructions || bot.role !== route.role || bot.model !== ref)
    return { ...route, options, ref, bot, conflict }
  })
  const rooms = (roster.rooms ?? []).filter(r => r.name === groupName)
  const room = rooms[0]
  const installed = rooms.length === 1 && room.notice === notice && room.admin === rows[0].bot?.id &&
    room.members?.length === rows.length && rows.every(r => !r.conflict && room.members.includes(r.bot?.id))
  const state = roster.readOnly ? 'readonly' : installed ? 'installed'
    : room || rows.some(r => r.conflict) ? 'conflict' : rows.some(r => !r.ref) ? 'missing' : 'ready'
  return { rows, state }
}

export async function createTeam(plan, actions) {
  if (plan.state !== 'ready') throw Error('Team setup is not ready')
  const members = []
  for (const { bot, name, role, ref, instructions } of plan.rows) {
    const member = bot ?? await actions.createBot({ name, role, instructions, model:ref, hiveQuiet:true })
    if (!member?.id || member.model !== ref) throw Error('Model mismatch: ' + name)
    members.push(member.id)
  }
  return actions.createRoom(members, { name:groupName, admin:members[0], greet:false, hiveNotice:notice })
}

// Show the actual Poteto roster instead of offering to create a second team.
// Read only. Never infer membership or authority from a name alone.
export function managedRoster(roster) {
  const bots = roster.bots ?? []
  const leader = bots.find(b => b.name === 'Lead' && b.instructions?.startsWith('[DS Bot Dev]\n'))
  if (!leader) return []
  const rooms = (roster.rooms ?? []).filter(r => r.admin === leader.id && r.mode === 'admin'
    && r.notice?.startsWith('[DS Bot Dev]\nPstack Flow v1 ·') && r.members?.includes(leader.id))
  if (!rooms.length) return []
  return bots.filter(b => !b.private && b.instructions?.startsWith('[DS Bot Dev]\n')
    && rooms.some(room => room.members.includes(b.id)))
}
