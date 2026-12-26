// DS-Bot owns the active card and resolves it to its current session. Never
// decide which card to close just by inspecting what is open at delivery time.
export function matchesCard(active, id) {
  return typeof id === 'string' && id !== '' && active?.id === id
}

// Check the exact options the user could pick. DS-Bot's formatter intentionally
// filters unknown labels, so a partly stale answer must be rejected before that.
export function validChoice(card, answer) {
  if (!answer || typeof answer !== 'object' || Array.isArray(answer)) return false
  const { selected = [], custom = '' } = answer
  if (!Array.isArray(selected) || typeof custom !== 'string') return false
  const typed = custom.trim() !== ''
  if (!selected.length && !typed) return false
  if (typed && card.allowCustom !== true) return false
  if (card.multiSelect !== true && selected.length + Number(typed) !== 1) return false
  const labels = new Set((card.options ?? []).map(item => typeof item === 'string' ? item : item.label))
  return selected.length <= labels.size && selected.every(label => typeof label === 'string' && labels.has(label))
    && new Set(selected).size === selected.length
}
