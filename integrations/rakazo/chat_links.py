"""Apply the Rakazo link preference only to DS-Bot desktop Markdown."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    ui = client.parents[2] / 'app/ui/src'
    for name in ('chat-links.js', 'link-policy.mjs'):
        shutil.copy(HERE / name, client)
    with (ui / 'app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'chat-links.css').read_text())
    change(client / 'settings.js',
           ("import { ChatModelSetting }", """import { ChatLinkSettings } from './chat-links.js'
import { ChatModelSetting }"""),
           ("      globalThis.dsBotApp?.localDesk ? h(ChatModelSetting,", """      globalThis.dsBotApp?.localDesk ? h(ChatLinkSettings, { actions, readOnly }) : null,
      globalThis.dsBotApp?.localDesk ? h(ChatModelSetting,"""))
    change(ui / 'app.js',
           ("import { triggerModelControl }", """import { ChatLinkPrompt } from '../../../ds-bot/src/client/chat-links.js'
import { triggerModelControl }"""),
           ("  drawerOpen ? h('div', { className: 'dsb-drawer-scrim'", """  globalThis.dsBotApp?.localDesk ? h(ChatLinkPrompt, { actions }) : null,
  drawerOpen ? h('div', { className: 'dsb-drawer-scrim'"""))
    change(ui / 'primitives.js',
           ("import { ChatDiagram }", """import { chatLinkBehavior } from '../../../ds-bot/src/client/chat-links.js'
import { ChatDiagram }"""),
           ("  const preview = openP ? localPreviewHref(href) : null", """  const preview = openP ? localPreviewHref(href) : null
  if (globalThis.dsBotApp?.localDesk) return chatLinkBehavior(href, preview && (() => openP(preview)))"""),
           ("    if (href.startsWith(MENTION_ORIGIN)", """    if (!href && globalThis.dsBotApp?.localDesk) return h('span', null, children)
    if (href.startsWith(MENTION_ORIGIN)"""))
