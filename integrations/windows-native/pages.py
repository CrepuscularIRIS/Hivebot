"""Reuse the existing private Pages library, with no remote service or executable page kits."""
from pathlib import Path
import shutil

HERE=Path(__file__).parent
SHARED=HERE.parent/'rakazo'
FILES=('reply-pages.mjs','page-content.mjs','page-links.mjs','page-buttons.mjs','chat-pages.mjs',
       'collection-calendar.mjs','record-links.mjs','collections.mjs','page-routines.mjs','page-kit.mjs',
       'chat-plot.mjs','upstream/page-reference.mjs','upstream/NOTICE','upstream/LICENSE')


def backend(host,change):
    for file in FILES:
        dest=host/file
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(SHARED/file,dest)
    change(host/'storage-manifest.js',("    name: 'coordination.sqlite',", """    name: 'hive-pages.sqlite',
    scope: 'bot-home',
    kind: 'file',
    owner: 'src/host/reply-pages.mjs',
    writeDiscipline: 'sqlite-tx',
    writeLeaseRequired: true,
    recovery: 'Local revision history guarded by the team write lease.',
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
    change(host/'channel.js',
           ("'ticket-edit', 'task-note',", "'reply-pages', 'ticket-edit', 'task-note',"),
           ("export function install(rt) {", """import {pageLibrary} from './reply-pages.mjs'
export function install(rt) {
  let library
  rt.hivePageStore = () => library ??= pageLibrary(rt.home,undefined,lease=>rt.assertTeamWriteLease(lease))"""),
           ("        case 'ticket-edit':", """        case 'reply-pages': {
          if (process.env.DS_BOT_APP!=='1'||remote||meta?.validatePageAsk||
              !['list','get','edit','new','remove','restore','share','private'].includes(body.op))
            return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(await rt.hivePageStore().request(body,rt.teamWriteLease()))
        }
        case 'ticket-edit':"""),
           ('      void stagedUploads.dispose()',"""      library?.dispose()
      void stagedUploads.dispose()"""))
    change(host/'constants.js',
           ("  'open_canvas', 'open_reader',\n]\n// Team-meta", """  'open_canvas', 'open_reader',
  ...(process.env.DS_BOT_APP === '1' ? ['save_page'] : []),
]
// Team-meta"""),
           ("  'browser_handoff',\n  'ask_user', 'show_view',","""  'browser_handoff',
  ...(process.env.DS_BOT_APP === '1' ? ['save_page'] : []),
  'ask_user', 'show_view',"""))
    change(host/'tools.js',
           ("import { defineTool }", """import { agentScope, pageSpec } from './chat-pages.mjs'
import { maskSecrets as maskPage } from '../shared/secret-mask.js'
import { defineTool }"""),
           ("  rt.teamTools.push(defineTool({\n    name: 'show_view',", """  if (process.env.DS_BOT_APP === '1') rt.teamTools.push(defineTool({
    name: pageSpec.name, output,
    description: 'Save a plain text document in this chat with title and source. List or read by pageId before editing. Supply the current version to update. The user can open it under Computer > Pages.',
    parameters: Object.fromEntries(Object.entries(pageSpec.parameters).filter(([key])=>!['help','pin'].includes(key))),
    async execute(args,exec) {
      try {
        await rt.load()
        const session=exec.agent?.id
        const scope=()=>agentScope(rt,session)
        scope()
        const input={...(rt.redactGroupVault?.(session,args) ?? args)}
        if(input.help!==undefined||input.pin!==undefined)throw Error('Unsupported option')
        for(const name of ['source','title']) if(typeof input[name]==='string')input[name]=maskPage(input[name])
        const result=await rt.hivePageStore().fromBot(input,rt.teamWriteLease(),scope)
        delete result.mention
        return JSON.stringify(result)
      } catch(e) {return JSON.stringify({error:e.message})}
    },
  }))
  rt.teamTools.push(defineTool({
    name: 'show_view',"""))


def frontend(client,change):
    for module in ['pages-ui-native.js','minutes.mjs']:
        shutil.copyfile(HERE/module,client/module)
    change(client/'team-core/actions.js',('    editTicket: req =>','''    pages: req => call('reply-pages',req),
    editTicket: req =>'''))
    change(client/'local.js',
           ("import { MemberComputer }", "import { Library } from './pages-ui-native.js'\nimport { MemberComputer }"),
           ("    h('p',null,l('Team','团队')),","""    h('p',null,l('Team','团队')),
    !roster.readOnly&&h(Library,{actions,roster}),"""))
