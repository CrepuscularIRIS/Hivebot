"""Place user-confirmed shares via DS-Bot's own attachment and draft lifecycle."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    ui = client.parents[2] / 'app/ui/src'
    for name in ('incoming.js', 'incoming.mjs'):
        shutil.copy(HERE / name, client)
    with (ui / 'app.css').open('a') as styles:
        styles.write('\n'+(HERE / 'incoming.css').read_text())
    change(client/'new-chat.js',
           ("import { PlusIcon, PeopleIcon, ArrowUpIcon }", """import { shareName, beginShare } from './incoming.js'
import { ShareIcon, PlusIcon, PeopleIcon, ArrowUpIcon }"""),
           ('    // A team holds at most one DSH Agent;', """    if(globalThis.dsBotApp?.localDesk && !roster.readOnly) options.push({
      key:'hive-share',icon:h(ShareIcon),label:shareName(),run:()=>{close();beginShare()},
    })
    // A team holds at most one DSH Agent;"""))
    change(client/'sidebar.js',
           ("import { Collections, SnoozePicker", """import { SharePicker } from './incoming.js'
import { Collections, SnoozePicker"""),
           ('    h(SnoozePicker, { shelf, roster }),', """    h(SharePicker, { shelf, roster, actions }),
    h(SnoozePicker, { shelf, roster }),"""))
    change(ui/'composer-area.js',
           ("import { ChatModel }", """import { transfer as hiveTransfer } from '../../../ds-bot/src/client/incoming.mjs'
import { ChatModel }"""),
           ('    if (overImageCount > 0) setError(', """    if (extraMeta?.hiveBatch && next.length !== list.length) {
      for (const item of next) if (item.previewUrl) {
        ownedUrlsRef.current.delete(item.previewUrl)
        revokeUrl(item.previewUrl)
      }
      return false
    }
    if (overImageCount > 0) setError("""),
           ('  }, [disabled, buildAttachmentEntries, startAttachmentUpload])',
            """    if (extraMeta?.hiveBatch) return true
  }, [disabled, buildAttachmentEntries, startAttachmentUpload])"""),
           ('  const withdrawFnRef = useRef(', r"""  useEffect(() => {
    if (!globalThis.dsBotApp?.localDesk || !chatId || isSubagent || disabled || reconnecting || roster.readOnly) return
    return hiveTransfer.receive({
      id:chatId, part:sessionId,
      active:()=>{
        const live=rosterRef.current
        const item=live?.byId?.[chatId] ?? live?.roomsById?.[chatId]
        return item && !item.hidden && !item.hiveArchive && !live.readOnly &&
          chatOfSession(live,chatId)?.part === sessionId && hydratedChatRef.current === chatId &&
          field.current?.isConnected && field.current.getClientRects().length>0 && !field.current.disabled
      },
      put:({text:incoming,files})=>{
        if (files.length && !addFiles(files, {hiveBatch:true})) return false
        if (incoming.trim()) {
          const old=textRef.current ?? ''
          const merged=old+(old ? '\n\n' : '')+incoming
          noteTextEdit()
          textRef.current=merged
          setText(merged)
          setCaret(merged.length)
        }
        requestAnimationFrame(()=>field.current?.focus?.({preventScroll:true}))
        return true
      },
    })
  },[chatId,sessionId,isSubagent,disabled,reconnecting,roster.readOnly,addFiles,noteTextEdit])

  const withdrawFnRef = useRef("""))
