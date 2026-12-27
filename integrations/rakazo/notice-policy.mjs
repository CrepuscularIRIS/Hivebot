// An explicit mute is absolute. Snooze delays ordinary news, never a pending decision.
export function suppressed(row, prefs, snoozed) {
  return !prefs.enabled || prefs.muted[row.id] === true || (snoozed && !row.pending)
}

export function retainNotice(row, kind, prefs, snoozed, viewing, focused) {
  return !!row && !suppressed(row, prefs, snoozed) &&
    !(focused && row.sessionId === viewing) &&
    (kind === 'question' ? !!row.pending : !!row.unread && !row.pending)
}
