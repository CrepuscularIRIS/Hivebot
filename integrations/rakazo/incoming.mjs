// Share payloads have no commands, file paths, target IDs or automatic send operation.
export const MAX_TEXT = 32000
export const MAX_FILES = 16

export async function combine(current, text, files) {
  const next = { text: current.text, files: [...current.files] }
  function append(chunk) {
    if (typeof chunk !== 'string' || chunk.includes('\0')) throw new Error('invalid')
    if (chunk.trim()) next.text = [next.text, chunk].filter(Boolean).join('\n\n')
    if (next.text.length > MAX_TEXT) throw new Error('long')
  }
  append(text)
  if (files.length > MAX_FILES) throw new Error('many')
  for (const file of files) {
    if (/\.hiveshare$/i.test(file.name)) {
      if (file.size > 256000) throw new Error('long')
      let value
      try { value = JSON.parse(await file.text()) } catch { throw new Error('invalid') }
      if (value?.format !== 'hivebot-text-1' || Object.keys(value).length !== 2 ||
          typeof value.text !== 'string' || !value.text.trim()) throw new Error('invalid')
      append(value.text)
    } else {
      if (next.files.length >= MAX_FILES) throw new Error('many')
      next.files.push(file)
    }
  }
  return next
}

// At most one chooser can hand off. A late render after timeout/close never
// consumes an old share. Receiving composers verify both chat and part IDs.
export function createHandoff() {
  let request
  const listeners = new Set()
  function check() {
    if (!request?.ready) return
    let targets
    try {
      targets = [...listeners].filter(t => t.id === request.id && t.part === request.part && t.active())
    } catch { request.finish(false); return }
    if (targets.length !== 1) return
    const { finish, payload } = request
    request = null
    try { finish(targets[0].put(payload)) } catch { finish(false) }
  }
  function receive(target) {
    listeners.add(target)
    queueMicrotask(check)
    return () => listeners.delete(target)
  }
  function cancel() { request?.finish(false) }
  function place(id, part, payload, open, ms=6000) {
    if (request) return Promise.resolve(false)
    return new Promise(resolve => {
      function finish(ok) {
        if (request?.finish === finish) request = null
        clearTimeout(timer)
        resolve(ok === true)
      }
      const timer = setTimeout(() => finish(false), ms)
      request = {id, part, payload, finish}
      try {
        Promise.resolve(open()).then(() => {
          if (request?.finish !== finish) return
          request.ready = true
          check()
        }, () => finish(false))
      } catch { finish(false) }
    })
  }
  return {place, receive, cancel}
}

export const transfer = createHandoff()
