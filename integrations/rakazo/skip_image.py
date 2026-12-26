"""Send a model-only projection through the stock image/OCR pipeline."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client,change):
    host=client.parent/'host'
    shutil.copy(HERE/'skip-image-ui.js',client)
    shutil.copy(HERE/'skip-image.mjs',host)
    change(host/'channel.js',
           ('import { exportConversation }',"""import { skipImage } from './skip-image.mjs'
import { exportConversation }"""),
           ("'chat-markdown', 'reply-pages'", "'skip-image', 'chat-markdown', 'reply-pages'"),
           ("        case 'chat-markdown': {", """        case 'skip-image': {
          if (!allowPins || remote) return fail('Desktop only','bot/refused')
          await rt.load()
          await skipImage(rt,body)
          return ok(view())
        }
        case 'chat-markdown': {"""))
    change(host/'images.js',
           ("import { mkdir, readFile, writeFile }", """import { projectImages } from './skip-image.mjs'
import { mkdir, readFile, writeFile }"""),
           ('      const projected = bot ? withOffloadedImagesAsText(incoming, session) : incoming',
            '''      const visible = projectImages(rt,options.sessionId,incoming,imageLabel,imagePath)
      const projected = bot ? withOffloadedImagesAsText(visible, session) : visible'''))
    # An older group post can reappear alongside a new one. A digest cannot
    # distinguish two posts of the same file. Carry the owning RPC per block.
    change(host/'groups.js',
           ('return { text, images: shown.flatMap(line => line.images ?? []), files, meta: nextMeta }',
            '''return { text, images: shown.flatMap(line => line.images ?? []), files, meta: nextMeta,
      hiveImageOrigins: shown.flatMap(line => (line.images ?? []).map(() => line.rpcId ?? null)) }'''),
           ('{ text, images = [], files = [], meta }, note, signal','{ text, images = [], files = [], meta, hiveImageOrigins }, note, signal'),
           ('images: prompt.images, files: prompt.files, meta: prompt.meta','images: prompt.images, files: prompt.files, meta: prompt.meta, hiveImageOrigins: prompt.hiveImageOrigins'),
           ('          images,\n          files,','          images,\n          hiveImageOrigins,\n          files,'))
    change(host/'delivery.js',
           ('    roomMessageIdentities,\n    shouldEnqueue,','    roomMessageIdentities,\n    hiveImageOrigins,\n    shouldEnqueue,'),
           ('      ...(validRoomMessageIdentities.length > 0 ?',"""      ...(role === 'room' && hiveImageOrigins?.length > 0 ? {hiveImageOrigins} : {}),
      ...(validRoomMessageIdentities.length > 0 ?"""))
    change(client/'team-core/actions.js',
           ('    pinStore: roster,',"""    skipImage: req => after(call('skip-image',req)),
    pinStore: roster,"""))
    # The portal takes focus before the lightbox can remember the thumbnail.
    # Capture the initiating button, then wait for the native modal to release
    # inert. Do not steal focus from the next dialog or from a different chat.
    change(client.parents[2]/'app/ui/src/composer-rails.js',
           ('onClick: () => onZoom?.(item),',
            'onClick: event => onZoom?.(item, event?.currentTarget),'))
    change(client.parents[2]/'app/ui/src/composer-area.js',
           ('onZoom: item => { if (item?.isImage && item.previewUrl) setZoomedAttachment(item) },',
            'onZoom: (item, trigger) => { if (item?.isImage && item.previewUrl) setZoomedAttachment({ ...item, trigger }) },'),
           ('onClose: () => setZoomedAttachment(null),',
            """onClose: () => {
        const trigger = zoomedAttachment.trigger
        setZoomedAttachment(null)
        if (trigger) requestAnimationFrame(() => {
          const doc = trigger.ownerDocument
          if (trigger.isConnected && !trigger.closest('[inert]') &&
              (doc.activeElement === doc.body || doc.activeElement === doc.documentElement)) {
            trigger.focus({ preventScroll: true })
          }
        })
      },"""))
    change(client.parents[2]/'app/ui/src/session-chat.js',
           ('import { PinButton }',"""import { ImageAccess } from '../../../ds-bot/src/client/skip-image-ui.js'
import { PinButton }"""),
           ('    attachNode,\n    bubbleNode,',"""    attachNode,
    !pendingSteering && !pendingClaimed && !classic ? h(ImageAccess,{row,sessionId,actions}) : null,
    bubbleNode,"""))
    change(client/'cells.js',
           ("import { PinButton, usePin }","""import { ImageAccess } from './skip-image-ui.js'
import { PinButton, usePin }"""),
           ("    h('div',{className:'hv-user-line'},","""    h(ImageAccess,{row,sessionId:row.sessionId??sessionId,actions}),
    h('div',{className:'hv-user-line'},"""))
    change(client/'styles.js',
           ('.hv-pin-trigger{display:inline-flex}',""".hv-image-access{display:flex;justify-content:flex-end;align-self:flex-end;margin:3px 0}
.hv-image-access button.bt-soft{display:inline-flex;align-items:center;gap:5px;color:var(--bt-ink-2)}
.hv-image-access svg{width:14px;height:14px}
.hv-image-menu{overflow:auto}
.hv-image-note{font-size:12px;color:var(--bt-ink-2);line-height:1.45;padding:4px 10px 8px;white-space:normal}
.hv-image-menu .bt-menu-label{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hv-pin-trigger{display:inline-flex}"""))
    with (client.parents[1]/'test/sections.test.js').open('a') as out:
        out.write('\n'+(HERE/'skip-image-host.check.js').read_text())
