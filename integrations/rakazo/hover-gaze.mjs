// LiveMark is a lazy proxy on the desktop. Its act/update methods are available
// before the canvas loads. Reuse its single pointer listener and spring clock.
export function bindHoverGaze(mark, node, zone, win = window) {
  let inside = false
  const stop = () => {
    inside = false
    win.removeEventListener('blur', stop)
    if (!node.hasAttribute('data-hive-look')) return
    node.removeAttribute('data-hive-look')
    mark.update({ follow: false })
  }
  const enter = event => {
    if (event.pointerType !== 'mouse' || event.buttons) return
    inside = true
    win.addEventListener('blur', stop)
    mark.act(engine => {
      if (!inside || !engine.follows) return
      node.setAttribute('data-hive-look', '')
      mark.update({ follow: true })
    })
  }
  zone.addEventListener('pointerenter', enter)
  zone.addEventListener('pointerleave', stop)
  zone.addEventListener('pointercancel', stop)
  zone.addEventListener('dragstart', stop)
  return () => {
    stop()
    zone.removeEventListener('pointerenter', enter)
    zone.removeEventListener('pointerleave', stop)
    zone.removeEventListener('pointercancel', stop)
    zone.removeEventListener('dragstart', stop)
  }
}
