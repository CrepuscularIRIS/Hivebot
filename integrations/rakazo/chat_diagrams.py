"""Integrate Rakazo Markdown behaviours without replacing DS-Bot's renderer."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(ui, change):
    shutil.copy(HERE / 'chat-diagrams.js', ui / 'chat-diagrams.js')
    with (ui / 'app.css').open('a') as css:
        css.write('\n' + (HERE / 'chat-diagrams.css').read_text())
    change(ui / 'primitives.js',
           ("import { ChatTable }", """import { ChatDiagram } from './chat-diagrams.js'
import { desktopPins } from '../../../ds-bot/src/client/sidebar-groups.mjs'
import { applyDirections, majorityDirection, isProseFence, isMermaidFence, closedFence } from '../../../ds-bot/src/client/upstream/markdown-flow.mjs'
import { ChatTable }"""),
           ('  return tree\n}', '  if (desktopPins()) applyDirections(tree)\n  return tree\n}'),
           ("? h('p', null, raw.trim())", "? h('p', desktopPins() ? {dir: majorityDirection(raw)} : null, raw.trim())"),
           ("    const wrapLabel = wrapped ?", """    const prose = desktopPins() && isProseFence(langLabel,codeText)
    const wrap = prose ? !wrapped : wrapped
    const wrapLabel = wrap ?"""),
           ("'data-wrap': wrapped ?", "'data-prose': prose ? '' : undefined, 'data-wrap': wrap ?"),
           ("'aria-pressed': wrapped,", "'aria-pressed': wrap,"),
           ("  if (langLabel === 'products'", """  if (desktopPins() && isMermaidFence(langLabel) && codeText.trim() &&
      (!tailState || closedFence(preNode,tailState.source))) {
    builtInBlock = h(ChatDiagram, {source:codeText.trimEnd(),key:codeText,writeClipboard},defaultBlock)
  } else if (langLabel === 'products'"""))
