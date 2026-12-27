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
    for file in ('hive_spaces.py','spaces.mjs'):
        shutil.copy(HERE/file,src)
    change(src/'main.mjs',
           ("import { serverControls }", """import { managedSpace, spaceReady, spaceControls, switchOnQuit } from './spaces.mjs'
import { serverControls }"""),
           ("onRevealed: () => { hiveDraftTransfer=undefined;", "onRevealed: () => { spaceReady();hiveDraftTransfer=undefined;"),
           ("...(hiveOldPort && hiveDraftTransfer ?", """...(managedSpace ? ['--hive-spaces'] : []),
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
            {spaces:request=>ipcRenderer.invoke('hive:spaces',request)}:{}),
          localDesk: request =>"""))
