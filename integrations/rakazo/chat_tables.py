"""Keep DS-Bot's sanitized Markdown tree, file chips, clipboard and modal stack."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(ui, change):
    shutil.copy(HERE / 'chat-tables.js', ui / 'chat-tables.js')
    with (ui / 'app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'chat-tables.css').read_text())
    change(ui / 'primitives.js',
           ("import { splitMarkdownBlocks }", """import { ChatTable } from './chat-tables.js'
import { splitMarkdownBlocks }"""),
           ("const elements = ({ labels,", """const InteractiveTable = props => h(ChatTable, { ...props, writeClipboard })
const elements = ({ labels,"""),
           ("table: ({ node: _node, children, ...props }) => h('div', { className: 'md-table-wrap', tabIndex: 0 }, h('table', props, children)),",
            "table: InteractiveTable,"))
