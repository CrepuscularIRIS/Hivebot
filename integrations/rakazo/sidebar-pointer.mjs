// On Electron/X11 a same-window HTML drag can end without delivering a drop.
// Keep the entire gesture in the list and reuse DS-Bot's row and section actions.
const rowId = node => node?.dataset.botId ?? node?.dataset.roomId ?? node?.dataset.agentId

export function beginSidebarPointer(event, handlers) {
  if (event.button !== 0 || !event.isPrimary || event.pointerType !== 'mouse') return
  const list = event.currentTarget
  const source = event.target.closest('.bt-row[draggable=true], .bt-sec-head[draggable=true]')
  if (!source || !list.contains(source)) return
  const section = source.matches('.bt-sec-head')
  const id = section ? source.closest('.bt-sec')?.dataset.secId : rowId(source)
  if (!id) return
  const {pointerId, clientX, clientY} = event
  const doc = list.ownerDocument
  const win = doc.defaultView
  const controller = new AbortController()
  const options = {capture:true, signal:controller.signal}
  let dragging = false
  let frame = 0
  let last
  source.draggable = false

  function target(e, drop) {
    const node = doc.elementFromPoint(e.clientX, e.clientY)
    if (!node || !list.contains(node)) return handlers.updateDrop(null)
    const row = node.closest('.bt-row')
    const folder = node.closest('.bt-sec')
    const loose = node.closest('.bt-sec-ungrouped')
    const active = handlers.dragItemRef.current
    if (active?.kind === 'entry' && rowId(row) && handlers.rosterTarget?.(handlers.dragCtx.current,active,row,
        rowId(row),e,drop,handlers.updateDrop,handlers.ask)) return
    const pinned = active?.pinned && rowId(row) && handlers.dragCtx.current.order
      .some(entry => entry.item.id === rowId(row) && entry.item.pinned)
    const element = pinned ? row : folder ?? loose
    if (!active || !element) return handlers.updateDrop(null)
    const point = {
      currentTarget:element, clientY:e.clientY,
      preventDefault:() => e.preventDefault(), stopPropagation:() => e.stopPropagation(),
    }
    if (pinned) return (drop ? handlers.onDropRow : handlers.onDragOverRow)(point, rowId(row))
    const key = folder?.dataset.secId ?? (drop ? null : '__none__')
    return (drop ? handlers.onDropSec : handlers.onDragOverSec)(point, key)
  }

  function scroll() {
    if (!source.isConnected || !list.contains(source)) return cancel()
    const rect = list.getBoundingClientRect()
    const {clientX:x, clientY:y} = last
    const step = y < rect.top + 22 ? -7 : y > rect.bottom - 22 ? 7 : 0
    if (step && x >= rect.left && x < rect.right && y >= rect.top && y < rect.bottom) {
      const start = list.scrollTop
      list.scrollTop += step
      if (list.scrollTop !== start) target(last, false)
    }
    frame = win.requestAnimationFrame(scroll)
  }
  function move(e) {
    if (e.pointerId !== pointerId) return
    if (!(e.buttons & 1) || !source.isConnected) return cancel()
    last = e
    if (!dragging) {
      if (Math.hypot(e.clientX-clientX, e.clientY-clientY) < 5) return
      source.setPointerCapture(pointerId)
      dragging = true
      const start = section ? handlers.onDragStartSec : handlers.onDragStart
      start(e, id)
      frame = win.requestAnimationFrame(scroll)
    }
    target(e, false)
  }
  function cancel() {
    controller.abort()
    win.cancelAnimationFrame(frame)
    source.draggable = true
    if (!dragging) return
    if (source.hasPointerCapture(pointerId)) source.releasePointerCapture(pointerId)
    handlers.clearDrag()
    // Suppress only the click synthesized from this release.
    const swallow = e => {
      if (e.pointerId !== pointerId || !e.detail) return
      e.preventDefault()
      e.stopPropagation()
    }
    doc.addEventListener('click', swallow, true)
    win.setTimeout(() => doc.removeEventListener('click', swallow, true), 0)
  }
  win.addEventListener('pointermove', move, options)
  win.addEventListener('pointerup', e => {
    if (e.pointerId !== pointerId) return
    try {
      if (dragging && e.button === 0 && list.contains(source)) target(e, true)
    } finally { cancel() }
  }, options)
  win.addEventListener('pointercancel', e => { if (e.pointerId === pointerId) cancel() }, options)
  win.addEventListener('blur', cancel, {signal:controller.signal})
  win.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      if (dragging) { e.preventDefault(); e.stopPropagation() }
      cancel()
    }
  }, options)
}
