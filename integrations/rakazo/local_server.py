"""Use the DS-Bot desktop Host, native boot cards and fixed loopback port picker."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    client, host = src / 'client', src / 'host'
    shutil.copy(HERE / 'local-server.js', client)
    shutil.copy(HERE / 'server-idle.mjs', host)
    change(host / 'workspace-panel.js',
           ("import { createWorkspaceSearcher }", """import { serverIdle } from './server-idle.mjs'
import { createWorkspaceSearcher }"""),
           ("  const onHostIpc = (message) => {", """  const onHostIpc = (message) => {
    if(message?.type==='hive:server-check'&&typeof message.id==='string'){
      try{hostIpc.send({type:'hive:server-result',id:message.id,result:serverIdle(rt)})}catch{}
      return
    }"""))
    change(client / 'settings.js',
           ("export function GeneralPage(", """import { LocalServerSection } from './local-server.js'
export function GeneralPage("""),
           ("    h(NetworkSection, { key: 'network' }),", """    h(NetworkSection, { key: 'network' }),
    globalThis.dsBotApp?.localServer ? h(LocalServerSection,{key:'local-server',Section:SetSection,Row:SetRow,readOnly,roster}) : null,"""))
    # Restore plain text before the first composer reads it. Never enqueue a send.
    with (client / 'draft-keep.js').open('a') as f:
        f.write("""
if(globalThis.dsBotApp?.resumeLocalDrafts){
  for(const row of globalThis.dsBotApp.resumeLocalDrafts()){
    if(!readDraftSnapshot(row.chatId))keepDraftText(row)
  }
}
""")
    change(src.parents[1] / 'app/ui/src/overlays-lazy.js',
           ('export function Overlays(', """import { useServerNotice } from '../../../ds-bot/src/client/local-server.js'
export function Overlays("""),
           ('  const rosterReady = roster.ready === true', """  const rosterReady = roster.ready === true
  useServerNotice(rosterReady,actions)"""))


def install(src, change):
    target = src / 'local-server.mjs'
    with target.open('xb') as f:
        f.write((HERE / target.name).read_bytes())
    change(src / 'host-port.mjs',
           ('async function hostPort(file)', 'async function hostPort(file, changed)'),
           ('  return port\n}', '  changed?.(kept && kept!==port ? kept : undefined)\n  return port\n}'))
    change(src / 'preload.cjs',
           ("? { teamQuestions: req =>", """? { localServer: req => ipcRenderer.invoke('hive:server',req),
          ...(process.argv.includes('--hive-resume-drafts') && process.isMainFrame ?
            {resumeLocalDrafts:()=>ipcRenderer.sendSync('hive:resume-drafts')}:{}),
          teamQuestions: req =>"""))
    change(src / 'main.mjs',
           ("import { hostPort }", """import { serverControls } from './local-server.mjs'
import { hostPort }"""),
           ("let origin\nlet port", """let origin
let port
let hiveOldPort
let hiveStandby = false
let hiveDraftTransfer"""),
           ("...(displayEnv(process.env) ? ['--hive-local'] : [])", """...(displayEnv(process.env) ? ['--hive-local'] : []),
        ...(hiveOldPort && hiveDraftTransfer ? ['--hive-resume-drafts'] : [])"""),
           ("  launchUrl = engine.url", """  if(hiveDraftTransfer){
    if(!hiveOldPort||hiveDraftTransfer.dataDir!==places.dataDir)hiveDraftTransfer=undefined
    else Object.assign(hiveDraftTransfer,{win,host,mine})
  }
  launchUrl = engine.url"""),
           ("    onRevealed: () => { chatgptGates", "    onRevealed: () => { hiveDraftTransfer=undefined;chatgptGates"),
           ("port = await hostPort(join(app.getPath('userData'), 'host-port.json'))",
            "port = await hostPort(join(app.getPath('userData'), 'host-port.json'), previous => { hiveOldPort=previous })"),
           ("    onAnswer: (value) => {", """    onAnswer: (value) => {
      if(value==='hive-resume'){
        if(hiveStandby && !stopping && !restarting && !shell.isQuitting()){
          hiveStandby=false
          startWindow.restart()
          retry().catch(fail)
        }
        return
      }"""),
           ("  ipcMain.handle('hive:local',", """  // A one-shot handoff to the new Host in the same app and team. No state
  // is sent to the listener that took the old port, or written to a transfer file.
  ipcMain.on('hive:resume-drafts',event=>{
    const saved=hiveDraftTransfer
    if(!saved||saved.mine!==attempt||saved.host!==host||saved.win!==mainWindow||
        !fromWindow(event)||saved.dataDir!==places?.dataDir||!hiveOldPort){event.returnValue=[];return}
    hiveDraftTransfer=undefined
    event.returnValue=saved.rows
  })
  ipcMain.handle('hive:server',serverControls({
    current(event){
      if(!displayEnv(process.env)||!fromWindow(event)||!host||!hostReady||!mainReady||
        !startWindow.revealed||failed||stopping||restarting||relaunching||picking||
        copying!==undefined||answering!==undefined||shell.isQuitting()||shell.isSessionEnding())return
      return {host,attempt,frame:event.senderFrame,port,previous:hiveOldPort}
    },
    pause({host:old},zh,rows){
      hiveDraftTransfer=rows.length?{dataDir:places.dataDir,rows}:undefined
      const mine=++attempt
      forgetHost()
      startWindow.hivePause(zh)
      // No hidden page should keep reconnecting when this origin is released.
      mainWindow?.destroy()
      void old.stop().then(()=>{
        if(mine!==attempt||stopping||host!==old)return
        host=undefined
        port=undefined
        origin=undefined
        hiveStandby=true
        startWindow.card({kind:'hiveStopped',heading:zh?'本机服务已停止':'Local server stopped',
          note:zh?'启动后将重新打开当前团队。':'Start the server to reopen this team.',
          button:zh?'启动服务':'Start server'})
      }).catch(fail)
    }
  }))
  ipcMain.handle('hive:local',"""))
    change(src / 'start-window.mjs',
           ("  fail(error, kind = 'later', recover = false) {", """  hivePause(zh) {
    this.#clearPendingReveal()
    this.#destroy()
    this.open('later')
    this.card({kind:'hiveStopping',heading:zh?'正在停止本机服务…':'Stopping local server…'})
  }

  fail(error, kind = 'later', recover = false) {"""))
    change(src / 'start/start.html',
           ('<section class="card" data-kind="recommend"', """<section class="card" data-kind="hiveStopping" hidden><div class="card-scroll"><h2 class="card-title" data-t="hive.heading"></h2></div></section>
<section class="card" data-kind="hiveStopped" hidden><div class="card-scroll"><h2 class="card-title" data-t="hive.heading"></h2><p class="lead" data-t="hive.note"></p></div><div class="card-actions"><button class="btn" data-look="primary" data-main data-act="answer" data-detail="hive-resume" data-t="hive.button"></button></div></section>
<section class="card" data-kind="recommend" """.rstrip()))
    change(src / 'start/text.mjs',
           ('export function t(lang, key, vars) {', """export function t(lang, key, vars) {
  if(key==='hive.heading')return '{heading}'
  if(key==='hive.note')return '{note}'
  if(key==='hive.button')return '{button}'"""))
