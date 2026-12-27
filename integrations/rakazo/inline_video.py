"""Use DS-Bot's existing attachment coordinates and file permissions."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    ui = client.parents[2] / 'app/ui/src'
    for name in ('inline-video.js', 'video-bytes.mjs', 'chat-files.js', 'chat-file-content.js', 'chat-pdf.js', 'chat-rate.mjs'):
        shutil.copy(HERE / name, client)
    # A document attachment isn't permission to read other files or fetch
    # tracking images. Normal DS-Bot chat markdown keeps its own policy.
    change(ui / 'markdown-image.js',
           ('  const ctx = normalizeMarkdownImageContext(useContext(MarkdownImageSession))',
            """  const session = useContext(MarkdownImageSession)
  if (session?.previewOnly) return h('span', { className: 'dsb-md-img-fallback' },
    h(ImageIcon), h('span', null, props.alt || t('Image')))
  const ctx = normalizeMarkdownImageContext(session)"""))
    change(ui / 'file-preview.js',
           ('function ZoomControls({ zoom,', 'export function ZoomControls({ zoom,'),
           ('const PDF_ZOOM_STEPS =', 'export const PDF_ZOOM_STEPS ='))
    change(client / 'speech-playback.js',
           ('const CJK =', "import { bindAudioRate } from './chat-rate.mjs'\nconst CJK ="),
           ('  const audio = new Audio()', '  const audio = new Audio()\n  const releaseRate = bindAudioRate(audio)'),
           ('    audio.onended = audio.onerror = null', '    releaseRate()\n    audio.onended = audio.onerror = null'))
    change(client / 'speech-ui.js',
           ('import {WaveIcon,StopIcon}', "import {currentRate} from './chat-rate.mjs'\nimport {WaveIcon,StopIcon}"),
           ('      utterance.lang=utterance.voice.lang','      utterance.lang=utterance.voice.lang\n      utterance.rate=currentRate()'))
    # A pending inbox row has an attachment ID, but file-download is allowed
    # only after the message is in the session history.
    change(ui / 'chat-transcript.js',
           ('attachments: blocks, sessionId: row.sessionId ?? activeSessionId',
            'attachments: blocks, pending: row.live === true, sessionId: row.sessionId ?? activeSessionId'))
    change(ui / 'session-chat.js',
           ('function UserAttachments({ attachments, sessionId, parent, mode, ancestors })',
            'function UserAttachments({ attachments, sessionId, parent, mode, ancestors, pending })'),
           ('h(UserAttachments, { attachments: row.attachments, sessionId, parent, mode, ancestors })',
            'h(UserAttachments, { attachments: row.attachments, pending: row.seq == null, sessionId, parent, mode, ancestors })'),
           ('import { ChatGallery,', """import { userAttachment } from '../../../ds-bot/src/client/inline-video.js'
import { ChatGallery,"""),
           ("    const meta = [fileExtension(file.name)?.toUpperCase().slice(0, 8),",
            """    const preview = !pending && !parent && userAttachment(sessionId, file)
    if (preview) return preview
    const meta = [fileExtension(file.name)?.toUpperCase().slice(0, 8),"""))
    change(client / 'user-message.js',
           ('export function EarlierUserAttachments(', """import { previewAction } from './chat-files.js'
import { userAttachment, withPreviews } from './inline-video.js'
export function EarlierUserAttachments("""),
           ("      const name = file?.name || t('File')",
            """      const preview = userAttachment(ownerSessionId, file)
      if (preview) return preview
      const name = file?.name || t('File')"""),
           ("  return h(DeepViewFileRows, {\n    className: 'bt-pfiles',",
            "  return withPreviews(items, h(DeepViewFileRows, {\n    className: 'bt-pfiles',"),
           ("    onOpen: open,\n  })", "    onOpen: open,\n    actions: item => [previewAction(item)],\n  }))"))
    change(ui / 'session-rare-rows.js',
           ("import { DeliveredImage }", """import { previewAction } from '../../../ds-bot/src/client/chat-files.js'
import { withPreviews } from '../../../ds-bot/src/client/inline-video.js'
import { DeliveredImage }"""),
           ('  const rowActions = (item) => [', '  const rowActions = (item) => [\n    previewAction(item),'),
           ("  return h(DeepViewFileRows, {\n    files: items,",
            "  return withPreviews(items, h(DeepViewFileRows, {\n    files: items,"),
           ("      description: item.description,\n    }),\n  })",
            "      description: item.description,\n    }),\n  }))"))
    anchor = '.hv-image-access{display:flex'
    css = ''.join((HERE / name).read_text() for name in ('inline-video.css', 'chat-files.css'))
    change(client / 'styles.js', (anchor, css + anchor))
