"""Use the same catalog, follow transport and child navigation as the desktop."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    for name in ('chat-helpers.js', 'helper-state.mjs'):
        shutil.copy(HERE / name, client)
    ui = client.parents[2] / 'app/ui/src'
    change(ui / 'chat-transcript.js',
           ("import { SubagentLineageBar }", """import { HelperShelf } from '../../../ds-bot/src/client/chat-helpers.js'
import { SubagentLineageBar }"""),
           ("          !subagentReadOnly ? h(PendingUserRows,", """          globalThis.dsBotApp?.localDesk && !isRoom && !isClassic && !viewingSubagent
            && !readOnly && dmMatches && rootSubagentCatalog?.length > 0
            ? h(HelperShelf, { key: viewedSessionId, parent: viewedSessionId, catalog: rootSubagentCatalog,
                feed, disconnected: feedDisconnected || dmChat.failed, onOpenSubagent }) : null,
          !subagentReadOnly ? h(PendingUserRows,"""))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, (HERE / 'chat-helpers.css').read_text() + anchor))
