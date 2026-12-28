"""Apply speech and quote controls only to the pinned desktop build."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    import dictation_patch
    dictation_patch.apply(client,change)
    shutil.copy(HERE / 'speech-ui.js', client)
    shutil.copy(HERE / 'speech.mjs', client / 'hive-speech.mjs')
    change(client / 'cells.js',
           ('import { PinButton, usePin }', """import { useSpeech } from './speech-ui.js'
import { PinButton, usePin }"""),
           ('  const pin = usePin({actions,', """  const speech = useSpeech(actions,imageSessionId,pinId,text)
  const pin = usePin({actions,"""),
           ("'data-open': panel !== null || tapped || undefined },", """'data-open': panel !== null || tapped || speech.speaking || undefined },
    speech.stop,"""),
           ("      item(t('Download'), DownloadIcon, download)", """      speech.option?.(close),
      item(t('Download'), DownloadIcon, download)"""))
    change(client / 'header.js',
           ('import { MessagePins }', """import { SpeechStatus } from './speech-ui.js'
import { MessagePins }"""),
           ('  const cleanHistory = inlineCleanHistory', """  const speechHeld = useUi(state => Boolean(state.voice))
  const cleanHistory = inlineCleanHistory"""),
           ('    !away ? h(MessagePins,', """    h(SpeechStatus,{sessionId,held:speechHeld || away}),
    !away ? h(MessagePins,"""))
    change(client / 'styles.js',
           ('.hv-pin-trigger{display:inline-flex}', """.hv-pin-trigger{display:inline-flex}
.bt-head-search.hv-speaking{width:auto;gap:2px;padding:0 6px;color:var(--bt-accent);background:var(--bt-hover)}
.bt-tool.hv-speech-stop{color:var(--bt-accent)}"""))
    change(client / 'context-menu.js',
           ("import { resetMenu }", """import { autoOption } from './speech-ui.js'
import { resetMenu }"""),
           ("      bot ? [t('Edit Bot'),", """      autoOption(bot,actions,roster.readOnly),
      bot ? [t('Edit Bot'),"""))
    change(client / 'team-core/actions.js',
           ('    pinStore: roster,', """    autoRead: (id,enabled) => after(call('auto-read',{id,enabled})),
    pinStore: roster,"""))
    change(client.parent / 'host/channel.js',
           ("'message-pin', 'set-flags'", "'auto-read', 'message-pin', 'set-flags'"),
           ("        case 'message-pin':", """        case 'auto-read': {
          if (!allowPins || typeof body.enabled !== 'boolean') return fail('Invalid voice preference', 'bot/unsupported')
          await rt.load()
          const bot = rt.botOf(body.id)
          if (!bot) return fail('Unknown Bot','bot/not-found')
          const check = () => {
            if (rt.botOf(body.id) !== bot) throw Error('This Bot changed. Reopen the chat.')
          }
          const publish = () => {
            if (body.enabled) bot.hiveReadReplies = true
            else delete bot.hiveReadReplies
          }
          await rt.save({required:true,syncRename:true,stage:()=>{
            check()
            const old = bot.hiveReadReplies
            publish()
            return () => { if (old === undefined) delete bot.hiveReadReplies
              else bot.hiveReadReplies = old }
          },beforeCommit:check,commit:publish})
          return ok(view())
        }
        case 'message-pin':"""))
    ui = client.parents[2] / 'app/ui/src'
    change(ui.parent / 'index.html', ("worker-src 'self' blob:;", "worker-src 'self' blob:; media-src 'self' blob:;"))
    change(ui / 'session-chat.js',
           ('import { PinButton }', """import { useAutoRead } from '../../../ds-bot/src/client/speech-ui.js'
import { PinButton }"""),
           ('  const turnSig = useMemo(() => turnFactsSignature(turnFacts)', """  useAutoRead(sessionId, classic || parent || readOnly ? null : bot, actions, turnFacts,log?.events)
  const turnSig = useMemo(() => turnFactsSignature(turnFacts)"""))
    change(ui / 'chat.js',
           ('export const TextSelectionOverlay = memo(', """import { quoteKey } from '../../../ds-bot/src/client/hive-speech.mjs'
export const TextSelectionOverlay = memo("""),
           ("    document.addEventListener('mouseup', capture)", """    const shortcut = event => {
      if (!quoteKey(event,isMacPlatform()) || interactingRef.current) return
      const button = hostRef.current?.querySelector('.bt-selection-quote:not(:disabled)')
      const range = readContainerSelection(containerRef.current,window.getSelection?.())
      if (!button || !range?.text?.trim() || range.quotable === false) return
      event.preventDefault()
      event.stopPropagation()
      button.click()
    }
    window.addEventListener('keydown',shortcut,true)
    document.addEventListener('mouseup', capture)"""),
           ("      document.removeEventListener('mouseup', capture)", """      window.removeEventListener('keydown',shortcut,true)
      document.removeEventListener('mouseup', capture)"""))
    change(client / 'text-annotation.js',
           ("        className: 'bt-selection-action bt-selection-quote',", """        className: 'bt-selection-action bt-selection-quote',
        title: hostT('quote.add') + (globalThis.navigator?.platform?.includes('Mac') ? ' (⌘L)' : ' (Ctrl+L)'),
        'aria-keyshortcuts': globalThis.navigator?.platform?.includes('Mac') ? 'Meta+L' : 'Control+L',"""))
    with (client.parents[1] / 'test/sections.test.js').open('a') as out:
        out.write('\n' + (HERE / 'speech-host.check.js').read_text())


def install(src, change):
    target = src / 'speech-local.mjs'
    if target.exists() or target.is_symlink():
        raise ValueError('Unexpected local speech module')
    shutil.copy(HERE / 'speech-local.mjs', target)
    change(src / 'main.mjs',
           ("  ipcMain.handle('hive:local',", """  ipcMain.handle('hive:speech', async (event,req) => {
    assertWindow(event)
    const {localClip} = await import('./speech-local.mjs')
    return localClip(event.sender,req)
  })
  ipcMain.handle('hive:local',"""))
    change(src / 'preload.cjs',
           ("    dataLocation: () =>", """    ...(process.platform === 'linux' ? {localSpeech:req=>ipcRenderer.invoke('hive:speech',req)} : {}),
    dataLocation: () =>"""))
