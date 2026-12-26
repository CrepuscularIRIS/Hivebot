"""Wire local message bookmarks into DS-Bot's own message tools and history walker."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    shutil.copy(HERE / 'message-pins.mjs', client.parent / 'shared')
    shutil.copy(HERE / 'message-pins-host.mjs', host)
    shutil.copy(HERE / 'message-pin-ui.js', client)
    change(host / 'channel.js',
           ('import { randomUUID }', """import { setMessagePin } from './message-pins-host.mjs'
import { randomUUID }"""),
           ("'set-flags', 'section-save'", "'message-pin', 'set-flags', 'section-save'"),
           ('export function install(rt) {', """export function install(rt) {
  const allowPins = process.env.DS_BOT_APP === '1'"""),
           ("        case 'set-flags':", """        case 'message-pin':
          if (!allowPins) return fail('Desktop only', 'bot/unsupported')
          await rt.load()
          await setMessagePin(rt, body)
          return ok(view())
        case 'set-flags':"""))
    change(client / 'team-core/actions.js',
           ('    reorderPinned: payload', """    pinStore: roster,
    pinMessage: payload => after(call('message-pin', payload)),
    reorderPinned: payload"""))
    change(client / 'header.js',
           ('export function HeaderPill(', """import { MessagePins } from './message-pin-ui.js'
export function HeaderPill("""),
           ('    cleanHistory ? h(InlineCleanHistory,', """    !away ? h(MessagePins, {key:'pins:'+sessionId,sessionId,roster,actions}) : null,
    cleanHistory ? h(InlineCleanHistory,"""))
    change(client / 'message-jump.js',
           ('    snippet: target.snippet,', """    ...(target.anchorPart ? {anchorPart:target.anchorPart} : {}),
    snippet: target.snippet,"""),
           ('{ sessionId, sessionIds, turn, snippet, synthetic, role, group, messageId }',
            '{ sessionId, sessionIds, turn, snippet, synthetic, role, group, messageId, anchorPart }'),
           ('      return allowedSessions ?', """      if (anchorPart) return rowSession === anchorPart
      return allowedSessions ?"""))
    change(client.parents[2] / 'app/ui/src/session-chat.js',
           ('import { messageAnchor,', """import { PinButton } from '../../../ds-bot/src/client/message-pin-ui.js'
import { messageAnchor,"""),
           ("  row.text === '' ? null : h('div', { className: 'bt-utools', 'data-open': toolsOpen || undefined }, h(CopyTextButton, { text: copyText })))",
            """  h('div', { className: 'bt-utools', 'data-open': toolsOpen || undefined },
    !pendingSteering && !pendingClaimed ? h(PinButton,{actions,sessionId,role:'prompt',messageId:sessionEventMessageId(row.seq),text:row.text}) : null,
    row.text === '' ? null : h(CopyTextButton, { text: copyText })))"""))
    change(client / 'cells.js',
           ("import { messageAnchor,", """import { PinButton, usePin } from './message-pin-ui.js'
import { PinIcon, PinMarkIcon } from './icons.js'
import { messageAnchor,"""),
           ('imageSessionId: anchorSessionId ?? sessionId, msgKey,',
            'imageSessionId: anchorSessionId ?? sessionId, pinId:streaming ? undefined : messageId, msgKey,'),
           ('  && a.imageSessionId === b.imageSessionId', """  && a.pinId === b.pinId
  && a.imageSessionId === b.imageSessionId"""),
           ('sessionId, imageSessionId, msgKey,', 'sessionId, imageSessionId, pinId, msgKey,'),
           ('h(MessageTools, { text: folded', 'h(MessageTools, { pinId, imageSessionId, text: folded'),
           ('function MessageTools({ text, name, sessionId, react, actions, open: tapped }) {',
            """function MessageTools({ pinId, imageSessionId, text, name, sessionId, react, actions, open: tapped }) {
  const pin = usePin({actions,sessionId:imageSessionId,role:'response',messageId:pinId,text})"""),
           ("      item(t('Copy'), CopyIcon, copy), item(t('Download'), DownloadIcon, download)",
            """      item(t('Copy'), CopyIcon, copy),
      pin ? h('button',{type:'button',role:'menuitem',disabled:pin.busy,onClick:()=>{close(true);pin.toggle()}},
        h(pin.pinned ? PinMarkIcon : PinIcon),pin.title) : null,
      item(t('Download'), DownloadIcon, download)"""),
           ('  const fileCards = fileList.length', """  const pinId = messageIds?.length > 1 ? undefined : messageId
  const fileCards = fileList.length"""),
           ('    filesOnly\n      ? (flat', """    filesOnly ? h(PinButton,{actions,sessionId:anchorSessionId,role:'response',messageId:pinId}) : null,
    filesOnly
      ? (flat"""),
           ('sessionId: quoteSession, anchorSessionId, anchor:', 'sessionId: quoteSession, messageId:pinId, anchorSessionId, anchor:'),
           ("    showBubble ? h('div', { className: 'bt-ububble'", """    h('div',{className:'hv-user-line'},
      h(PinButton,{actions,sessionId:row.sessionId ?? sessionId,role:'prompt',messageId:sessionEventMessageId(row.seq),text:fullText}),
      showBubble ? h('div', { className: 'bt-ububble'"""),
           ('fileNames) : null) : null,', 'fileNames) : null) : null),'))
    change(client / 'styles.js',
           ('.bt-head-search{flex:none;', """.hv-user-line{width:100%;display:flex;justify-content:flex-end;align-items:center;gap:4px}
@media (hover:hover){
  .bt-urow:not(:hover):not(:focus-within) .hv-user-line>.bt-tool[aria-pressed=false]{opacity:0}
}
.hv-pin-trigger{display:inline-flex}
.hv-pin-trigger .bt-head-search{width:auto;gap:4px;font-size:12px;font-variant-numeric:tabular-nums;padding:0 7px}
.bt-menu.hv-pin-menu{display:block;min-height:0;padding:6px;overflow-y:auto}
.hv-pin-menu .hv-later-head{padding:8px 10px;font-size:13px}
.hv-pin-menu .hv-later-head .bt-row-preview{margin-inline-start:auto}
.hv-pin-line{display:flex;align-items:center;gap:2px}
.hv-pin-line button:first-child{min-width:0;flex:1;padding:8px 10px}
.hv-pin-line .bt-row-body{display:grid;min-width:0;gap:2px}
.hv-pin-line .bt-row-title{font-size:13px;text-overflow:ellipsis;overflow:hidden;white-space:nowrap}
.hv-pin-line button[title]{width:30px;min-width:30px;justify-content:center;color:var(--bt-ink-2)}
.bt-head-search{flex:none;"""))
    with (client.parents[1] / 'test/sections.test.js').open('a') as out:
        out.write('\n' + (HERE / 'message-pins-host.check.js').read_text())
