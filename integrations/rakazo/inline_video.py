"""Use DS-Bot's existing attachment coordinates and file permissions."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    ui = client.parents[2] / 'app/ui/src'
    for name in ('inline-video.js', 'video-bytes.mjs'):
        shutil.copy(HERE / name, client)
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
           ('import { ChatGallery,', """import { userVideo } from '../../../ds-bot/src/client/inline-video.js'
import { ChatGallery,"""),
           ("    const meta = [fileExtension(file.name)?.toUpperCase().slice(0, 8),",
            """    const preview = !pending && !parent && userVideo(sessionId, file)
    if (preview) return preview
    const meta = [fileExtension(file.name)?.toUpperCase().slice(0, 8),"""))
    change(client / 'user-message.js',
           ('export function EarlierUserAttachments(', """import { userVideo, withVideos } from './inline-video.js'
export function EarlierUserAttachments("""),
           ("      const name = file?.name || t('File')",
            """      const preview = userVideo(ownerSessionId, file)
      if (preview) return preview
      const name = file?.name || t('File')"""),
           ("  return h(DeepViewFileRows, {\n    className: 'bt-pfiles',",
            "  return withVideos(items, h(DeepViewFileRows, {\n    className: 'bt-pfiles',"),
           ("    onOpen: open,\n  })", "    onOpen: open,\n  }))"))
    change(ui / 'session-rare-rows.js',
           ("import { DeliveredImage }", """import { withVideos } from '../../../ds-bot/src/client/inline-video.js'
import { DeliveredImage }"""),
           ("  return h(DeepViewFileRows, {\n    files: items,",
            "  return withVideos(items, h(DeepViewFileRows, {\n    files: items,"),
           ("      description: item.description,\n    }),\n  })",
            "      description: item.description,\n    }),\n  }))"))
    anchor = '.hv-image-access{display:flex'
    change(client / 'styles.js', (anchor, (HERE / 'inline-video.css').read_text() + anchor))
