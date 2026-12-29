"""Add the pinned Rakazo marketplace to the existing DS-Bot Plugins subviews."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    backend(src / 'host', change)
    frontend(src / 'client', change)


def backend(host, change, native=False):
    shutil.copy(HERE / 'plugin-market.mjs', host)
    shutil.copy(HERE / 'skill-resources.mjs', host)
    endpoint = 'capability-save' if native else 'hive-mcp'
    guard = "process.env.DS_BOT_APP!=='1'" if native else "!allowPins"
    anchor = "        case '" + endpoint + "':"
    change(host / 'channel.js',
           ("'capability-save', 'capability-delete',", "'hive-market', 'capability-save', 'capability-delete',"),
           (anchor, f"""        case 'hive-market':
          if ({guard} || remote || meta?.validatePageAsk) return fail('Desktop only','bot/refused')
          await rt.load()
          return ok(await rt.hiveMarket(body))
""" + anchor))
    save = "    const previous = own(items, name)"
    remove = "    const item = own(items, String(name ?? ''))"
    export = "    capabilityLibraryView: libraryView,"
    change(host / 'capabilities.js',
           ("kind: 'skill', name: item.name, description: item.description, content: item.content }",
            "kind: 'skill', name: item.name, description: item.description, content: item.content, resources:item.hiveResources }"),
           ("c.skills.register({ name: config.name, description: config.description, source: 'runtime', content: config.content })",
            "registerSkill(c.skills, config, activeItem.hiveResources)"),
           ("const libraryView = () => Object.values(library()).map(item => ({",
            "const libraryView = () => Object.values(library()).map(({hiveResources,...item}) => ({"),
           ("export { mergeCapabilityLibrary }", """import { registerSkill } from './skill-resources.mjs'
import { marketHost } from './plugin-market.mjs'
export { mergeCapabilityLibrary }"""),
           (save,save + "\n    if (previous?.hivePackage) throw new Error('Manage this item in the plugin marketplace.')"),
           (remove,remove + "\n    if (item?.hivePackage) throw new Error('Manage this item in the plugin marketplace.')"),
           (export, """    hiveMarket:marketHost(rt,{
      library:ensureLibrary,commit:commitMutation,serialize:serializeMutation,
      build:def=>buildItemInput(def,{ui:true}).item,reconcile:()=>void scheduleReconcile()
    }),
""" + export))


def frontend(client, change, native=False):
    access = ",bots:roster.bots,onAccess:id=>actions.openSettings('bots',id)" if native else ''
    available = 'globalThis.dsBotApp && !readOnly' if native else 'globalThis.dsBotApp?.localDesk'
    shutil.copy(HERE / 'plugin-market.js', client)
    with (client.parents[2] / 'app/ui/src/app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'plugin-market.css').read_text())
    change(client / 'capability-settings.js',
           ("        item.builtin ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onEdit }",
            """        item.hivePackage ? h('span',{className:'bt-tag'},item.hivePackage.name) : null,
        item.builtin || item.hivePackage ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onEdit }"""),
           ("        item.builtin ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onDelete }",
            "        item.builtin || item.hivePackage ? null : h('button', { type: 'button', className: 'bt-soft bt-soft-sm', disabled, onClick: onDelete }"))
    change(client / 'plugins-page.js',
           ('import { Switch }', """import { PluginMarket,marketLabel } from './plugin-market.js'
import { Switch }"""),
           ('  // Subview: Plugin detail', """  if (subview==='hive-market' && """ + available + """)
    return h(PluginMarket,{back:()=>setSubview(null)""" + access + """})
  // Subview: Plugin detail"""),
           ("      openEnginePlugins ? h('button', {", """      """ + available + """ ? h('button',{type:'button',className:'bt-plg-engine-link',
        disabled:readOnly,onClick:()=>setSubview('hive-market')},marketLabel(),h(ChevronRightIcon)) : null,
      openEnginePlugins ? h('button', {"""))
