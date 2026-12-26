import { createHash } from 'node:crypto'
import { duplicatePlan, groupSnapshot, removalPlan, upstreamRules } from './group-rules.mjs'

const hash = value => createHash('sha256').update(JSON.stringify(value)).digest('hex')
const changed = () => { throw new Error('Bot, group or tasks changed. Refresh the preview.') }
const active = task => task.status === 'active'
const owner = task => task.roomId || task.botId
const key = task => hash([task.id, task.sessionId, task.title, task.prompt, task.kind, task.cron, task.script])
const revision = task => [owner(task),key(task),task.status,task.updatedAt]
const signatureOf = tasks => hash(tasks.map(revision).sort())

// Group and member phases move together. Individual DSH timer writes may need
// a retry after interruption. Keep only task fingerprints in the team journal.
async function persist(rt, check, entries, next, resume) {
  const {state} = rt
  const apply = () => {
    state.hiveResume = {...state.hiveResume}
    for (const entry of entries) {
      if (next) {
        entry.hiveArchive = next
        entry.pinned = false
        delete entry.pinOrder
        state.hiveResume[entry.id] = [...resume.get(entry.id)]
      } else {
        delete entry.hiveArchive
        delete state.hiveResume[entry.id]
      }
    }
  }
  await rt.save({required:true, syncRename:true, beforeCommit:check, commit:apply, stage(){
    check()
    const saved = state.hiveResume, before = entries.map(entry=>({...entry}))
    apply()
    return () => {
      entries.forEach((entry,i)=>{
        for (const field of ['hiveArchive','pinned','pinOrder']) {
          if (Object.hasOwn(before[i],field)) entry[field] = before[i][field]
          else delete entry[field]
        }
      })
      state.hiveResume = saved
    }
  }})
}

