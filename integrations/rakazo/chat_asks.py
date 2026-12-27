"""Bind question and form actions to the card seen by the reader."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(src, change):
    host, client = src / 'host', src / 'client'
    shutil.copy(HERE / 'ask-policy.mjs', host)
    shutil.copy(HERE / 'ask-choices.js', client)
    channel = host / 'channel.js'
    change(channel,
           ("import { handoffReply,", """import { matchesCard, validChoice } from './ask-policy.mjs'
import { handoffReply,"""),
           ("    const reply = questionReply(question, answer)", """    if (!validChoice(question, answer)) throw Object.assign(new Error('Nothing to send'), { code: 'bot/invalid' })
    const reply = questionReply(question, answer)"""))
    for kind in ('question', 'view'):
        name = kind.capitalize()
        # Check after loading, before any mutation or await. Standalone DS-Bot
        # tests and servers retain their legacy protocol without DS_BOT_APP.
        case = f"        case 'dismiss-{kind}':\n          await rt.load()"
        change(channel, (case, case + f"""
          if ((process.env.DS_BOT_APP === '1' || body.{kind}Id !== undefined) &&
              (typeof body.sessionId !== 'string' || !matchesCard(rt.own(state.{kind}s, body.sessionId), body.{kind}Id)))
            return fail('This {kind} is no longer open', 'bot/stale')"""))
        old = 'sessionId' if kind == 'question' else 'sessionId: partFor(sessionId)'
        change(client / 'team-core/actions.js',
               (f"dismiss{name}: sessionId => after(call('dismiss-{kind}', {{ {old} }}))",
                f"dismiss{name}: (sessionId, {kind}Id) => after(call('dismiss-{kind}', {{ sessionId: partFor(sessionId), {kind}Id }}))"))
    change(client / 'widget-cell.js',
           ('actions.dismissView(sessionId)', 'actions.dismissView(sessionId, view.id)'))
    change(client / 'ui/deep-view-blocks.js',
           ("      key: option.key ??", "      ref: typeof val === 'symbol' ? option.otherRef : undefined,\n      key: option.key ??"),
           ("        placeholder: ownAnswer.placeholder", """        onBlur: ownAnswer.onBlur,
        placeholder: ownAnswer.placeholder"""),
           ("          if (event.key !== 'Enter' || event.shiftKey || isImeComposing(event)) return\n          const enterToSend = ownAnswer.enterToSend", """          if (event.key === 'Escape' && ownAnswer.onCancel && !isImeComposing(event)) {
            event.preventDefault()
            event.stopPropagation()
            ownAnswer.onCancel()
            return
          }
          if (event.key !== 'Enter' || event.shiftKey || isImeComposing(event)) return
          const enterToSend = ownAnswer.enterToSend"""))
    change(client / 'questions.js',
           ('actions.dismissQuestion(sessionId)', 'actions.dismissQuestion(sessionId, question.id)'),
           ("import { t } from './i18n.js'", """import { t } from './i18n.js'
import { useAskChoices } from './ask-choices.js'"""),
           ("  const [picked, setPicked] = useState([])\n", ""),
           ("    ...selected.map(label => ({ label, at: options.findIndex(option => option.label === label) })),",
            "    ...selected.map(label => ({ label, at: options.findIndex(option => option.label === label) })).sort((a, b) => a.at - b.at),"),
           ("  ownAnswer = false,", """  allowOther = false,
  ownAnswer = false,"""),
           ("      ownAnswer: question.allowCustom === true,", """      allowOther: Boolean(globalThis.dsBotApp?.localDesk && question.allowCustom),
      ownAnswer: question.allowCustom === true,"""),
           ("""  const custom = own.trim()
  const canSubmit = multi ? picked.length > 0 || custom !== '' : custom !== ''""", """  const choices = useAskChoices({ options, multi, allowOther, initialOwn, own, setOwn, onOwnChange, busy })
  const { selection } = choices
  const canSubmit = Boolean(selection)"""),
           ("""    if (multi) {
      setPicked(current => current.includes(label) ? current.filter(item => item !== label) : [...current, label])
      return
    }""", "    if (choices.pick(label)) return"),
           ("    onAnswer({ selected: multi ? picked : [], ...(custom ? { custom } : {}) })",
            "    onAnswer({ selected: selection.selectedIds, ...(selection.otherAnswer ? { custom: selection.otherAnswer } : {}) })"),
           ("  if (!inlineOwn && multi) {", "  if (multi && (!inlineOwn || allowOther)) {"),
           ("    !inlineOwn && multi ? h('div',", "    (!inlineOwn || allowOther) && multi ? h('div',"),
           ("""  h(DeepViewOptions, {
    options,
    multi,
    picked,""", """  h(DeepViewOptions, {
    options: choices.options,
    multi,
    picked: choices.picked,"""),
           ("""    ownAnswer: ownAnswer
      ? {
          value: own,""", """    ownAnswer: ownAnswer && choices.showInput
      ? {
          ...choices.inputProps,
          value: own,"""))
