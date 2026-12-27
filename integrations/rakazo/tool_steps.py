"""Add an opt-in activity disclosure without replacing native DS-Bot cards."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    client, ui = src / 'client', src.parents[1] / 'app/ui/src'
    for name in ('tool-steps.js', 'tool-trace.mjs'):
        shutil.copy(HERE / name, client)
    with (ui / 'app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'tool-steps.css').read_text())
    change(client / 'settings.js',
           ('import { ChatLinkSettings }', """import { ToolStepSetting } from './tool-steps.js'
import { ChatLinkSettings }"""),
           ('      globalThis.dsBotApp?.localDesk ? h(ChatLinkSettings,', """      globalThis.dsBotApp?.localDesk ? h(ToolStepSetting, { actions, readOnly }) : null,
      globalThis.dsBotApp?.localDesk ? h(ChatLinkSettings,"""))
    facts = '  const turnFacts = useMemo(() => extractTurnFacts(log?.events, { roster, sessionId, classic }), [log?.events, roster, sessionId, classic])'
    change(ui / 'session-chat.js',
           (facts, ''),
           ("import { AgentActivityRow, Bubbles,", """import { ToolSteps, useToolSteps, withToolSteps } from '../../../ds-bot/src/client/tool-steps.js'
import { AgentActivityRow, Bubbles,"""),
           ('  const rowParts = useMemo(() => {', facts + """
  const showSteps = useToolSteps() && !classic && globalThis.dsBotApp?.localDesk
  const rowParts = useMemo(() => {"""),
           ('    const committed = coalesceBotComputerRows(parts.committed)',
            """    const committed = coalesceBotComputerRows(showSteps
      ? withToolSteps(parts.committed, turnFacts.openTurn, sessionId)
      : parts.committed)"""),
           ('  }, [log, roster, sessionId, classic])', '  }, [log, roster, sessionId, classic, showSteps, turnFacts.openTurn])'),
           ("        case 'tool': return h(SessionToolRow,", """        case 'tool-steps': return h(ToolSteps, { row, sessionId, lang, openSessionFile, useRoster: resolvedUseRoster })
        case 'tool': return h(SessionToolRow,"""))
