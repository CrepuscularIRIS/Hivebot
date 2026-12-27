"""Enable charts and shopping in completed assistant bubbles with native code fallback."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    for file in ('chat-charts.js', 'chat-products.js'):
        shutil.copy(HERE / file, client)
    ui = client.parents[2] / 'app/ui/src'
    change(ui / 'composer-area.js',
           ("import { useRoutineChips }", """import { useProductDraft } from '../../../ds-bot/src/client/chat-products.js'
import { useRoutineChips }"""),
           ("  const baseMenuItems = useMemo(", """  useProductDraft(isTeamChat && !disabled && !chips.active && !reconnecting ? sessionId : null,
    textRef,inputActions,field)
  const baseMenuItems = useMemo("""))
    change(client / 'header.js',
           ("import { MessagePins }", """import { CartButton } from './chat-products.js'
import { MessagePins }"""),
           ("    !away ? h(MessagePins,", """    !away && !roster.readOnly && globalThis.dsBotApp?.localDesk ? h(CartButton,{key:'cart:'+sessionId,roster,sessionId}) : null,
    !away ? h(MessagePins,"""))
    change(client / 'cells.js',
           ("import { useSpeech }", """import { ProductContext, productScope } from './chat-products.js'
import { ChatCharts } from './chat-charts.js'
import { useSpeech }"""),
           ("        control ? h('div', { className: 'bt-fold-body' }, area) : area,",
            """        h(ChatCharts.Provider,{value:!live && !folded},
          h(ProductContext.Provider,{value:!live && !folded && !roster.readOnly && shown.includes('products')
            ? productScope(roster,imageSessionId,pinId) : null},
          control ? h('div', { className: 'bt-fold-body' }, area) : area)),"""))
    change(client.parents[2] / 'app/ui/src/primitives.js',
           ("import { MarkdownFenceOutlet }", """import { ProductBlock } from '../../../ds-bot/src/client/chat-products.js'
import { ChatChart } from '../../../ds-bot/src/client/chat-charts.js'
import { MarkdownFenceOutlet }"""),
           ("  if (isDeepViewHtmlFence) {", """  if (langLabel === 'products' && !streaming && globalThis.dsBotApp?.localDesk) {
    builtInBlock = h(ProductBlock, { code: codeText, startLine, key: codeText }, defaultBlock)
  } else if (langLabel === 'chart' && !streaming && globalThis.dsBotApp?.localDesk) {
    builtInBlock = h(ChatChart, { code: codeText, key: codeText }, defaultBlock)
  } else if (isDeepViewHtmlFence) {"""))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, (HERE / 'chat-charts.css').read_text() + (HERE / 'chat-products.css').read_text() + anchor))
