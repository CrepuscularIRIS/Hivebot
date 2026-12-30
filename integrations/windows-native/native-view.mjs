// Keep window discovery in the main process. The renderer only receives the
// one video stream explicitly selected in the native menu, never a window list.
function windowChoices(sources, own) {
  const rows = new Map()
  for (const source of sources) {
    if (!source.id.startsWith('window:') || source.id === own || !source.name) continue
    const title = source.name.normalize().replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g,' ')
      .replace(/\s+/g,' ').trim()
    if (!title) continue
    // Use the displayed label for uniqueness. A truncated, direction-marked
    // or otherwise indistinguishable title must not silently select a peer.
    const chars = Array.from(title)
    const label = (chars.length > 120 ? chars.slice(0,78).join('') + '…' + chars.slice(-41).join('') : title)
      .replaceAll('&','&&')
    rows.set(label, rows.has(label) ? null : source)
  }
  return rows
}

export function installWindowPicker({ win, origin, desktopCapturer, Menu, chinese }) {
  const contents = win.webContents
  const label = (en, zh) => chinese ? zh : en
  let pending = false
  contents.session.setDisplayMediaRequestHandler((request, callback) => {
    const valid = () => !win.isDestroyed() && win.isVisible() && !win.isMinimized() &&
      !contents.isDestroyed() && request.frame && request.frame === contents.mainFrame &&
      request.frame.url.startsWith(origin + '/') && [origin, origin + '/'].includes(request.securityOrigin) &&
      request.userGesture && request.videoRequested && !request.audioRequested
    if (pending || !valid() || !win.isFocused()) return callback(null)
    pending = true
    let done = false, menu, timeout
    const cancel = () => settle()
    // A native popup can take focus temporarily. Outside that interval, a
    // client losing focus during enumeration must choose again on return.
    const blur = () => { if (!menu) cancel() }
    // Electron has used both a navigation details object and positional args.
    const navigation = (_event, details, _inPlace, mainFrame) => {
      if ((details?.isMainFrame ?? mainFrame) !== false) cancel()
    }
    const cancelSelection = (event, channel) => {
      if (channel === 'hive:cancel-window-choice' && event.senderFrame === request.frame) cancel()
    }
    const events = [
      [win, 'hide', cancel], [win, 'minimize', cancel], [win, 'closed', cancel], [win, 'blur', blur],
      [contents, 'did-start-navigation', navigation], [contents, 'render-process-gone', cancel],
      [contents, 'destroyed', cancel], [contents, 'ipc-message', cancelSelection],
    ]
    const settle = source => {
      if (done) return
      done = true
      clearTimeout(timeout)
      for (const [target, event, listener] of events) target.removeListener(event, listener)
      pending = false
      // closePopup can synchronously invoke the previous menu callback.
      try { menu?.closePopup() } catch { /* the window may already be destroyed */ }
      try { callback(source && valid() && win.isFocused() ? { video: source } : null) }
      catch (err) {
        // Electron invalidates the callback when the requesting frame is gone.
        if (!contents.isDestroyed() && request.frame) throw err
      }
    }
    for (const [target, event, listener] of events) target.on(event, listener)
    const pick = async () => {
      // Bound native enumeration, never the user's time to choose.
      timeout = setTimeout(cancel, 15000)
      try {
        const sources = await desktopCapturer.getSources({
          types: ['window'], thumbnailSize: { width: 0, height: 0 }, fetchWindowIcons: false,
        })
        if (done || !valid()) return
        return windowChoices(sources, win.getMediaSourceId())
      } finally { clearTimeout(timeout) }
    }
    const choose = async () => {
      const rows = await pick()
      if (done || !rows?.size || !valid() || !win.isFocused()) return settle()
      let chosen
      const items = Array.from(rows, ([name, source]) => source
        ? { label: name, click: () => { chosen = { name, id:source.id, title:source.name } } }
        : { label: name + label(' · Rename duplicate windows to retry',' · 窗口重名，请改名后重试'), enabled:false })
      menu = Menu.buildFromTemplate([
        { label: label('Preview one window locally · no sound', '在本机预览一个窗口 · 无声音'), enabled: false },
        { label: label('Cancel', '取消'), click: () => { chosen = undefined } },
        { type: 'separator' }, ...items,
      ])
      menu.popup({ window: win, callback: async () => {
        menu = undefined
        if (done || !chosen || !valid()) return settle()
        // Resolve the same unique label, title and native id a second time.
        try {
          const current = (await pick())?.get(chosen.name)
          settle(current && current.id === chosen.id && current.name === chosen.title ? current : null)
        } catch { settle() }
      } })
    }
    choose().catch(() => settle())
  })
}
