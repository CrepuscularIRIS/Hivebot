"""Adapt the pinned Rakazo gallery and original + marked image send to DS-Bot."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    ui = client.parents[2] / 'app/ui/src'
    shutil.copy(HERE / 'image-markup.mjs', host)
    for name in ('image-gallery.js', 'image-editor.js'):
        shutil.copy(HERE / name, client)
    change(host / 'channel.js',
           ("import { skipImage }", """import { preparePair, discardPair, checkPair } from './image-markup.mjs'
import { skipImage }"""),
           ("'skip-image', 'chat-markdown'", "'image-markup', 'skip-image', 'chat-markdown'"),
           ("        case 'skip-image': {", """        case 'image-markup': {
          if (!allowPins || remote) return fail('Desktop only','bot/refused')
          await rt.load()
          if (body.op === 'discard') {
            const owner = stagedUploads.resolveOwner(meta)
            discardPair(staged,body.id,entry=>stagedUploads.ownerMatches(entry,owner))
            return ok(true)
          }
          if (body.op !== 'prepare') return fail('Unknown action','bot/invalid')
          return ok(await preparePair(rt,body,staged,
            item=>handle('stage-image',item,signal,meta),signal))
        }
        case 'skip-image': {"""),
           ("            if (meta?.validatePageAsk) await meta.validatePageAsk()",
            """            if (meta?.validatePageAsk) await meta.validatePageAsk()
            checkPair(images,body.sessionId,remote)"""))
    change(client / 'team-core/actions.js',
           ('    skipImage: req =>', """    imageMarkup: req => call('image-markup',req),
    skipImage: req =>"""))
    change(ui / 'session-chat.js',
           ("import { ImageAccess }", """import { ChatGallery, useGalleryStack } from '../../../ds-bot/src/client/image-gallery.js'
import { ImageAccess }"""),
           ("  if (!attachments || attachments.length === 0) return null",
            """  const stack = useGalleryStack(sessionId, (attachments ?? []).filter(b=>b.type==='image').map(b=>b.attachment))
  let imageNumber = 0
  if (!attachments || attachments.length === 0) return null"""),
           ("      return h(UserImageThumb, { key: file.attachmentId",
            """      imageNumber++
      if (stack && imageNumber > 3) return null
      return h(UserImageThumb, { stack: imageNumber === 3 ? stack : null, key: file.attachmentId"""),
           ('  return [\n    ...(showTopEarlierParts', '  const content = [\n    ...(showTopEarlierParts'),
           ("""    ...(feedbackDialog ? [feedbackDialog] : []),
  ]
}""", """    ...(feedbackDialog ? [feedbackDialog] : []),
  ]
  if (classic || parent || !actions?.imageMarkup || !globalThis.dsBotApp?.localDesk) return content
  return h(ChatGallery, { key: sessionId, sessionId, roster, actions, readOnly,
    rows: rowParts.committed, loadImage: loadAttachmentImage }, content)
}"""))
    change(ui / 'chat-transcript.js',
           ('import { SessionTranscript, UserAttachments, useSessionFollow }',
            """import { ChatGallery } from '../../../ds-bot/src/client/image-gallery.js'
import { SessionTranscript, UserAttachments, useSessionFollow, loadAttachmentImage }"""),
           ('? h(MemoChatRows, { items: visibleRoomItems,',
            """? h(ChatGallery, { key: activeSessionId, sessionId: activeSessionId, actions, roster, readOnly,
                rows: roomChat.view.items, loadImage: loadAttachmentImage },
                h(MemoChatRows, { items: visibleRoomItems,"""),
           ('renderUserText: renderRoomUserText })','renderUserText: renderRoomUserText }))'))
    change(ui / 'delivered-image.js',
           ("import { ImageContextMenu,", """import { useGallery, useGalleryStack } from '../../../ds-bot/src/client/image-gallery.js'
import { ImageContextMenu,"""),
           ('function UserImageThumb({ sessionId,','function UserImageThumb({ stack, sessionId,'),
           ("      className: 'dsb-uimg-btn',\n      title: name,\n      'aria-label': name,",
            """      className: 'dsb-uimg-btn',
      title: stack?.label ?? name,
      'data-hv-more': stack ? '+' + (stack.count - 2) : undefined,
      'aria-label': stack?.label ?? name,"""),
           ("""  if (files.length === 0) return null
  return h('div', { className: 'dsb-asst-images' }, files.map(({ key, file }) => h(UserImageThumb, {
    key,""", """  const stack = useGalleryStack(sessionId,files.map(item=>item.file))
  if (files.length === 0) return null
  return h('div', { className: 'dsb-asst-images' }, (stack ? files.slice(0,3) : files).map(({ key, file },index) => h(UserImageThumb, {
    stack: index === 2 ? stack : null,
    key,"""),
           ('  const direct = attachment?.previewUrl ?? null',
            '  const openGallery = useGallery()\n  const direct = attachment?.previewUrl ?? null'),
           ("      onClick: () => setZoomed(true),\n      onContextMenu:",
            """      onClick: event => {
        if (!direct && openGallery?.(sessionId, attachmentId, event?.currentTarget)) return
        setZoomed(true)
      },
      onContextMenu:"""))
    change(ui / 'image-lightbox.js',
           ('ImageLightbox({ open, src, loadFull, alt, caption, downloadName, onClose })',
            'ImageLightbox({ open, src, loadFull, alt, caption, downloadName, onClose, gallery })'),
           ("  if (!shown) return null", "  if (!shown && !gallery) return null"),
           ("  }, h(CloseIcon)),\n  h('a', {",
            """  }, h(CloseIcon)),
  gallery?.controls,
  !shown ? gallery?.waiting : h(Fragment, null,
  h('a', {"""),
           ("    filename: saveName,\n    onClose: () => setCtxMenu(null),\n  }))",
            "    filename: saveName,\n    onClose: () => setCtxMenu(null),\n  })))"),
           ("    className: 'dsb-lightbox',",
            """    className: gallery ? 'dsb-lightbox hv-gallery' : 'dsb-lightbox',
    focusTrap: gallery ? true : undefined,
    onKeyDownCapture: gallery?.onKey,"""),
           ("      className: 'dsb-lightbox-img',",
            "      className: 'dsb-lightbox-img',\n      ...gallery?.imageProps,"))
    css = (HERE / 'image-gallery.css').read_text()
    change(client / 'styles.js', ('.hv-image-access{display:flex', css + '.hv-image-access{display:flex'))
