"""Add the pinned Rakazo marketplace to the existing DS-Bot Plugins subviews."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'plugin-market.mjs', host)
    shutil.copy(HERE / 'skill-resources.mjs', host)
    shutil.copy(HERE / 'plugin-market.js', client)
    with (src.parents[1] / 'app/ui/src/app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'plugin-market.css').read_text())
    change(host / 'channel.js',
           ("'hive-mcp', 'capability-save',", "'hive-market', 'hive-mcp', 'capability-save',"),
           ("        case 'hive-mcp':", """        case 'hive-market':
          if (!allowPins || remote || meta?.validatePageAsk) return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(await rt.hiveMarket(body))
        case 'hive-mcp':"""))
    change(host / 'capabilities.js',
           ("content: item.content }\n  }\n  if (item.kind === 'mcp')", "content: item.content, resources:item.hiveResources }\n  }\n  if (item.kind === 'mcp')"),
           ("c.skills.register({ name: config.name, description: config.description, source: 'runtime', content: config.content })",
            "registerSkill(c.skills, config, activeItem.hiveResources)"),
           ("const libraryView = () => Object.values(library()).map(item => ({",
            "const libraryView = () => Object.values(library()).map(({hiveResources,...item}) => ({"),
           ("import { requestAccess,", """import { registerSkill } from './skill-resources.mjs'
import { marketHost } from './plugin-market.mjs'
import { requestAccess,"""),
           ("    if (previous?.hiveManaged && !ui)", """    if (previous?.hivePackage) throw new Error('Manage this item in the plugin marketplace.')
    if (previous?.hiveManaged && !ui)"""),
           ("    if (item.hiveManaged && !ui)", """    if (item.hivePackage) throw new Error('Manage this item in the plugin marketplace.')
    if (item.hiveManaged && !ui)"""),
           ('    hiveMcp(body){', """    hiveMarket:marketHost(rt,{
      library:ensureLibrary,commit:commitMutation,serialize:serializeMutation,
      build:def=>buildItemInput(def,{ui:true}).item,reconcile:()=>void scheduleReconcile()
    }),
    hiveMcp(body){"""))
    change(client / 'capability-settings.js',
           ("        item.builtin ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onEdit }",
            """        item.hivePackage ? h('span',{className:'bt-tag'},item.hivePackage.name) : null,
        item.builtin || item.hivePackage ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onEdit }"""),
           ("        item.builtin ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onDelete }",
            "        item.builtin || item.hivePackage ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onDelete }"))
    change(client / 'plugins-page.js',
           ('import { Switch }', """import { PluginMarket,marketLabel } from './plugin-market.js'
import { Switch }"""),
           ('  // Subview: Plugin detail', """  if (subview==='hive-market' && globalThis.dsBotApp?.localDesk)
    return h(PluginMarket,{back:()=>setSubview(null)})
  // Subview: Plugin detail"""),
           ("      openEnginePlugins ? h('button', {", """      globalThis.dsBotApp?.localDesk ? h('button',{type:'button',className:'bt-plg-engine-link',
        disabled:readOnly,onClick:()=>setSubview('hive-market')},marketLabel(),h(ChevronRightIcon)) : null,
      openEnginePlugins ? h('button', {"""))
