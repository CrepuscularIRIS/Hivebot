"""Attach local receipts to native private side chats, preserving DS-Bot's no-tool path."""
from pathlib import Path
import shutil

HERE=Path(__file__).resolve().parent


def apply(client,change):
    host=client.parent/'host'
    shutil.copy(HERE/'side-receipts.js',client)
    shutil.copy(HERE/'side-origin.mjs',host)
    change(host/'channel.js',("          return ok(await rt.sideNew({ sessionId: body.sessionId }))",
        """          if (body.origin !== undefined && !allowPins) return fail('Desktop only','bot/unsupported')
          return ok(await rt.sideNew({ sessionId: body.sessionId, origin:body.origin }))"""))
    change(host/'side.js',
        ("import { randomUUID }", """import { startAtMessage } from './side-origin.mjs'
import { randomUUID }"""),
        ("async function sideNew({ sessionId: raw })", "async function sideNew({ sessionId: raw, origin })"),
        ("    const chat = newChat(botId)", """    if (origin !== undefined) {
      if (raw !== origin?.sessionId) throw Error('Invalid side chat')
      const result=await startAtMessage(rt,botId,list,origin,newChat,()=>writeBot(botId))
      await rt.save()
      return result
    }
    const chat = newChat(botId)"""))
    change(client/'cells.js',
        ("import { PinButton, usePin }", """import { SideReceipts, useStartSide } from './side-receipts.js'
import { SideIcon as HiveSideIcon } from './icons.js'
import { PinButton, usePin }"""),
        ("  const speech = useSpeech(actions,imageSessionId,", """  const side=useStartSide(actions,imageSessionId,'response',pinId)
  const speech = useSpeech(actions,imageSessionId,"""),
        ("      item(t('Copy'), CopyIcon, copy),", """      item(t('Copy'), CopyIcon, copy),
      side ? h('button',{type:'button',role:'menuitem',disabled:side.busy,onClick:()=>{close(true);void side.start()}},
        h(HiveSideIcon),side.title) : null,"""),
        ("    Number.isFinite(time) ? h('div', { className: 'bt-utime', title: clockLabel(time) }, messageClock(time)) : null)\n}, sameBubbles",
        """    !streaming && sessionId && messageId ? h(SideReceipts,{actions,role:'response',sessionId:anchorSessionId??sessionId,messageId}) : null,
    Number.isFinite(time) ? h('div', { className: 'bt-utime', title: clockLabel(time) }, messageClock(time)) : null)
}, sameBubbles"""))
    change(client/'message-pin-ui.js',
        ("import {useMarked,", """import { SideReceipts, useStartSide } from './side-receipts.js'
import { SideIcon } from './icons.js'
import {useMarked,"""),
        ("  const pin = usePin(props)", """  const side=useStartSide(props.actions,props.sessionId,props.role,props.messageId)
  const pin = usePin(props)"""),
        ("  return pin && [", """  return pin && [
    h(SideReceipts,{key:'receipts',...props}),
    side && h('button',{key:'side',type:'button',className:'bt-tool hv-side-new',
      title:side.title,'aria-label':side.title,disabled:side.busy,
      onClick:e=>{e.stopPropagation();void side.start()}},h(SideIcon)),"""))
