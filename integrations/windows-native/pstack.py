"""Install the shared Pstack flow into the candidate only. Never patch an existing profile."""
from pathlib import Path
import os
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent/'windows/wish/dsbot'
ASSETS = ('catalog/pstack.json','catalog/poteto.json','team.mjs','models.json','methods.json','team.json')


def stage(app,node,change):
    host=app/'node_modules/ds-bot/src/host'
    if not host.resolve().is_relative_to(app.parent.resolve()):
        raise ValueError('Unexpected DS Bot source path')
    import board
    board.backend(host,change)
    import pages
    pages.backend(host,change)
    import desks
    desks.backend(host,change)
    import plugins
    plugins.backend(host,change)
    import subagents
    subagents.backend(host,change)
    # Room membership is lost once usageView folds the ledger by owner/hour.
    # Filter session slots first, reusing the host's live + prior segment rules.
    change(host/'usage.js',
           ('const inGroup = () => new Set(Object.values(state.rooms).flatMap(room => [',
            'const inGroup = (rooms = Object.values(state.rooms)) => new Set(rooms.flatMap(room => ['),
           ('async function usageView({ timeZone } = {}) {',
            'async function usageView({ timeZone, hiveRoomId } = {}) {'),
           ('    const groupSessions = inGroup()', '''    const scope = hiveRoomId === undefined ? null : rt.roomOf(hiveRoomId)
    if (hiveRoomId !== undefined && (!scope || scope.id !== hiveRoomId || scope.hiveArchive)) {
      throw Error('Group unavailable')
    }
    const groupSessions = scope ? inGroup([scope]) : inGroup()'''),
           ('    for (const group of book.groups()) {', '''    for (const group of book.groups()) {
      if (scope && (group.kind !== 'turn' || !group.session || !groupSessions.has(group.session))) continue'''),
           ('      now: hourOf(Date.now()),', '''      ...(scope ? { hiveRoomId: scope.id } : {}),
      now: hourOf(Date.now()),'''))
    change(host/'channel.js',
           ("        case 'usage':\n          await rt.load()",
            """        case 'usage':
          if (body.hiveRoomId !== undefined && (process.env.DS_BOT_APP !== '1' || remote || meta?.validatePageAsk ||
              typeof body.hiveRoomId !== 'string' || !body.hiveRoomId)) return fail('Group unavailable', 'bot/refused')
          await rt.load()"""),
           ('return ok(await rt.usageView({ timeZone:',
            'return ok(await rt.usageView({ hiveRoomId: body.hiveRoomId, timeZone:'))
    bridge=app/'hive'
    bridge.mkdir()
    for name in (*ASSETS,'enable-flow.mjs','pstack-flow.mjs','host.mjs'):
        dest=bridge/name
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(SHARED/name,dest)
    shutil.copyfile(SHARED.parent/'examples/cordis.patch.example.yml',bridge/'providers.yml')
    shutil.copyfile(HERE/'project.mjs',bridge/'project.mjs')
    shutil.copyfile(HERE/'models.cjs',bridge/'models.cjs')
    shutil.copyfile(HERE/'route-check.mjs',bridge/'route-check.mjs')
    shutil.copyfile(HERE.parent/'rakazo/wish/pstack-policy.mjs',host/'pstack-policy.mjs')
    # Shared installer expects an extracted Linux resources/app tree.
    change(bridge/'enable-flow.mjs',("join(process.env.DSBOT_APP, 'resources/app/node_modules/",
                                    "join(process.cwd(), 'node_modules/"))
    subprocess.run([node,bridge/'enable-flow.mjs'],cwd=app,check=True)
    change(bridge/'host.mjs',("""  const root = resolve(process.env.DSBOT_APP || join(homedir(), '.local/opt/dsbot-0.4.15'), 'resources')
  const app = join(root, 'app')""","""  const app = process.cwd()
  const root = process.env.DS_BOT_RUNTIME_DIR"""))
    change(host/'groups.js',("const noticeText = room.notice ?? ''",
        "const noticeText = projectNotice(rt, room, member, false)"))
    change(host/'memory.js',('const denied = writeDenied(scope, caller.bot.id)',
        'const denied = memoryGuard(rt, caller, scope) ?? writeDenied(scope, caller.bot.id)'))
    # The first idle review normally sees only six lines. A burst of
    # delegations can bury the first owner request before the first idle.
    # Widen only the managed group's already filtered log. Preserve the
    # cursor, blocked-through boundary, prompt budget and all redactions.
    change(host/'memory-review.js',
        ('log.length - REVIEW_FIRST_LINES, lastUser',
         'log.length - firstLines, lastUser'),
        ('    let start = since === undefined ? Math.max(0, Math.min(log.length - firstLines,',
         '''    const firstLines = since === undefined && reviewRule(rt, groupScope(room.id)) ? 120 : REVIEW_FIRST_LINES
    let start = since === undefined ? Math.max(0, Math.min(log.length - firstLines,'''),
        # Private reviews must not advertise a managed project as a destination.
        # Recheck in applyReview too: the roster can change during a model call.
        ('const writableRoomsOf = keeper => Object.values(rt.state.rooms).filter(room => room.members.includes(keeper.id)',
         'const writableRoomsOf = keeper => Object.values(rt.state.rooms).filter(room => !managed(room,rt.botOf) && room.members.includes(keeper.id)'),
        ('      reply = await reviewShot(keeper, reviewSystem(',
         '''      const projectRule = reviewRule(rt, home, true)
      reply = await reviewShot(keeper, reviewSystem('''),
        (' }), mask?.(request) ?? request, tag, signal, shotOptions)',
         ' }) + projectRule, mask?.(request) ?? request, tag, signal, shotOptions)'),
        ('async function applyReview({ keeper, name, home, numbered, changes, source, teamWrites, signal })',
         'async function applyReview({ keeper, name, home, numbered, changes, source, teamWrites, signal, evidenceFor })'),
        ('changes, source: batch.source(read), teamWrites, signal })',
         '''changes, source: batch.source(read), teamWrites, signal,
        evidenceFor(scope, change) {
          const evidence = reviewEvidence(rt, home, scope, keeper, read, change, !!projectRule)
          return { denied: evidence.denied, source: evidence.line && batch.source([evidence.line]) }
        } })'''),
        ('      const meta = { source, ...(scope.kind',
         '''      const evidence = evidenceFor(scope, change)
      const meta = { source: evidence.source ?? source, ...(scope.kind'''),
        ('      const leftOut =', '      const leftOut = evidence.denied !== undefined ? evidence.denied :'))

    for name,hook in [('groups','projectNotice'),('memory','memoryGuard'),('memory-review','reviewRule,reviewEvidence,managed')]:
        file=host/(name+'.js')
        file.write_text("import {"+hook+"} from './pstack-policy.mjs'\n"+file.read_text('utf8'),encoding='utf8')
    # Only the private seeding process suppresses worker greetings. Hold the main greeting.
    change(host/'roster.js',
           ('if (modelRef === undefined) {\n        bot.kickoff = greeting',
            "if (modelRef === undefined || process.env.HIVE_PROVISION === '1') {\n        if (main || process.env.HIVE_PROVISION !== '1') bot.kickoff = greeting"),
           ('async function releaseKickoff(bot) {',
            "async function releaseKickoff(bot) {\n    if (process.env.HIVE_PROVISION === '1') return false"))


def provision(app,home,node,runtime,env):
    home.mkdir()
    for name in ('shell','workspace','data'):
        (home/name).mkdir()
    env=dict(env,HOME=str(home),USERPROFILE=str(home),DS_BOT_RUNTIME_DIR=str(runtime),
             HIVE_PROVISION='1',DS_BOT_APP='1',DS_BOT_APP_VERSION='0.4.15',
             DS_BOT_APP_USER_DATA=str(home/'shell'),DS_BOT_UI_DIR=str(app/'ui/dist'),
             DS_BOT_HOME=str(home/'data'), DS_BOT_WORKSPACE=str(home/'workspace'),
             DS_BOT_TELEMETRY_DISABLED='1',DSH_TELEMETRY_DISABLED='1')
    for name in ("DS","KIMI","GLM","M4"):
        env["TEAM_"+name+"_API_KEY"]="offline-provision-only"
    env["TEAM_DS_API_KEY_2"]="offline-provision-only"
    subprocess.run([node,app/'hive/project.mjs'],env=env,cwd=app,check=True,timeout=120)
