"""Reuse the Local 4 renderer on DS-Bot's own 0.4.15 Host, without a Linux bridge."""
import shutil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'rakazo'))
from build import REV, change, patch_client


def apply(source):
    client = source/'ds-bot/src/client'
    patch_client(client)
    import board
    board.frontend(client, source/"app/ui/src", change)
    change(client/'sidebar.js',
           ("globalThis.dsBotApp?.localDesk ? h('strong', null, 'Hivebot') : h(BrandName)",
            "h('strong', { 'data-hive-native': 'windows' }, 'Hivebot')"),
           ("title:'Hivebot Local 4 · DS Bot'", "title:'Hivebot Native · DS Bot 0.4.15'"))
    change(client/'local.js',
           ("""h('small',{role:'status'},l('Hive Desk is disconnected. Open Hivebot Local with Start-Hivebot.cmd on Windows.',
        'Hive Desk 未连接。Windows 请用本地包的 Start-Hivebot.cmd 启动。'))""",
            """h('small',{'data-hive-device':'win32'},l('Windows · Access follows DS Bot permissions',
        'Windows · 操控权限由 DS Bot 管理'))"""))

    here = Path(__file__).parent
    for name in ['native-panel.js','native-calls.js','call-state.mjs']:
        shutil.copy(here / name, client)
    change(source / 'app/ui/src/overlays-lazy.js',
           ("import { createPortal }", """import { Incoming } from '../../../ds-bot/src/client/native-calls.js'
import { createPortal }"""),
           ("    ui.voice ? h(OverlayBoundary, {", """    h(OverlayBoundary, { key: 'hive:calls', name: 'incoming', notify: false },
      h(Incoming, { roster, actions, voice: ui.voice })),
    ui.voice ? h(OverlayBoundary, {"""))
    marker = 'export const SIDEBAR_CSS = `'
    change(client / 'sidebar.js', (marker, marker + (here / 'native-panel.css').read_text()))
    shell = source / 'app/src'
    shutil.copy(here / 'native-view.mjs', shell)
    change(shell / 'main.mjs',
           ("import { app, BrowserWindow,", """import { installWindowPicker } from './native-view.mjs'
import { app, desktopCapturer, BrowserWindow,"""),
           ('  mainWindow = win\n', """  mainWindow = win
  installWindowPicker({ win, origin, desktopCapturer, Menu, chinese: app.getLocale().startsWith('zh') })
"""))
    change(client / 'local.js',
           ("import { useMemo }", "import { MemberComputer } from './native-panel.js'\nimport { useMemo }"),
           ("    h('div',{className:'hv-links'},\n      link(l('Files'",
            """    h(MemberComputer,{key:sid,bot,roster,actions}),
    h('div',{className:'hv-links'},
      link(l('Files'"""))
    # Make the Computer tab discoverable even before activation. Preview is
    # local to the operator. Only the upstream component can issue Bot actions.
    change(client / 'details-drawer.js',
           ("import { isMainOf }", "import { NativePanel } from './native-panel.js'\nimport { isMainOf }"),
           ("startTab === 'computer' && owner && roster.computer?.enabled === true", "startTab === 'computer' && owner && !roster.readOnly"),
           ("...(bot && roster.computer?.enabled === true ? ['computer']", "...(bot && !roster.readOnly ? ['computer']"),
           ("bot && activeTab === 'computer' ? h(ComputerView, { bot, actions, hooks: { useComputer } }) : null,",
            """bot && activeTab === 'computer' ? h(NativePanel, { key: bot.id, bot, roster, actions },
        h(ComputerView, { bot, actions, hooks: { useComputer } })) : null,"""))
