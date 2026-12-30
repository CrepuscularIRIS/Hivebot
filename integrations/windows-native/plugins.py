"""Extend the DS Bot marketplace. Keep update serialization and DSH restore semantics."""
import shutil
import plugin_market
from pathlib import Path
HERE=Path(__file__).parent

def frontend(client,change):
    plugin_market.frontend(client,change,native=True)
    for name in ('plugin-patch.mjs','plugin-patch-ui.js'):
        shutil.copyfile(HERE/name,client/name)
    change(client/'plugins-page.js',
           ("import { Switch }","import { PatchSwitch } from './plugin-patch-ui.js'\nimport { Switch }"),
           ("import { Switch } from './bot-settings.js'",
            "import { SwitchRow } from './ui/controls.js'\nimport { Switch } from './bot-settings.js'"),
           ("  const [spec, setSpec] = useState('')",
            """  const [spec, setSpec] = useState('')
  const direct = Boolean(globalThis.dsBotApp && view?.managerAvailable && kind === 'dsh')
  const zh = language().startsWith('zh')"""),
           ("  const [prefixes, setPrefixes] = useState('')",
            """  const [prefixes, setPrefixes] = useState('')
  // Activation belongs to one reviewed install, including the browser slot.
  const [approvedInstall, approveInstall] = useState(null)
  const selection = direct && spec.trim() ? JSON.stringify([slot, spec, name, prefixes]) : null
  const activate = selection !== null && approvedInstall === selection
  useEffect(() => { approveInstall(null) }, [selection])"""),
           ("          await onInstallDirect({",
            """          await onInstallDirect({
            ...(direct ? {enableAfterInstall: activate} : {}),"""),
           ("        h('div', { className: 'bt-browser-form-foot' },",
            """        direct ? h(SwitchRow, {
          label: zh ? '安装后启用' : 'Enable after installation',
          hint: zh ? '默认保持停用。只安装可信来源的包，构建脚本仍需单独审批。'
            : 'Off by default. Install only trusted packages. Build scripts require separate approval.',
          on: activate, disabled: disabled || !selection, onChange: on => approveInstall(on ? selection : null),
        }) : null,
        h('div', { className: 'bt-browser-form-foot' },"""),
           ("function PluginDetailView({ plugin, bots,", "function PluginDetailView({ plugin, actions, refresh, exec, bots,"),
           ("        plugin: detailPlugin,","        plugin: detailPlugin, actions, refresh: load, exec,"),
           ("        (plugin.updatable && plugin.installed) || plugin.removable",
            """        !readOnly && managerAvailable && globalThis.dsBotApp && actions.hivePatch
          ? h(PatchSwitch,{plugin,actions,refresh,exec,disabled}) : null,
        (plugin.updatable && plugin.installed) || plugin.removable"""))
    change(client/'team-core/actions.js',
           ("    pluginsUpdate: (id, version) =>",
            """    hivePatch: (id, patch) => call('plugins-update',{id,patch}),
    pluginsUpdate: (id, version) =>"""))

def backend(host,change):
    plugin_market.backend(host,change,native=True)
    target=host/'plugins'
    shutil.copyfile(HERE/'plugin-patch.mjs',target/'plugin-patch.mjs')
    change(target/'index.js',
           ("import { join } from 'node:path'",
            "import { registryBundle } from './plugin-patch.mjs'\nimport { join } from 'node:path'"),
           ("updatable: Boolean(bundle?.updatable)", "updatable: registryBundle(bundle)"),
           ("updatable: Boolean(bundle.updatable)", "updatable: registryBundle(bundle)"),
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
           ("    const res = await pm.updateBundle(bundle.name, targetVersion)",
            """    const res = patch
      ? await (await import('./plugin-patch.mjs')).applyPatch(pm,patch,targetVersion)
      : await pm.updateBundle(bundle.name, targetVersion)"""),
           ("        return updatePlugin(body.id, body.version)",
            """        if (body.patch) return withHostMutation(()=>updatePluginInner(body.id, null, body.patch))
        return updatePlugin(body.id, body.version)"""))
    change(host/'channel.js',
           ("            if (remote && endpoint === 'plugins-surface')",
            """            if (body.patch && endpoint === 'plugins-update' && (remote || meta?.validatePageAsk || process.env.DS_BOT_APP !== '1'))
              return fail('Desktop only', 'bot/refused')
            if (remote && endpoint === 'plugins-surface')"""))


def build_market(app,git,node):
    """Compile the same catalog as Local 4, fetching only the pinned source inputs."""
    import subprocess
    from tempfile import TemporaryDirectory
    pin='ed5775f18219387c9f31d97cae4e241a1c96ea2e'
    source='https://github.com/elie222/rakazo.git'
    host=app/'node_modules/ds-bot/src/host/upstream/page-kit'
    client=app.parent/'ds-bot/src/client/upstream'
    with TemporaryDirectory(dir=app,prefix='market-') as tmp:
        def run(*args):
            subprocess.run(args,cwd=tmp,check=True,timeout=300)
        run(git,'init','-q')
        run(git,'fetch','-q','--depth=1','--filter=blob:limit=262144',source,pin)
        run(git,'-c','core.autocrlf=false','-c','core.longpaths=true','checkout','-q',pin,'--',
            'packages/core/src','packages/contracts/src','apps/api/src/integrations/skill-directory.ts',
            'packages/adapters/src/integrations','packages/adapters/src/tools/builtin-skills.prompt.ts',
            'packages/adapters/src/tools/curated-skills.prompt.ts','examples/plugins','LICENSE','NOTICE')
        for name in ('LICENSE','NOTICE'):
            if (Path(tmp)/name).read_bytes()!=(host.parent/name).read_bytes():
                raise ValueError('Review Rakazo marketplace notices before installation.')
        shutil.copyfile(plugin_market.HERE/'kit/market.mjs',Path(tmp)/'market.mjs')
        shutil.copyfile(HERE/'native-market.mjs',Path(tmp)/'native-market.mjs')
        run(node,'native-market.mjs',host,client)
