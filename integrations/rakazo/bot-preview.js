import { createElement as h, Fragment, useRef } from 'react'
import { createPortal } from 'react-dom'
import { characterStandaloneSvg } from './characters.js'
import { DownloadIcon } from './icons.js'
import { language } from './i18n.js'
import { useAnchoredMenu } from './ui/popover.js'
import { avatarFileBase } from './upstream/new-bot.mjs'

async function downloadAvatar(look, name) {
  const raster = /^data:image\/(png|jpeg|webp|gif|avif);base64,/i.exec(look.image ?? '')
  let blob
  if (raster) {
    const bytes = Uint8Array.from(atob(look.image.slice(raster[0].length)), c => c.charCodeAt(0))
    blob = new Blob([bytes], { type: 'image/' + raster[1].toLowerCase() })
  } else {
    // Do not fetch a URL or export active content. Render the same native
    // character that DS-Bot uses before its animated canvas starts playing.
    const size = 512
    const dark = document.body.hasAttribute('data-ds-dark-theme')
    if (look.image && !/^data:image\/svg\+xml[;,]/i.test(look.image)) throw Error()
    const image = new Image()
    image.src = look.image || 'data:image/svg+xml;charset=utf-8,' +
      encodeURIComponent(characterStandaloneSvg(look.shape, look.color, { size, dark }))
    await image.decode()
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = size
    canvas.getContext('2d').drawImage(image, 0, 0, size, size)
    blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'))
    if (!blob) throw Error()
  }
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = avatarFileBase(name) + '.' + blob.type.slice(6).replace('jpeg', 'jpg')
  try { link.click() } finally { setTimeout(() => URL.revokeObjectURL(link.href), 5000) }
}

export function BotPreview({ look, name, portalRef, onError, children }) {
  const { isOpen, button, menu, shownPlace, leaving, open, close } = useAnchoredMenu(196, 'left')
  const saving = useRef(false)
  const zh = language().startsWith('zh')
  const label = zh ? '下载头像' : 'Download avatar'
  async function save() {
    if (saving.current) return
    saving.current = true
    close()
    button.current?.focus()
    try { await downloadAvatar(look, name) }
    catch { onError(zh ? '无法导出头像，请重新选择。' : 'Could not export this avatar. Choose another look.') }
    finally { saving.current = false }
  }
  return h(Fragment, null,
    h('button', {
      ref: button, type: 'button', className: 'bt-create-avatar',
      style: { display: 'inline-flex', background: 'none', border: 0, padding: 0, borderRadius: '50%', cursor: 'pointer' },
      'aria-label': zh ? '头像操作' : 'Avatar actions', 'aria-haspopup': 'menu', 'aria-expanded': isOpen,
      onContextMenu: event => { event.preventDefault(); event.stopPropagation(); open() },
      // Pointer presses still play the native poke animation.
      onClick: event => {
        if (event.detail !== 0) { close(); return }
        // Focusing a previously offscreen trigger scrolls its parent. Let that
        // scroll dispatch before the native menu starts listening for dismissal.
        const trigger = event.currentTarget
        requestAnimationFrame(() => {
          if (trigger.isConnected && document.activeElement === trigger) open()
        })
      },
    }, children),
    shownPlace && createPortal(h('div', {
      ref: menu, className: 'bt-menu' + (shownPlace.bottom !== undefined ? ' bt-menu-up' : ''),
      role: 'menu', style: shownPlace, 'aria-label': label, 'data-leaving': leaving || undefined,
    }, h('button', { type:'button', role:'menuitem', autoFocus:true, disabled:leaving, onClick:save },
      h(DownloadIcon), h('span', { className:'bt-menu-label' }, label))), portalRef?.current ?? document.body))
}