export function lifecycle(rt, rules = upstreamRules) {
  const locked = new Set()
  const internal = Symbol('confirmed lifecycle')
  let committing = false
  const list = async () => {
    const view = await rt.scheduleEndpoint('schedules', {}, {})
    if (!view.available || !view.canPause) throw new Error('Automation is not ready. Check DSH and try again.')
    return view.tasks.filter(t=>t.status !== 'ended')
  }
  rt.guardLifecycle = (id, permit) => {
    if (locked.has(id) && permit !== internal) changed()
  }
  rt.checkAwake = id => {
    if (id && (locked.has(id) || rt.state.bots[id]?.hiveArchive || rt.roomOf?.(id)?.hiveArchive))
      throw new Error('Bot or group is archived or changing. Restore it before starting work.')
  }
  rt.checkSchedule = async (endpoint, body) => {
    if (endpoint === 'schedule-create') rt.checkAwake(body.target)
    if (endpoint === 'schedule-run' || (endpoint === 'schedule-pause' && body.active === true)) {
      const found = (await list()).find(t => t.id === body.id)
      if (found) rt.checkAwake(owner(found))
    }
  }
  return async ({id, action, intent, token, kind='bot'}) => {
    const {state} = rt
    const lease = rt.teamWriteLease()
    const group = kind === 'room'
    const roster = group ? state.rooms : state.bots
    const subject = typeof id === 'string' && Object.hasOwn(roster,id) && roster[id]
    const restoring = intent === 'restore', removing = intent === 'delete'
    const commit = action === 'commit'
    if (committing || (!commit && action !== 'preview') || !['room','bot'].includes(kind) ||
        !(restoring || removing || intent === 'archive' || group && intent === 'duplicate')) changed()
    const check = () => {
      rt.assertTeamWriteLease(lease)
      if (!subject || roster[id] !== subject || (group ? rt.deletingRooms?.has(id) : rt.deletingBots?.has(id) || rt.isMain(id))) changed()
      if (!group) rt.checkBotSettingsAccess?.(subject, undefined)
    }
    check()
    if (commit) committing = true
    try {
      if (intent === 'duplicate') {
        if (!commit) changed()
        const copy = duplicatePlan(state,subject,rules())
        locked.add(id)
        // Deliberately exclude workDir, permissions, message history, notices and tasks.
        const created = await rt.createRoom(copy)
        return {id:created.id}
      }
      const catalog = await list()
      check()
      const phase = subject.hiveArchive
      if (restoring && !phase || intent === 'archive' && phase === 'archived') changed()
      const {groups,dissolved} = group
        ? {groups:[groupSnapshot(state,subject)], dissolved:new Set(removing?[id]:[])}
        : removalPlan(state,id,removing ? rules() : {groupsDissolvedByRemovingBot:()=>[]})
      if (groups.some(r=>rt.deletingRooms?.has(r.id) || r.members.some(m=>rt.deletingBots?.has(m.botId)))) changed()
      const rooms = groups.map(r=>({
        id:r.id, name:r.name, admin:r.admin===id, members:r.members.length, dissolve:dissolved.has(r.id)
      }))
      const entries = [subject]
      if (restoring && group) {
        for (const member of subject.members) {
          const bot = state.bots[member]
          if (!bot.hiveArchive) continue
          if (rt.isMain(member) || rt.deletingBots?.has(member)) changed()
          rt.checkBotSettingsAccess?.(bot,undefined)
          entries.push(bot)
        }
      }
      const resume = new Map(entries.map(e=>[e.id,new Set(state.hiveResume?.[e.id] ?? [])]))
      const scope = new Set([...resume.keys(), ...dissolved])
      const tasks = catalog.filter(t=>scope.has(owner(t)))
      const affected = tasks.filter(t => restoring ? t.status === 'paused' && resume.get(owner(t)).has(key(t))
        : removing || active(t))
      const impact = {
        id, name:subject.name, phase, rooms, busy:group ? rt.roomBusy(id) : !!rt.workView()[id],
        members:group ? subject.members.map(m=>state.bots[m].name) : [],
        restoring:entries.slice(1).map(bot=>bot.name),
        tasks:affected.map(t=>({title:t.title, status:t.status, group:state.rooms[t.roomId]?.name})),
      }
      const signature = hash([kind,intent,impact,groups,signatureOf(tasks)])
      if (!commit) return {...impact,token:signature}
      if (signature !== token) changed()
      for (const key of scope) locked.add(key)
      for (const room of rooms) locked.add(room.id)
      if (removing) {
        // Never accept a client-supplied list of rooms. Native deletion fences
        // and archives every group Session before dropping its roster entry.
        let removed = 0
        const recheck = async () => {
          const latest = await list()
          check()
          const relevant = t => scope.has(owner(t))
          if (signatureOf(latest.filter(relevant)) !== signatureOf(tasks.filter(relevant))) changed()
          const remaining = group ? [groupSnapshot(state,subject)] : removalPlan(state,id,rules()).groups
          if (hash(remaining) !== hash(groups.filter(r=>locked.has(r.id)))) changed()
        }
        try {
          for (const roomId of dissolved) {
            await recheck()
            await rt.deleteRoom(roomId,internal)
            locked.delete(roomId)
            scope.delete(roomId)
            removed++
          }
          if (!group) {
            await recheck()
            await rt.deleteBot(id,internal)
          }
        } catch (cause) {
          if (removed) throw new Error('Removed '+removed+' group(s). Check the remaining items and refresh the preview.',{cause})
          throw cause
        }
        return {removed:true}
      }

      const verify = () => {
        check()
        if (group && hash(subject.members) !== hash(groups[0].members.map(m=>m.botId))) changed()
        for (const bot of entries.slice(1)) if (state.bots[bot.id] !== bot || rt.isMain(bot.id)) changed()
      }
      if (!restoring) affected.forEach(t=>resume.get(owner(t)).add(key(t)))
      await persist(rt,verify,entries,restoring?'restoring':'pausing',resume)
      if (!restoring) {
        if (group) await rt.stopRoomWork(id)
        else await rt.stopChat(id)
      }
      for (const task of affected) {
        verify()
        const fresh = (await list()).find(t=>owner(t)===owner(task) && key(t)===key(task))
        verify()
        if (!fresh || fresh.status !== task.status || task.updatedAt !== fresh.updatedAt) changed()
        await rt.scheduleEndpoint('schedule-pause',{id:task.id,sessionId:task.sessionId,active:restoring},{})
      }
      const after = (await list()).filter(t=>scope.has(owner(t)))
      verify()
      if (!restoring && (group ? rt.roomBusy(id) : rt.workView()[id])) throw new Error('Stop remaining group work, then retry the archive.')
      if (after.some(t=>restoring ? !active(t) && resume.get(owner(t)).has(key(t)) : active(t))) changed()
      await persist(rt,verify,entries,restoring?null:'archived',resume)
      return {updated:true}
    } finally {
      if (commit) {
        locked.clear()
        committing = false
      }
    }
  }
}
