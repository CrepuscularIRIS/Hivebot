// Route only a focused guest's keyboard. Shift+Escape is always a way out.
export function deskKey(e, { manual, point, focused }) {
  if (e.defaultPrevented || e.isComposing || e.keyCode === 229 || e.altKey || e.metaKey) return
  if (e.key === 'Escape' && !e.ctrlKey) {
    if (manual && e.shiftKey) return 'release'
    if (point) return 'cancel'
    if (manual && focused) return 'Escape'
  }
  if (!manual || point || !focused) return
  if (e.key === 'Tab' && !e.ctrlKey) return e.shiftKey ? 'shift+Tab' : 'Tab'
  if (e.ctrlKey && !e.shiftKey && /^[ns]$/i.test(e.key)) return 'ctrl+' + e.key.toLowerCase()
}

// A foreground Hive Desk preference, never an OS accelerator.
const pointKey = 'hive.desk.pointShortcut.v1'
export const pointChoices = ['off', 'Alt+P', 'Alt+J']
export function readPointShortcut(storage) {
  try {
    const value = (storage ?? globalThis.localStorage).getItem(pointKey)
    if (pointChoices.includes(value)) return value
  } catch {}
  return 'off'
}
export function savePointShortcut(value, storage) {
  if (!pointChoices.includes(value)) return false
  try {
    const target = storage ?? globalThis.localStorage
    if (value === 'off') target.removeItem(pointKey)
    else target.setItem(pointKey, value)
    return readPointShortcut(target) === value
  } catch { return false }
}

export function pointChord(e, shortcut) {
  if (shortcut === 'off' || !pointChoices.includes(shortcut) || e.defaultPrevented ||
      e.isComposing || e.keyCode === 229 || !e.altKey || e.ctrlKey || e.metaKey || e.shiftKey ||
      e.getModifierState?.('AltGraph') || e.target?.isContentEditable ||
      e.target?.closest?.('input,textarea,select,[role=textbox]')) return false
  return e.key?.toUpperCase() === shortcut.slice(-1)
}
