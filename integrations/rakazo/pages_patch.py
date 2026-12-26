"""Connect response actions to DS-Bot's profile, host lifecycle and native dialogs."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    for name in ('page-content.mjs', 'page-source.mjs', 'reply-pages.mjs', 'page-links.mjs'):
        shutil.copy(HERE / name, host)
    shutil.copy(HERE / 'pages-ui.js', client)
    change(host / 'storage-manifest.js',
           ("    name: 'coordination.sqlite',", """    name: 'hive-pages.sqlite',
    scope: 'bot-home',
    kind: 'file',
    owner: 'src/host/reply-pages.mjs',
    writeDiscipline: 'sqlite-tx',
    writeLeaseRequired: true,
    recovery: 'Private snapshots and versions. SQLite transactions fenced by the team lease.',
    rebuildable: false,
    hideFromBots: true,
    moveWithData: true,
    sqliteSidecars: true,
    privacyClass: 'home-generic',
    privacyTier: 'host',
    privacyShared: true,
  }),
  entry({
    name: 'coordination.sqlite',"""))
    change(host / 'channel.js',
           ('import { setMessagePin }', """import { pageLibrary } from './reply-pages.mjs'
import { replyContent } from './page-source.mjs'
import { setMessagePin }"""),
           ("'auto-read', 'message-pin'", "'reply-pages', 'auto-read', 'message-pin'"),
           ("  const allowPins = process.env.DS_BOT_APP === '1'", """  const allowPins = process.env.DS_BOT_APP === '1'
  let library"""),
           ("        case 'message-pin':", """        case 'reply-pages': {
          if (!allowPins || remote) return fail('Desktop only','bot/refused')
          await rt.load()
          library ??= pageLibrary(rt.home,req=>replyContent(rt,req),lease=>rt.assertTeamWriteLease(lease))
          return ok(await library.request(body,rt.teamWriteLease()))
        }
        case 'message-pin':"""),
           ('      void stagedUploads.dispose()', """      library?.dispose()
      void stagedUploads.dispose()"""))
    change(client / 'team-core/actions.js',
           ('    pinStore: roster,', """    pages: req => call('reply-pages',req),
    pinStore: roster,"""))
    change(client / 'message-pin-ui.js',
           ('  return {mark,pinned, busy,', '  return {owner:item.id,mark,pinned, busy,'))
    change(client / 'cells.js',
           ('import { useSpeech }', """import { createPageTitle, openPages } from './pages-ui.js'
import { FileIcon as PageIcon } from './icons.js'
import { useSpeech }"""),
           ('      speech.option?.(close),', """      pin && text?.trim() ? item(createPageTitle(),PageIcon,()=>openPages({
        owner:pin.owner,sessionId:imageSessionId,messageId:pinId
      })) : null,
      speech.option?.(close),"""))
    change(client / 'palette.js',
           ('import { localCommands,', """import { openPages, usePageSearch } from './pages-ui.js'
import { FileIcon as PageIcon } from './icons.js'
import { localCommands,"""),
           ('  const botRows = people.filter(', """  const pageRows=usePageSearch(actions,wanted,desktop && !roster.readOnly)
  if(pageRows.length)sections.push([language().startsWith('zh')?'页面':'Pages',pageRows])
  const botRows = people.filter("""),
           ('    ...localCommands({ localDesk:', """    desktop && !roster.readOnly && actions.pages && {
      key:'cmd:hive-pages',title:language().startsWith('zh')?'页面':'Pages',
      keywords:['Pages','页面'],icon:h(PageIcon),run:()=>openPages()
    },
    ...localCommands({ localDesk:"""))
    change(client / 'sidebar.js',
           ('import { LocalDesk }', """import { PageDesk } from './pages-ui.js'
import { LocalDesk }"""),
           ('    wideContent && roster.ready ? h(HiveTools,', """    desktopPins() && roster.ready && !roster.readOnly
      ? h(PageDesk,{actions,showPins:wideContent && pane==='chats'}) : null,
    wideContent && roster.ready ? h(HiveTools,"""))
    change(client / 'local.js',
           ('import { Dialog }', """import { FileIcon } from './icons.js'
import { openPages } from './pages-ui.js'
import { Dialog }"""),
           ("      link(l('Plugins','插件'),PlugIcon,settings('plugins'))", """      link(l('Plugins','插件'),PlugIcon,settings('plugins')),
      link(l('Pages','页面'),FileIcon,()=>openPages(),!!roster.readOnly)"""))
    change(client / 'styles.js',
           ('.hv-pin-trigger{display:inline-flex}', (HERE / 'pages.css').read_text() + '.hv-pin-trigger{display:inline-flex}'))
    with (client.parents[1] / 'test/sections.test.js').open('a') as out:
        out.write('\n' + (HERE / 'pages-host.check.js').read_text())
