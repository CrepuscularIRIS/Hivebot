// Optional DS Bot 0.4.15 companion. Only the visual shell and row boundaries
// matter here. Never read transcripts, use host endpoints or change React nodes.
const FEED = '.dsb-main:not([data-classic]) .dsb-flow[data-bt-flow]'
const ROW = '.bt-umsg,.bt-urow,.bt-astack,.bt-group-msg'
const EASE = 'cubic-bezier(.22,1,.36,1)'

export function apply() {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  const running = new Set()
  const seen = new WeakSet()
  const turns = new Set()
  let feed = null
  let frame = 0
  let readyAt = 0
  const pending = new Set()

  function enabled() {
    const { btMotion, btEffects } = document.body.dataset
    return !document.hidden && !reduced.matches && btMotion !== 'quiet' && btEffects !== 'off'
      && getComputedStyle(document.body).getPropertyValue('--hs-motion').trim() === '1'
  }

  function animate(node, start, duration, id) {
    const anim = node.animate([start, { opacity: 1, translate: '0 0', scale: 1 }],
      { id, duration, easing: EASE })
    running.add(anim)
    anim.oncancel = anim.onfinish = () => running.delete(anim)
  }

  function firstAppearance(row) {
    // During streaming a DM can be remounted with a durable ID on completion.
    // Both incarnations have the same turn. Group turns can have multiple senders.
    if (!row.matches('.bt-astack,.bt-umsg')) return true
    const turn = row.dataset.btMessageTurn
    if (!turn) return false
    const key = row.classList.contains('bt-umsg') ? 'p' + turn : 'r' + turn
    if (turns.has(key)) return false
    turns.add(key)
    if (turns.size > 128) turns.delete(turns.values().next().value)
    return true
  }

  function flush() {
    frame = 0
    const batch = [...pending].filter(row => row.parentElement === feed && !seen.has(row))
    pending.clear()
    const fresh = new Set()
    for (const row of batch) {
      if (row.matches('.bt-umsg,.bt-astack') && !row.dataset.btMessageTurn) continue
      seen.add(row)
      if (firstAppearance(row)) fresh.add(row)
    }
    if (!feed?.isConnected || !batch.length || batch.length > 3 || performance.now() < readyAt) return
    if (feed.closest('[data-bt-following-tail="false"]') || !enabled()) return
    // Walk only the newly appended suffix. Skip prepended history, recycled rows
    // before a known message and rows already animated by the host.
    for (let row = feed.lastElementChild; row; row = row.previousElementSibling) {
      if (!row.matches(ROW)) continue
      if (!batch.includes(row)) break
      if (!fresh.has(row) || row.hasAttribute('data-bt-flow-key') || row.hasAttribute('data-bt-enter')) continue
      animate(row, { opacity: 0, translate: '0 12px', scale: .985 }, 240, 'hive-arrive')
    }
  }

  function bind(next, switched) {
    observer.disconnect()
    feed = next
    pending.clear()
    if (!feed) {
      observer.observe(document.body, { childList: true, subtree: true })
      return
    }
    // Watch direct additions and replacement of the feed or an ancestor.
    // Observe turn assignment separately for provisional rows.
    for (let el = feed; el; el = el.parentElement) {
      observer.observe(el, { childList: true })
    }
    observer.observe(feed, { childList: true, attributes: true, subtree: true, attributeFilter: ['data-bt-message-turn'] })
    turns.clear()
    for (const row of feed.children) {
      seen.add(row)
      firstAppearance(row)
    }
    // Ignore the first history paint when a session is opened.
    readyAt = performance.now() + 260
    if (switched && enabled()) {
      const dx = getComputedStyle(feed).direction === 'rtl' ? -40 : 40
      animate(feed, { opacity: 0, translate: dx + 'px 0' }, 260, 'hive-switch')
    }
  }

  const observer = new MutationObserver(records => {
    if (!feed?.isConnected) {
      const next = document.querySelector(FEED)
      if (next || feed) bind(next, !!feed)
      return
    }
    for (const record of records) {
      if (record.type === 'attributes' && record.target.parentElement === feed && !seen.has(record.target)) {
        pending.add(record.target)
      }
      if (record.target !== feed) continue
      for (const node of record.addedNodes) {
        if (node.nodeType === 1 && node.matches(ROW) && !seen.has(node)) pending.add(node)
      }
    }
    if (pending.size && !frame) frame = requestAnimationFrame(flush)
  })
  bind(document.querySelector(FEED), false)

  function stop() {
    for (const animation of running) animation.cancel()
    running.clear()
  }
  reduced.addEventListener('change', stop)
  return () => {
    reduced.removeEventListener('change', stop)
    observer.disconnect()
    cancelAnimationFrame(frame)
    pending.clear()
    stop()
  }
}
