"""Desktop-only snapshots from the existing DS-Bot delivery controls."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    client, host = src / 'client', src / 'host'
    ui = src.parents[1] / 'app/ui/src'
    shutil.copy(HERE / 'artifact-store.mjs', host)
    shutil.copy(HERE / 'artifacts.js', client)
    with (ui / 'app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'artifacts.css').read_text())
    change(host / 'channel.js',
           ("'ticket-edit', 'task-note',", "'ticket-edit', 'artifact-library', 'task-note',"),
           ('export function install(rt) {', """import { artifacts } from './artifact-store.mjs'
export function install(rt) {"""),
           ("        case 'ticket-edit':", """        case 'artifact-library':
          if (!allowPins || remote || meta?.validatePageAsk) return fail('Desktop only', 'bot/refused')
          await rt.load()
          return ok(await artifacts(rt,body))
        case 'ticket-edit':"""))
    change(ui / 'app.js',
           ("import { TicketRoot }", """import { ArtifactRoot } from '../../../ds-bot/src/client/artifacts.js'
import { TicketRoot }"""),
           ('  globalThis.dsBotApp?.localDesk ? h(TicketRoot,', """  globalThis.dsBotApp?.localDesk ? h(ArtifactRoot, {useRoster:hooks.useRoster}) : null,
  globalThis.dsBotApp?.localDesk ? h(TicketRoot,"""))
    change(client / 'hive.js',
           ('import { TicketButton,', """import { LibraryButton } from './artifacts.js'
import { TicketButton,"""),
           ('    globalThis.dsBotApp?.localDesk && h(TicketButton,', """    globalThis.dsBotApp?.localDesk && h(LibraryButton),
    globalThis.dsBotApp?.localDesk && h(TicketButton,"""))
    change(ui / 'session-rare-rows.js',
           ('import { previewAction }', """import { snapshotAction } from '../../../ds-bot/src/client/artifacts.js'
import { previewAction }"""),
           ('    previewAction(item),', '    previewAction(item),\n    snapshotAction(item),'))
    change(client / 'chat-files.js', ('function save(name,bytes){', 'export function save(name,bytes){'))
    change(ui / 'delivered-image.js',
           ('import { useGallery,', """import { snapshotAction } from '../../../ds-bot/src/client/artifacts.js'
import { useGallery,"""),
           ("  const ready = src !== null && loadedSrc === src",
            """  const versions = snapshotAction({name,actionUrl,description})
  const ready = src !== null && loadedSrc === src"""),
           ("    ready ? null : card)", """    ready ? versions && h('div', null,
      h('button', { type:'button', className:'bt-soft bt-soft-sm', onClick:versions.onClick,
        'aria-label': versions.label+' · '+name }, versions.label)) : card)"""))
