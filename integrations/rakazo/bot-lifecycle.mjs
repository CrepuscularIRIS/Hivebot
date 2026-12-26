import { createHash } from 'node:crypto'

const hash = value => createHash('sha256').update(JSON.stringify(value)).digest('hex')
const changed = () => { throw new Error('Bot or tasks changed. Refresh the preview.') }
const belongs = (task, id) => task.botId === id && !task.roomId && task.status !== 'ended'
// Use a fingerprint, never store a copy of a task's prompt in the archive.
const key = task => hash([task.id, task.sessionId, task.title, task.prompt, task.kind, task.cron, task.script])
const active = t => t.status === 'active'

export function lifecycle(rt) {
  const pending = new Set()
  const list = () => rt.scheduleEndpoint('schedules', {}, {})
  const plans = (view, id) => view.tasks.filter(t => belongs(t, id))
  rt.checkAwake = id => {
    if (id && (pending.has(id) || rt.state.bots[id]?.hiveArchive))
      throw new Error('Bot is archived or changing. Restore it before starting work.')
  }
  rt.checkSchedule = async (endpoint, body) => {
    if (endpoint === 'schedule-create') rt.checkAwake(body.target)
    if (endpoint === 'schedule-run' || (endpoint === 'schedule-pause' && body.active === true)) {
      const found = (await list()).tasks.find(t => t.id === body.id && !t.roomId)
      rt.checkAwake(found?.botId)
    }
  }
  return async ({id, action, intent, token}) => {
    const {state} = rt
    const lease = rt.teamWriteLease()
    const bot = typeof id === 'string' && Object.hasOwn(state.bots, id) && state.bots[id]
    const check = () => {
      rt.assertTeamWriteLease(lease)
      if (!bot || state.bots[id] !== bot || rt.isMain(id)) changed()
      rt.checkBotSettingsAccess?.(bot, undefined)
    }
    check()
    if (pending.has(id) || !['archive','restore','delete'].includes(intent)) changed()
    const committing = action === 'commit'
    if (!committing && action !== 'preview') changed()
    if (committing) pending.add(id)
    try {
      const view = await list()
      check()
      if (!view.available || !view.canPause) throw new Error('Automation is not ready. Check DSH and try again.')
      const phase = bot.hiveArchive
      if (intent === 'restore' && !phase || intent === 'archive' && phase === 'archived') changed()
      const tasks = plans(view, id)
      const rooms = Object.values(state.rooms).filter(r => r.members.includes(id)).map(r => ({
        id:r.id, name:r.name, admin:r.admin === id, members:r.members.length
      }))
      const resume = new Set(state.hiveResume?.[id] ?? [])
      const restoring = intent === 'restore'
      const affected = tasks.filter(t => restoring ? t.status === 'paused' && resume.has(key(t))
        : intent === 'archive' ? active(t) : true)
      const impact = {
        id, name:bot.name, phase, rooms, busy:!!rt.workView()[id],
        tasks:affected.map(t => ({title:t.title, status:t.status})),
      }
      const signature = hash([intent, impact, tasks.map(t => [key(t),t.status,t.updatedAt]).sort()])
      if (!committing) return {...impact, token:signature}
      if (signature !== token) changed()
      if (intent === 'delete') {
        await rt.deleteBot(id)
        return {removed:true}
      }

      // The journal and phase commit together. After a crash retry only the
      // remaining schedule writes. Never resume a task that started paused.
      async function persist(next) {
        const before = {...bot}, saved = state.hiveResume
        const apply = () => {
          state.hiveResume = {...saved}
          if (next) {
            bot.hiveArchive = next
            bot.pinned = false
            delete bot.pinOrder
            state.hiveResume[id] = [...resume]
          } else {
            delete bot.hiveArchive
            delete state.hiveResume[id]
          }
        }
        await rt.save({required:true, syncRename:true, beforeCommit:check, commit:apply, stage(){
          check()
          apply()
          return () => {
            for (const field of ['hiveArchive','pinned','pinOrder']) {
              if (Object.hasOwn(before,field)) bot[field] = before[field]
              else delete bot[field]
            }
            state.hiveResume = saved
          }
        }})
      }
      if (!restoring) {
        affected.forEach(t => resume.add(key(t)))
        await persist('pausing')
        await rt.stopChat(id)
      } else await persist('restoring')
      for (const task of affected) {
        check()
        const fresh = plans(await list(), id).find(t => key(t) === key(task))
        check()
        if (!fresh || fresh.status !== task.status || task.updatedAt !== fresh.updatedAt) changed()
        await rt.scheduleEndpoint('schedule-pause', {id:task.id, sessionId:task.sessionId, active:restoring}, {})
      }
      const after = plans(await list(), id)
      check()
      if (!restoring && rt.workView()[id]) throw new Error('Stop remaining group work, then retry the archive.')
      if (after.some(t => restoring ? !active(t) && resume.has(key(t)) : active(t))) changed()
      await persist(restoring ? null : 'archived')
      return {updated:true}
    } finally {
      if (committing) pending.delete(id)
    }
  }
}
