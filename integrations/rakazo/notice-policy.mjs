// An explicit mute is absolute. Snooze delays ordinary news, never a pending decision.
export function suppressed(row, prefs, snoozed) {
  return !prefs.enabled || prefs.muted[row.id] === true || (snoozed && !row.pending)
}

export function retainNotice(row, kind, prefs, snoozed, viewing, focused) {
  return !!row && !suppressed(row, prefs, snoozed) &&
    !(focused && row.sessionId === viewing) &&
    (kind === 'question' ? !!row.pending : !!row.unread && !row.pending)
}

// DS Bot routes by stable member/room id but tracks focus by current session
// part. A new question can replace an old one while its timer or OS reply runs.
export function noticeQueue({ notify, dismiss, render }) {
  const live = new Map()
  let banners = []
  let viewingId
  const drop = notice => {
    if (!notice || live.get(notice.sessionId) !== notice) return false
    live.delete(notice.sessionId)
    if (banners.includes(notice)) {
      banners = banners.filter(item => item !== notice)
      render(banners)
    }
    dismiss(notice.sessionId)
    return true
  }
  const reconcile = (rows, prefs, snoozed, viewing, focused) => {
    viewingId = rows.find(row => row.sessionId === viewing)?.id
    if (!live.size) return
    const byId = new Map(rows.map(row => [row.id, row]))
    for (const [id, notice] of live) {
      const row = byId.get(id)
      if (!retainNotice(row, notice.kind, prefs, row && snoozed(row), viewing, focused)) drop(notice)
    }
  }
  const show = async (notice, focused) => {
    const id = notice.sessionId
    drop(live.get(id))
    live.set(id, notice)
    if (!focused) {
      try { if (await notify(notice)) return } catch {}
    }
    if (live.get(id) !== notice) return
    if (banners.length >= 3) drop(banners[0])
    banners = [...banners, notice]
    render(banners)
  }
  const focus = () => drop(live.get(viewingId))
  const clear = () => {
    for (const id of live.keys()) dismiss(id)
    live.clear()
    banners = []
    viewingId = undefined
  }
  return { reconcile, show, drop, focus, clear }
}
