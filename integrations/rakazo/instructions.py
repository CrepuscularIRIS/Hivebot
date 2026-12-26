"""Use the native DS-Bot store and profile update hook in the desktop build."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    host = client.parent / 'host'
    shutil.copy(HERE / 'instruction-history.mjs', host)
    shutil.copy(HERE / 'instruction-editor.js', client)
    change(host / 'store.js',
           ('const state = { version: 1, mainBotIds:', 'const state = { version: 1, hiveInstructions: {}, mainBotIds:'))
    roster = host / 'roster.js'
    src = roster.read_text()
    start = src.index('    const notes = []', src.index('async function updateBot('))
    end = src.index('    // A workspace-only model', start)
    note = src[start:end]
    change(roster,
           ('import { foregroundAddress,', """import { recordInstructions, instructionService } from './instruction-history.mjs'
import { foregroundAddress,"""),
           (note, """    sendProfileNote(bot, roleBefore, instructionsBefore, actorId, fromSessionId)
"""),
           ('  async function updateBot(id, patch,', """  function sendProfileNote(bot, roleBefore, instructionsBefore, actorId, fromSessionId) {
""" + note + """  }
  rt.reviseInstructions = instructionService(rt, liveBot, async (bot, prev) => {
    sendProfileNote(bot, prev.role, prev.instructions)
    await notifyBotUpdate(bot, prev)
  })
  async function updateBot(id, patch,"""),
           ("    if (patch.permission !== undefined && actorId !== undefined) throw new Error('Only the user can change approval and sandbox settings')", """    if (patch.description !== undefined && (actorId !== undefined || typeof patch.description !== 'string' || patch.description.length > 4000))
      throw new Error('Invalid Bot description')
    if (patch.permission !== undefined && actorId !== undefined) throw new Error('Only the user can change approval and sandbox settings')"""),
           ('    if (patch.instructions !== undefined) bot.instructions = String(patch.instructions).trim()', """    if (patch.description !== undefined) bot.description = patch.description.trim()
    if (patch.instructions !== undefined) {
      const nextInstructions = String(patch.instructions).trim()
      recordInstructions(state, bot, nextInstructions, actorId === undefined ? 'edit' : 'agent')
      bot.instructions = nextInstructions
    }"""),
           ('      delete state.bots[id]\n      state.mainBotIds', '      delete state.bots[id]\n      delete state.hiveInstructions?.[id]\n      state.mainBotIds'),
           ('        delete state.bots[id]\n        rt.forgetBotRequests', '        delete state.bots[id]\n        delete state.hiveInstructions?.[id]\n        rt.forgetBotRequests'))
    change(host / 'channel.js',
           ("  'create-bot', 'update-bot',", "  'create-bot', 'bot-instructions', 'update-bot',"),
           ("        case 'update-bot':", """        case 'bot-instructions':
          if (!allowPins || remote || meta?.validatePageAsk) return fail('Desktop only', 'bot/refused')
          await rt.load()
          try { return ok(await rt.reviseInstructions(body)) }
          catch (error) {
            if (error?.code === 'bot/instruction-conflict') return fail(error.message, error.code)
            throw error
          }
        case 'update-bot':
          if (body.description !== undefined && (!allowPins || remote || meta?.validatePageAsk))
            return fail('Desktop only', 'bot/refused')"""))
    change(client / 'team-core/actions.js',
           ("    updateBot: (id, patch) =>", """    botInstructions: request => request.action === 'read'
      ? call('bot-instructions', request) : after(call('bot-instructions', request)),
    updateBot: (id, patch) =>"""))
    change(client / 'bot-settings.js',
           ("import { paintCss }", """import { InstructionEditor, ProfileDescription } from './instruction-editor.js'
import { paintCss }"""),
           ("onSave: role => save({ role }) }))),", """onSave: role => save({ role }) })),
      globalThis.dsBotApp?.localDesk ? h(ProfileDescription, { key: bot.id, bot, save, readOnly, Row, InlineText }) : null),"""),
           ("        h(InlineText, { label: t('Instructions'),", """        globalThis.dsBotApp?.localDesk && actions.botInstructions && !readOnly
          ? h(InstructionEditor, { key: bot.id, bot, actions })
          : h(InlineText, { label: t('Instructions'),"""))
    change(client / 'details-drawer.js',
           ("        h(RunStats, { key: 'stats', bot, part, running, actions }),", """        h(RunStats, { key: 'stats', bot, part, running, actions }),
        globalThis.dsBotApp?.localDesk && bot.description
          ? h('div', { key: 'description', className: 'bt-note hv-profile-description' }, bot.description) : null,"""))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, (HERE / 'instruction-editor.css').read_text() + anchor))
