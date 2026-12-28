"""Extend the DS Bot marketplace. Keep update serialization and DSH restore semantics."""
import shutil
from pathlib import Path
HERE=Path(__file__).parent

def frontend(client,change):
    for name in ('plugin-patch.mjs','plugin-patch-ui.js'):
        shutil.copyfile(HERE/name,client/name)
    change(client/'plugins-page.js',
           ("import { Switch }","import { PatchSwitch } from './plugin-patch-ui.js'\nimport { Switch }"),
           ("function PluginDetailView({ plugin, bots,", "function PluginDetailView({ plugin, actions, refresh, bots,"),
           ("        plugin: detailPlugin,","        plugin: detailPlugin, actions, refresh: load,"),
           ("        (plugin.updatable && plugin.installed) || plugin.removable",
            """        !readOnly && managerAvailable && globalThis.dsBotApp && actions.hivePatch
          ? h(PatchSwitch,{plugin,actions,refresh}) : null,
        (plugin.updatable && plugin.installed) || plugin.removable"""))
    change(client/'team-core/actions.js',
           ("    pluginsUpdate: (id, version) =>",
            """    hivePatch: (id, patch) => call('plugins-update',{id,patch}),
    pluginsUpdate: (id, version) =>"""))

def backend(host,change):
    target=host/'plugins'
    shutil.copyfile(HERE/'plugin-patch.mjs',target/'plugin-patch.mjs')
    change(target/'index.js',
           ("  async function updatePluginInner(id, version) {",
            "  async function updatePluginInner(id, version, patch) {"),
           ("    let targetVersion = version ? String(version).trim() : ''",
            """    if (patch) {
      const {stagePatch}=await import('./plugin-patch.mjs')
      const view=await buildPluginsView()
      const current=view.plugins.find(row=>row.id===targetId)
      version=await stagePatch(current,patch,pm,bundle)
      if (!version) return {unchanged:true}
    }
    let targetVersion = version ? String(version).trim() : ''"""),
           ("    const wasEnabled = bundle.enabled === true",
            """    if (patch && bundle.enabled !== false) throw Error('Plugin state changed.')
    const wasEnabled = bundle.enabled === true"""),
           ("        return updatePlugin(body.id, body.version)",
            """        if (body.patch) return withHostMutation(()=>updatePluginInner(body.id, null, body.patch))
        return updatePlugin(body.id, body.version)"""))
    change(host/'channel.js',
           ("            if (remote && endpoint === 'plugins-surface')",
            """            if (body.patch && endpoint === 'plugins-update' && (remote || process.env.DS_BOT_APP !== '1'))
              return fail('Desktop only', 'bot/refused')
            if (remote && endpoint === 'plugins-surface')"""))
