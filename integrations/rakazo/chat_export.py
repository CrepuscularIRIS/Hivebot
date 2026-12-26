"""Bind the local Markdown download to DS-Bot's sidebar and history projections."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    shutil.copy(HERE / 'chat-export.mjs', host)
    shutil.copy(HERE / 'chat-export-ui.js', client)
    change(host / 'mobile.js',
           ('  async function roomChat(body) {', '''  rt.hiveExportRoom = (roomId,cursor) => roomChat({roomId,cursor},true)
  async function roomChat(body, exporting = false) {'''),
           ('const canSkipUnreadable = cursor !== undefined', 'const canSkipUnreadable = !exporting && cursor !== undefined'))
    change(host / 'channel.js',
           ('import { pageLibrary }', """import { exportConversation } from './chat-export.mjs'
import { redactSecretsForLog as redactExport } from '../shared/secret-mask.js'
import { pageLibrary }"""),
           ("'reply-pages', 'auto-read'", "'chat-markdown', 'reply-pages', 'auto-read'"),
           ("        case 'reply-pages': {", """        case 'chat-markdown': {
          if (!allowPins || remote) return fail('Desktop only','bot/refused')
          await rt.load()
          try { return ok(await exportConversation(rt,body,redactExport,signal)) }
          catch (error) { return ok({error:error?.exportCode ?? 'history'}) }
        }
        case 'reply-pages': {"""))
    change(client / 'team-core/actions.js',
           ('    pinStore: roster,', """    exportConversation: req => call('chat-markdown',req),
    pinStore: roster,"""))
    change(client / 'context-menu.js',
           ("import { resetMenu }", """import { exportMenu } from './chat-export-ui.js'
import { resetMenu }"""),
           ("      [t('Copy conversation as Markdown'),", """      !isTile && desktopPins() ? exportMenu(entry,!!room,actions) : null,
      [t('Copy conversation as Markdown'),"""))
