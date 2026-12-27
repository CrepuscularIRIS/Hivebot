"""Make the native team header a private-space picker on managed local installations."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    shutil.copy(HERE/'spaces.js',client)
    change(client/'sidebar.js',
           ("import { HiveTabs,", """import { SpacePicker } from './spaces.js'
import { HiveTabs,"""),
           ("globalThis.dsBotApp?.localDesk ? h('strong', null, 'Hivebot') : h(BrandName)",
            """globalThis.dsBotApp?.spaces ? h(SpacePicker,{readOnly:!!roster.readOnly}) :
          globalThis.dsBotApp?.localDesk ? h('strong', null, 'Hivebot') : h(BrandName)"""))


def install(src, change):
    for file in ('hive_spaces.py','spaces.mjs','desktop-recovery.mjs'):
        shutil.copy(HERE/file,src)
    change(src/'main.mjs',
           ("import { serverControls }", """import { guardGraphics } from './desktop-recovery.mjs'
import { managedSpace, spaceReady, spaceControls, switchOnQuit, registerSpaceOpen } from './spaces.mjs'
import { serverControls }"""),
           ("const frameFile = join(app.getPath('userData')", """const hiveSoftwareGraphics = process.platform === 'linux' && process.env.DS_BOT_SHELL_DATA && guardGraphics(app)
const frameFile = join(app.getPath('userData')"""),
           ("  app.on('second-instance', (_event, _argv, _cwd, additionalData) => {", """  registerSpaceOpen(app, () => {
    if (shell.isSessionEnding() || shell.isQuitting() || relaunching || stopping) return false
    if (!startWindow.focus()) shell.open()
    return true
  })
  app.on('second-instance', (_event, _argv, _cwd, additionalData) => {"""),
           ("onRevealed: () => { hiveDraftTransfer=undefined;", "onRevealed: () => { spaceReady();hiveDraftTransfer=undefined;"),
           ("...(hiveOldPort && hiveDraftTransfer ?", """...(managedSpace ? ['--hive-spaces'] : []),
        ...(managedSpace && hiveSoftwareGraphics ? ['--hive-software-graphics'] : []),
        ...(hiveOldPort && hiveDraftTransfer ?"""),
           ("""  ipcMain.handle('hive:server',serverControls({
    current(event){""","""  function hiveActiveWindow(event){"""),
           ("""      return {host,attempt,frame:event.senderFrame,port,previous:hiveOldPort}
    },""", """      return {host,attempt,frame:event.senderFrame,port,previous:hiveOldPort}
  }
  if(managedSpace)ipcMain.handle('hive:spaces',spaceControls({
    mayList:fromWindow,current:hiveActiveWindow,restart:key=>switchOnQuit(app,key)
  }))
  ipcMain.handle('hive:server',serverControls({
    current:hiveActiveWindow,"""))
    change(src/'preload.cjs',
           ("          localDesk: request =>", """          ...(process.argv.includes('--hive-spaces') && process.isMainFrame ?
            {spaces:request=>ipcRenderer.invoke('hive:spaces',request),
             softwareGraphics:process.argv.includes('--hive-software-graphics')}:{}),
          localDesk: request =>"""))
