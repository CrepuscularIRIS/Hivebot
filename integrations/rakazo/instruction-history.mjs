import { randomUUID } from 'node:crypto'

// Owned by the team store, never spread into a Bot, clone, prompt or roster response.
const MAX = 20000
const clean = value => String(value ?? '').trim()
const previous = (state, id) => {
  const rows = state.hiveInstructions?.[id]
  return Array.isArray(rows) ? rows.filter(r => r && typeof r.id === 'string'
    && typeof r.instructions === 'string' && r.instructions.length <= MAX
    && typeof r.createdAt === 'string').slice(0, 20) : []
}

export function recordInstructions(state, bot, next, reason) {
  const instructions = bot.instructions ?? ''
  if (instructions === next) return
  // Native DS-Bot may already have instructions larger than Rakazo allows.
  if (instructions.length > MAX) return
  const version = { id: randomUUID(), instructions, reason, createdAt: new Date().toISOString() }
  state.hiveInstructions = { ...state.hiveInstructions,
    [bot.id]: [version, ...previous(state, bot.id)].slice(0, 20) }
}

function detail(state, bot) {
  return { instructions: bot.instructions ?? '', versions: previous(state, bot.id) }
}

function conflict() {
  throw Object.assign(new Error('Review the latest instructions before saving.'), { code: 'bot/instruction-conflict' })
}

export function instructionService(rt, liveBot, notify) {
  const { state } = rt
  return async request => {
    const { id, action, expected, head, versionId } = request
    if (typeof id !== 'string' || !Object.hasOwn(state.bots, id)) throw new Error('Unknown Bot')
    const bot = liveBot(id)
    if (!bot || bot.id !== id) throw new Error('Unknown Bot')
    const check = () => {
      if (liveBot(id) !== bot) conflict()
      rt.checkBotSettingsAccess?.(bot, undefined)
      if (action !== 'read' && (expected !== (bot.instructions ?? '')
        || head !== (previous(state, id)[0]?.id ?? null))) conflict()
    }
    check()
    if (action === 'read') return detail(state, bot)
    let next
    if (action === 'edit') {
      if (typeof request.instructions !== 'string') throw new Error('Invalid instructions')
      next = clean(request.instructions)
    } else if (action === 'restore' || action === 'undo') {
      const versions = previous(state, id)
      if (action === 'undo' && versions[0]?.id !== versionId) conflict()
      const found = versions.find(row => row.id === versionId)
      if (!found) conflict()
      next = found.instructions
    } else throw new Error('Unknown instruction action')
    if (next.length > MAX || expected.length > MAX) throw new Error('Instructions exceed 20,000 characters')
    if (next === expected) return detail(state, bot)

    // Use DS-Bot's transaction queue. Re-check inside the queue and immediately
    // before synchronous publication, including edits by native tools during I/O.
    let result
    let prev
    await rt.save({
      required: true, syncRename: true,
      stage() {
        check()
        const saved = state.hiveInstructions
        const before = bot.instructions
        recordInstructions(state, bot, next, action)
        bot.instructions = next
        result = detail(state, bot)
        return () => { state.hiveInstructions = saved; bot.instructions = before }
      },
      beforeCommit: check,
      commit() {
        prev = { name: bot.name, role: bot.role, instructions: expected, workDir: bot.workDir, hidden: bot.hidden === true }
        state.hiveInstructions = { ...state.hiveInstructions, [id]: result.versions }
        bot.instructions = next
      },
    })
    await notify(bot, prev)
    return result
  }
}
