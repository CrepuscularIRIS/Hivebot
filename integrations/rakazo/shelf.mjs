// Only store sidebar preferences, never conversation contents.
export const shelfId=({kind,item})=>kind+':'+item.id
export function visible(entries,records,inbox,now) {
  return entries.filter(entry=>{
    const {kind,item}=entry
    const value=records[shelfId(entry)]
    if(value!=='archive' && !(value>now))return true
    return inbox.some(row=>kind==='room'?row.roomId===item.id:row.botId===item.id)
  })
}

// Relative delays are elapsed hours. Calendar choices follow local civil time,
// including the two Sundays each year when a day is not 24 hours long.
export function wakeTime(action, now) {
  switch (action) {
    case 'hour': return now + 3600000
    case 'threeHours': return now + 10800000
    case 'day': return now + 86400000 // legacy quick action
    case 'tomorrow':
    case 'nextWeek': {
      const d = new Date(now)
      const days = action === 'tomorrow' ? 1 : 7 - ((d.getDay() + 6) % 7)
      return new Date(d.getFullYear(), d.getMonth(), d.getDate() + days, 9).getTime()
    }
    default: throw Error('Invalid action')
  }
}

export function wakeDay(time, now) {
  const day = d => Date.UTC(d.getFullYear(), d.getMonth(), d.getDate())
  const delta = day(new Date(time)) - day(new Date(now))
  return !delta ? null : delta < 604800000 ? {weekday:'short'} : {month:'short',day:'numeric'}
}

export function nextWake(records, now) {
  let first = null
  for (const value of Object.values(records)) {
    if (value > now && (first === null || value < first)) first = value
  }
  return first
}

export function validShelf(records) {
  return !!records && typeof records === 'object' && !Array.isArray(records) &&
    Object.entries(records).every(([id, v]) => validKey(id) &&
      (v === 'archive' || (Number.isSafeInteger(v) && v > 0 && v <= 8640000000000000)))
}

const validKey = id => typeof id === 'string' && /^(?:bot|room):[^\x00-\x1f]{1,200}$/.test(id)
export function update(records, id, action, now = Date.now(), expected) {
  if (!validKey(id) || !validShelf(records)) throw Error('Invalid shelf')
  const next = {...records}
  if (action === 'restore') delete next[id]
  else if (action === 'ack') {
    // Opening an old wake marker must never undo a newer snooze in another window.
    if (typeof expected === 'number' && next[id] === expected && expected <= now) delete next[id]
  } else if (action === 'archive') next[id] = 'archive'
  else next[id] = wakeTime(action, now)
  if (Object.keys(next).length > 5000) throw Error('Shelf full')
  return next
}

// DS-Bot's Chief and Agent sessions stay native. A pending application request
// still lives in the native inbox, regardless of the chat's presentation here.
export function chatState(roster, kind, id, records, now) {
  if (kind === 'agent' || (kind === 'bot' &&
      (id === roster.mainBotId || roster.mainBotIds?.includes(id)))) return 'active'
  if (kind === 'room' && roster.roomsById?.[id]?.hiveArchive) return 'archived'
  if (kind === 'bot' && roster.byId?.[id]?.hiveArchive) return 'archived'
  const value = records[kind + ':' + id]
  return value === 'archive' ? 'archived' : value > now ? 'snoozed' : value ? 'woke' : 'active'
}

// Only publish the latest intent. The host serializes file access, so if a
// write fails, a fresh read includes all earlier successful writes.
export function createInbox(send, publish) {
  let serial = 0
  let records = {}
  let durable = {}
  let receipt = 0
  async function refresh(id, action, expected) {
    const request = id ? {op:'changeShelf', id, action, expected} : {op:'shelf'}
    if (id) {
      try { records = update(records, id, action, Date.now(), expected) }
      catch { publish(records, true); return }
      publish(records, false)
    }
    const ticket = ++serial
    const read = async req => {
      try {
        const result = await send(req)
        if (validShelf(result?.records)) return result.records
      } catch { /* the window or bridge has gone away */ }
    }
    const saved = await read(request)
    const result = saved ?? (id && ticket === serial ? await read({op:'shelf'}) : null)
    if (result && ticket > receipt) {
      durable = result
      receipt = ticket
    }
    if (ticket !== serial) return
    // If even the recovery read failed, never expose previously held chats.
    records = durable
    publish(records, !saved)
  }
  return refresh
}
