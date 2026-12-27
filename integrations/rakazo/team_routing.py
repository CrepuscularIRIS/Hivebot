"""Offer one native, opt-in project group without a second model service."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    client, host = src / 'client', src / 'host'
    for name in ('team-routing.mjs', 'team-routing.js'):
        shutil.copy(HERE / name, client)
    change(client / 'bot-models-page.js',
           ("import { BotAvatar }", "import { TeamRouting } from './team-routing.js'\nimport { BotAvatar }"),
           ("    offered && moving.length > 0 ?", """    globalThis.dsBotApp?.localDesk ? h(TeamRouting, { roster, actions }) : null,
    offered && moving.length > 0 ?"""))
    # Use the existing native create path. No five unsolicited model calls on setup.
    change(host / 'roster.js',
           ("[templateKey]: template, role = ''", "[templateKey]: template, hiveQuiet = false, role = ''"),
           ("template ? undefined : sendKickoff(bot, greeting)", "template || hiveQuiet ? undefined : sendKickoff(bot, greeting)"))
    change(host / 'channel.js',
           ("return ok(body.template===undefined?await rt.createBot(options)", """if (allowPins && !remote && !meta?.validatePageAsk && body.hiveQuiet === true && options.model)
            options.hiveQuiet = true
          return ok(body.template===undefined?await rt.createBot(options)"""),
           ("const room = await rt.createRoom({ members: Array.isArray(body.members)", """const notice = allowPins && !remote && !meta?.validatePageAsk && typeof body.hiveNotice === 'string'
            ? body.hiveNotice : undefined
          const room = await rt.createRoom({ notice, members: Array.isArray(body.members)"""))
