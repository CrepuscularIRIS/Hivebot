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
