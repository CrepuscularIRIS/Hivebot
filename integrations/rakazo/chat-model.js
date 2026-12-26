import { createElement as h, useLayoutEffect, useRef, useSyncExternalStore } from 'react'
import { language, t } from './i18n.js'
import { SettingRow, Switch } from './ui/controls.js'
import { ModelMenu } from './model-menu.js'
import { normalizeComposerModelPicker } from './upstream/helper.mjs'
import { nextEffort, registerModelControl } from './model-controls.mjs'

const label = (en, zh) => language().startsWith('zh') ? zh : en
const key = 'hivebot.composerModelPicker'
const listeners = new Set()
function subscribe(notify) {
  listeners.add(notify)
  window.addEventListener('storage', notify)
  return () => {
    listeners.delete(notify)
    window.removeEventListener('storage', notify)
  }
}
function enabled() {
  try { return normalizeComposerModelPicker(localStorage.getItem(key)) }
  catch { return false }
}
export function ChatModelSetting({ actions, readOnly }) {
  const on = useSyncExternalStore(subscribe, enabled)
  const title = label('Model in message box', '在输入框显示模型')
  const hint = label('Changing models affects this Bot in all chats and resets its thinking level.',
    '更换模型会影响此 Bot 参与的所有聊天，并重置它的思考强度。')
  const onChange = value => {
    try { localStorage.setItem(key, value ? 'on' : 'off') }
    catch { return actions.notice(label('Could not save the display setting.', '无法保存显示设置。')) }
    for (const notify of listeners) notify()
  }
  return h(SettingRow, { label: title, hint, settingId: 'hive-model-picker' },
    h(Switch, { label: title, on, disabled: readOnly, onChange }))
}

export function ChatModel({ sessionId, bot, roster, actions, disabled }) {
  const visible = useSyncExternalStore(subscribe, enabled)
  const openRef = useRef()
  const stepsRef = useRef()
  const saving = useRef(false)
  const current = bot.model ?? bot.appliedModel
  const served = ref => roster.models?.find(model => model.ref === ref)
  const save = async patch => {
    if (disabled || saving.current) return false
    saving.current = true
    try {
      await actions.updateBot(bot.id, patch)
      return true
    } catch (error) {
      actions.reportError?.(error, 'update-bot')
      return false
    } finally { saving.current = false }
  }
  const onPick = ref => {
    if (disabled || saving.current) return
    const target = served(ref)
    if (!target || target.needsKey) {
      if (target?.needsKey) actions.notice(t('Needs an API key'))
      actions.openModels()
      return
    }
    if (ref !== bot.model) void save({ model: ref, effort: null })
  }
  const onPickEffort = effort => save({ effort: effort ?? null })
  useLayoutEffect(() => {
    if (!visible || disabled) return
    const handle = async action => {
      if (saving.current) return
      if (action === 'hive-model') return openRef.current?.()
      if (action !== 'hive-thinking' || !current || served(current)?.needsKey) return
      const { stops = [], defaultEffort } = stepsRef.current?.() ?? {}
      const effort = nextEffort(stops, bot.effort, defaultEffort)
      if (effort === undefined) return actions.notice(label('No other thinking levels.', '此模型没有其他思考强度。'))
      await onPickEffort(effort)
    }
    return registerModelControl(sessionId, handle)
  }, [sessionId, visible, disabled, current, bot.id, bot.effort, actions, roster.models])
  if (!visible) return null
  return h('div', { className: 'dsb-classic-controls hv-chat-model' },
    h(ModelMenu, { compact: true, keepForThinking: true, openRef, stepsRef, bot, roster, actions, disabled, onPick, onPickEffort }))
}
