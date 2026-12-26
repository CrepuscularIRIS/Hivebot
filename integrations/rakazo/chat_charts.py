"""Enable charts in completed assistant bubbles only, retaining the DS code block."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    shutil.copy(HERE / 'chat-charts.js', client)
    change(client / 'cells.js',
           ("import { useSpeech }", """import { ChatCharts } from './chat-charts.js'
import { useSpeech }"""),
           ("        control ? h('div', { className: 'bt-fold-body' }, area) : area,",
            """        h(ChatCharts.Provider,{value:!live && !folded},
          control ? h('div', { className: 'bt-fold-body' }, area) : area),"""))
    change(client.parents[2] / 'app/ui/src/primitives.js',
           ("import { MarkdownFenceOutlet }", """import { ChatChart } from '../../../ds-bot/src/client/chat-charts.js'
import { MarkdownFenceOutlet }"""),
           ("  if (isDeepViewHtmlFence) {", """  if (langLabel === 'chart' && !streaming && globalThis.dsBotApp?.localDesk) {
    builtInBlock = h(ChatChart, { code: codeText, key: codeText }, defaultBlock)
  } else if (isDeepViewHtmlFence) {"""))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, (HERE / 'chat-charts.css').read_text() + anchor))
