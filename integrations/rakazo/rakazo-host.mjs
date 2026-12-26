// Authenticated operations for one trusted DS-Bot team window. Nothing on disk.
const windows = new WeakMap()
const validId = id => typeof id === 'string' && /^[A-Za-z0-9_-]{1,180}$/.test(id)
const statuses = ['working', 'needs_input', 'completed', 'failed', 'cancelled']
const limit = 2 ** 21

export function originOf(value) {
  const url = new URL(value)
  if (url.username || url.password || url.href !== url.origin + '/' ||
      !(url.protocol === 'https:' || (url.protocol === 'http:' &&
        ['localhost','127.0.0.1','[::1]'].includes(url.hostname)))) throw Error('origin')
  return url.origin
}

function task(value) {
  if (!validId(value?.id) || !statuses.includes(value.status)) throw Error('format')
  return Object.fromEntries(['id','bot_id','status','output','question','error'].map(k =>
    [k, typeof value[k] === 'string' ? value[k] : '']))
}

async function read(response, events) {
  const decoder = new TextDecoder()
  let buffer = ''
  for await (const bytes of response.body) {
    buffer += decoder.decode(bytes, { stream: true })
    if (buffer.length > limit) throw Error('size')
    if (!events) continue
    const parts = buffer.split(/\r?\n\r?\n/)
    buffer = parts.pop()
    for (const item of parts) {
      if (/^event: *error/m.test(item)) throw Error('stream')
      const data = item.match(/^data: *(.*)$/m)
      if (/^event: *task/m.test(item) && data) {
        const next = task(JSON.parse(data[1]))
        if (next.id !== events.id) throw Error('id')
        if (next.status !== 'working' || next.output !== events.output) return next
      }
    }
  }
  if (events) throw Error('stream')
  return JSON.parse(buffer + decoder.decode())
}

async function call(session, path, data, events) {
  const response = await fetch(session.origin + '/api/v1/' + path, {
    headers: { Authorization: 'Bearer ' + session.key, 'Content-Type': 'application/json',
      Accept: events ? 'text/event-stream' : 'application/json' },
    method: data ? 'POST' : 'GET', body: data ? JSON.stringify(data) : undefined,
    signal: AbortSignal.any([session.stop.signal, AbortSignal.timeout(events ? 120000 : 30000)]),
    redirect: 'error', cache: 'no-store'
  })
  if (!response.ok) {
    await response.body?.cancel()
    return { error: String(response.status) }
  }
  return { value: await read(response, events) }
}

export async function handle(sender, req) {
  const previous = windows.get(sender)
  if (req?.op === 'disconnect' || req?.op === 'connect') {
    previous?.stop.abort()
    windows.delete(sender)
    if (req.op === 'disconnect') return { ok: true }
    let origin
    try { origin = originOf(req.origin) } catch { return { error: 'origin' } }
    if (typeof req.key !== 'string' || !/^[!-~]{1,4096}$/.test(req.key)) return { error: 'key' }
    const session = { origin, stop: new AbortController(), key: req.key }
    windows.set(sender,session)
    const clear = () => {
      session.stop.abort()
      if (windows.get(sender) === session) windows.delete(sender)
    }
    sender.once('destroyed',clear)
    sender.once('did-start-loading',clear)
    session.stop.signal.addEventListener('abort', () => {
      sender.off('destroyed',clear)
      sender.off('did-start-loading',clear)
    }, { once:true })
    try {
      const { value, error } = await call(session,'models')
      if (error || !Array.isArray(value?.data)) { clear(); return { error: error || 'format' } }
      const bots = value.data.filter(b => validId(b?.id)).map(b => ({
        id:b.id, name:String(b.name || b.id), space:String(b.owned_by || '')
      }))
      session.bots = new Set(bots.map(b => b.id))
      return { origin, bots }
    } catch { clear(); return { error: 'connect' } }
  }
  if (!previous?.bots) return { error:'disconnected' }
  const { op, id, input, bot } = req ?? {}
  if (op === 'workspace') return openWorkspace(sender,previous)
  if (op === 'create' ? !previous.bots.has(bot) : !validId(id)) return { error:'id' }
  const send = op === 'create' || op === 'reply'
  if (send && (typeof input !== 'string' || !input.trim() || input.length > 64000)) return { error:'input' }
  const path = { create:'tasks', reply:'tasks/'+id+'/messages', read:'tasks/'+id, watch:'tasks/'+id+'/events' }[op]
  if (typeof path !== 'string') return { error:'operation' }
  try {
    const payload = send ? (op === 'create' ? { bot,input } : { input }) : undefined
    const { value,error } = await call(previous,path,payload,op === 'watch' ? req : null)
    if (error) return { error }
    const result = task(value)
    if (!send && result.id !== id) return { error:'id' }
    return { task: result }
  } catch {
    // A lost POST response does not mean the server did not start work.
    return { error: send ? 'unknown' : 'read' }
  }
}

// Optional full service UI. This is a separate, short-lived browser partition,
// never the agent browser, personal Chrome or the privileged DS Bot renderer.
async function openWorkspace(sender, session) {
  const {BrowserWindow} = await import('electron')
  const {randomUUID} = await import('node:crypto')
  if (session.stop.signal.aborted) return { error:'disconnected' }
  if (session.window && !session.window.isDestroyed()) {
    session.window.show()
    return {ok:true}
  }
  const win = new BrowserWindow({
    parent:BrowserWindow.fromWebContents(sender), width:1120, height:780,
    title:'Rakazo', autoHideMenuBar:true, show:false,
    webPreferences:{ partition:'hive-rakazo-'+randomUUID(), sandbox:true, nodeIntegration:false,
      contextIsolation:true, webviewTag:false, webSecurity:true, navigateOnDragDrop:false }
  })
  session.window = win
  const web = win.webContents
  const close = () => { if (!win.isDestroyed()) win.destroy() }
  session.stop.signal.addEventListener('abort',close,{once:true})
  win.once('closed',() => {
    session.window = null
    session.stop.signal.removeEventListener('abort',close)
  })
  web.session.setPermissionRequestHandler((_w,_p,callback)=>callback(false))
  web.session.setPermissionCheckHandler(()=>false)
  web.session.on('will-download', event => event.preventDefault())
  web.setWindowOpenHandler(()=>({action:'deny'}))
  const navigate = (event, url) => {
    try {
      if (new URL(url).origin === session.origin) return
    } catch {}
    event.preventDefault()
  }
  web.on('will-navigate',navigate)
  web.on('will-redirect',navigate)
  try {
    await win.loadURL(session.origin+'/')
    if (win.isDestroyed()) return { error:'disconnected' }
    win.show()
    return {ok:true}
  } catch {
    close()
    return {error:'workspace'}
  }
}
