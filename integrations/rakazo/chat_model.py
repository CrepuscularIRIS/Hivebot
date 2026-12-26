"""Expose the native Bot model menu in desktop direct messages."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    ui = client.parents[2] / 'app/ui/src'
    for name in ('chat-model.js', 'model-controls.mjs'):
        shutil.copy(HERE / name, client)
    change(client / 'settings.js',
           ("import { Choice, Segmented, SelectMenu,", """import { ChatModelSetting } from './chat-model.js'
import { Choice, Segmented, SelectMenu,"""),
           ("      h(SetRow, { label: t('Enter sends message'),", """      globalThis.dsBotApp?.localDesk ? h(ChatModelSetting, { actions, readOnly }) : null,
      h(SetRow, { label: t('Enter sends message'),"""))
    change(ui / 'composer-area.js',
           ("import { ClassicControls, ContextMeter }", """import { ChatModel } from '../../../ds-bot/src/client/chat-model.js'
import { ClassicControls, ContextMeter }"""),
           ("    !isAgentChat && isBotDm ? h(ContextMeter, {", """    globalThis.dsBotApp?.localDesk && !isAgentChat && isBotDm && !isSubagent ? h(ChatModel, {
      key: sessionId, sessionId, bot: roster.byId[sessionId], roster, actions,
      disabled: reconnecting || !!roster.readOnly || running,
    }) : null,
    !isAgentChat && isBotDm ? h(ContextMeter, {"""))
    change(client / 'model-menu.js',
           ('portalRef, openRef, allowEngineSwitch = false, onStageEngineSwitch }) {',
            'portalRef, openRef, keepForThinking = false, stepsRef, allowEngineSwitch = false, onStageEngineSwitch }) {'),
           ("  const hasModels = picker.models.length > 0\n  useEffect(() => {\n    if (!openRef) return undefined", """  const hasModels = picker.models.length > 0
  useLayoutEffect(() => {
    if (!stepsRef) return
    stepsRef.current = () => ({ stops: effortStops(picker.reasoning), defaultEffort: picker.reasoning?.defaultEffort })
    return () => { stepsRef.current = undefined }
  }, [stepsRef, picker.reasoning])
  useEffect(() => {
    if (!openRef) return undefined"""),
           ("""  const pick = (ref, meta) => {
    close()
    if (disabled) return""", """  const pick = (ref, meta) => {
    const target = keepForThinking && servedOf(roster, ref)
    if (!target?.reasoning?.efforts?.length || target.needsKey || disabled) close()
    if (disabled) return"""),
           ('hasEfforts ? h(EffortBar, { reasoning: picker.reasoning,',
            'hasEfforts ? h(EffortBar, { key: keepForThinking ? picker.current : undefined, reasoning: picker.reasoning,'))
    change(client / 'shortcuts-model.js',
           ("  { id: 'focus-composer',", """  ...(globalThis.dsBotApp?.localDesk ? [
    { id: 'hive-model', group: 'conversation', hosts: DESKTOP_ONLY, label: 'Choose chat model', defaultBinding: null },
    { id: 'hive-thinking', group: 'conversation', hosts: DESKTOP_ONLY, label: 'Cycle thinking level', defaultBinding: null },
  ] : []),
  { id: 'focus-composer',"""))
    change(ui / 'app.js',
           ("import { maskOf }", """import { triggerModelControl } from '../../../ds-bot/src/client/model-controls.mjs'
import { maskOf }"""),
           ("    if (hit === 'focus-composer') {", """    if (hit === 'hive-model' || hit === 'hive-thinking') {
      triggerModelControl(shownId, hit)
      return
    }
    if (hit === 'focus-composer') {"""))
    anchor = '.hv-clip{width:448px'
    change(client / 'styles.js', (anchor, """
.dsb-composer-trailing .hv-chat-model{flex:0 1 auto;min-width:0;margin:0;max-width:min(21vw,210px)}
.hv-chat-model.dsb-classic-controls .bt-model-trigger-compact{min-width:0;max-width:100%}
@media(max-width:920px){.hv-chat-model .bt-model-compact-effort{display:none}}
""" + anchor))
