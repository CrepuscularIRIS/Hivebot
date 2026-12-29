// Keep window discovery in the main process. The renderer only receives the
// one video stream explicitly selected in the native menu, never a window list.
export function installWindowPicker({ win, origin, desktopCapturer, Menu, chinese }) {
  const contents = win.webContents
  const pick = async () => desktopCapturer.getSources({
    types: ['window'], thumbnailSize: { width: 0, height: 0 }, fetchWindowIcons: false,
  })
  const label = (en, zh) => chinese ? zh : en
  let pending = false
  contents.session.setDisplayMediaRequestHandler((request, callback) => {
    const valid = () => !win.isDestroyed() && win.isVisible() && !win.isMinimized() &&
      !contents.isDestroyed() && request.frame && request.frame === contents.mainFrame &&
      request.frame.url.startsWith(origin + '/') && [origin, origin + '/'].includes(request.securityOrigin) &&
      request.userGesture && request.videoRequested && !request.audioRequested
    if (pending || !valid()) return callback(null)
    pending = true
    let done = false
    const settle = source => {
      if (done) return
      done = true
      pending = false
      try { callback(source && valid() ? { video: source } : null) }
      catch (err) {
        // Electron invalidates the callback when the requesting frame is gone.
        if (!contents.isDestroyed() && request.frame) throw err
      }
    }
    const choose = async () => {
      const own = win.getMediaSourceId()
      const sources = (await pick()).filter(s => s.id.startsWith('window:') && s.name && s.id !== own)
      if (!valid() || !sources.length) return settle()
      let chosen
      const items = sources.map(s => ({
        label: s.name.replace(/[\u0000-\u001f\u202a-\u202e\u2066-\u2069]/g, ' ').replaceAll('&', '&&').slice(0, 120),
        click: () => { chosen = s },
      }))
      const menu = Menu.buildFromTemplate([
        { label: label('Preview one window locally · no sound', '在本机预览一个窗口 · 无声音'), enabled: false },
        { label: label('Cancel', '取消'), click: () => { chosen = undefined } },
        { type: 'separator' }, ...items,
      ])
      menu.popup({ window: win, callback: async () => {
        if (!chosen || !valid()) return settle()
        // A recycled handle or renamed window needs a new selection.
        try { settle((await pick()).find(s => s.id === chosen.id && s.name === chosen.name)) }
        catch { settle() }
      } })
    }
    choose().catch(() => settle())
  })
}
