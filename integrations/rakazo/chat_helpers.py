"""Use the same catalog, follow transport and child navigation as the desktop."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    for name in ('chat-helpers.js', 'helper-state.mjs'):
        shutil.copy(HERE / name, client)
    ui = client.parents[2] / 'app/ui/src'
    host = client.parent / 'host'
    shutil.copy(HERE / 'helper-delivery.mjs', host)
    change(ui / 'chat.js',
           ("      await actions.send(targetId, text, sendOpts)", """      if (globalThis.dsBotApp?.localDesk && subagentContinuable && !isClassic && !isRoom) {
        sendOpts.helperParent = viewingSubagent.parentSessionId
      }
      await actions.send(targetId, text, sendOpts)"""),
           ("  }, [composerSessionId, actions, pendingStore])",
            "  }, [composerSessionId, actions, pendingStore, subagentContinuable, viewingSubagent, isRoom, isClassic])"))
    change(client / 'team-core/actions.js',
           ("        ...(options.images?.length ?", """        ...(options.helperParent ? { helperParent: options.helperParent } : {}),
        ...(options.images?.length ?"""))
    change(host / 'channel.js',
           ("import { shopping }", """import { deliverHelper } from './helper-delivery.mjs'
import { shopping }"""),
           ("        case 'send': {", """        case 'send': {
          if (body.helperParent !== undefined && (!allowPins || remote || meta?.validatePageAsk))
            return fail('Desktop helper only', 'bot/refused')"""),
           ("            delivered = await rt.sendUser({", """            delivered = await rt.sendUser({
              ...(body.helperParent !== undefined ? { helperParent: body.helperParent, dispatchSignal: signal } : {}),"""),
           ("  async function sendUser({ sessionId: ref,", "  async function sendUser({ helperParent, sessionId: ref,"),
           ("    const beforeGroupPrompt = rt.prepareApiGroupPrompt?.(requestId)", """    if (helperParent !== undefined) return deliverHelper(rt, {
      parent:helperParent,id:ref,requestId,content,files,mode,timeZone:providedTimeZone,signal:dispatchSignal
    })
    const beforeGroupPrompt = rt.prepareApiGroupPrompt?.(requestId)"""))
    change(ui / 'session-chat.js',
           ("        case 'deliverables': return h(DeliverablesRow, { row, sessionId, cwd, onOpenFile: openSessionFile, onRevealFolder: revealSessionFolder, actions, lang })", """        case 'deliverables': {
          const files = h(DeliverablesRow, { row, sessionId, cwd, onOpenFile: openSessionFile, onRevealFolder: revealSessionFolder, actions, lang })
          return parent ? h('div', { 'data-helper-files': row.seq }, files) : files
        }"""))
    change(ui / 'chat-transcript.js',
           ("  const dmMatches = dmChat.displaySessionId === viewedSessionId", """  const dmMatches = dmChat.displaySessionId === viewedSessionId
  useEffect(() => {
    const seq = viewingSubagent?.helperFileSeq
    const root = scrollerRef.current
    if (!root || !dmMatches || !Number.isSafeInteger(seq) || dmChat.log?.header?.id !== viewingSubagent.sessionId) return
    const marker = '[data-helper-files="' + seq + '"]'
    const jump = () => {
      const files = root.querySelector(marker)
      if (!files) return false
      breakFollow()
      highlightMessage(files)
      return true
    }
    if (jump()) return
    const observer = new MutationObserver(() => { if (jump()) observer.disconnect() })
    observer.observe(root, { subtree: true, childList: true })
    const timer = setTimeout(() => observer.disconnect(), 2500)
    return () => { clearTimeout(timer); observer.disconnect() }
  }, [viewingSubagent, dmMatches, dmChat.log?.header?.id, scrollerRef, breakFollow])"""),
           ("import { SubagentLineageBar }", """import { HelperShelf } from '../../../ds-bot/src/client/chat-helpers.js'
import { SubagentLineageBar }"""),
           ("          !subagentReadOnly ? h(PendingUserRows,", """          globalThis.dsBotApp?.localDesk && !isRoom && !isClassic && !viewingSubagent
            && !readOnly && dmMatches && rootSubagentCatalog?.length > 0
            ? h(HelperShelf, { key: viewedSessionId, parent: viewedSessionId, catalog: rootSubagentCatalog,
                actions, feed, disconnected: feedDisconnected || dmChat.failed, onOpenSubagent }) : null,
          !subagentReadOnly ? h(PendingUserRows,"""))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, (HERE / 'chat-helpers.css').read_text() + anchor))
