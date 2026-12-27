import { createElement as h, useEffect, useRef, useState } from 'react'
import { t, language } from './i18n.js'
import { Collapse } from './ui/popover.js'
import { botProfilePatch, BOT_DESCRIPTION_MAX_LENGTH, instructionUpdateDiff, BOT_INSTRUCTIONS_MAX_LENGTH as limit } from './upstream/helper.mjs'

const l = (en, zh) => language().startsWith('zh') ? zh : en

export function ProfileDescription({ bot, save, readOnly, Row, InlineText }) {
  const value = bot.description ?? ''
  const label = l('Description', '简介')
  return h(Row, { label, stack: true }, h(InlineText, {
    label, value, multiline: true, disabled: readOnly, maxLength: BOT_DESCRIPTION_MAX_LENGTH,
    placeholder: l('Shown in Bot details. Separate from instructions.', '显示在详情中，与指令分开保存。'),
    onSave: next => {
      const patch = botProfilePatch(value, next)
      if (patch.description !== undefined) return save(patch)
    },
  }))
}

function reason(key) {
  return ({
    edit: l('Edited', '编辑'), agent: l('Bot edit', '机器人编辑'),
    restore: l('Restored', '恢复'), undo: l('Undo', '撤销'),
  })[key] ?? ''
}

export function InstructionEditor({ bot, actions }) {
  const [base, setBase] = useState(null)
  const [draft, setDraft] = useState(null)
  const [preview, setPreview] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [conflict, setConflict] = useState(false)
  const [undo, setUndo] = useState(null)
  const lock = useRef(false)
  const cancel = useRef(false)
  const dirty = draft !== null && draft !== base?.instructions
  const versions = base?.versions ?? []
  const index = versions.findIndex(item => item.id === preview)
  const version = versions[index]
  const head = versions[0]?.id ?? null
  const tooLong = base?.instructions.length > limit
  const blocked = busy || conflict || !base || tooLong

  async function change(action, versionId) {
    if (lock.current || (action !== 'read' && blocked)) return
    lock.current = true
    setBusy(true)
    try {
      const value = await actions.botInstructions({
        id: bot.id, action, versionId, head, expected: base?.instructions,
        ...(action === 'edit' ? { instructions: draft } : {}),
      })
      setBase(value)
      setDraft(null)
      setPreview(null)
      setConflict(false)
      setError('')
      setUndo(action === 'restore' ? value.versions[0]?.id : null)
    } catch (e) {
      if (e.code === 'bot/instruction-conflict') setConflict(true)
      else setError(l('Could not load or save instructions. Try again.', '未能读取或保存指令，请重试。'))
    } finally {
      setBusy(false)
      lock.current = false
    }
  }

  useEffect(() => {
    if (lock.current) return
    if (dirty) setConflict(true)
    else void change('read')
  }, [bot.instructions])

  function discard() {
    setDraft(null)
    setError('')
  }
  const button = (text, onClick, disabled, primary = false) =>
    h('button', { type: 'button', className: primary ? 'bt-send bt-soft-sm' : 'bt-soft bt-soft-sm',
      disabled: busy || disabled, onClick }, text)

  return h('div', { className: 'hv-instructions', 'aria-busy': busy },
    h('textarea', {
      className: 'bt-bs-input bt-bs-area', 'aria-label': t('Instructions'),
      value: draft ?? base?.instructions ?? bot.instructions ?? '',
      disabled: !base || busy, readOnly: tooLong,
      placeholder: t('What this Bot is responsible for…'), maxLength: limit, spellCheck: false,
      onChange: event => { setDraft(event.target.value); setPreview(null); setUndo(null) },
      onKeyDown: event => {
        if (event.key !== 'Escape' || event.nativeEvent.isComposing || event.keyCode === 229) return
        event.preventDefault()
        event.stopPropagation()
        cancel.current = true
        event.currentTarget.blur()
        discard()
      },
      onBlur: event => {
        if (cancel.current) { cancel.current = false; return }
        if (event.currentTarget.parentElement?.contains(event.relatedTarget)) return
        if (dirty && !blocked) void change('edit')
      },
    }),
    tooLong && h('div', { role: 'alert' }, l('Over 20,000 characters. This version is read-only.', '超过两万字，此版本只读。')),
    conflict && h('div', { role: 'alert' }, l('Instructions changed elsewhere. Copy your draft before reloading.',
      '指令已在别处修改。重新加载前请复制要保留的草稿。')),
    error && h('div', { role: 'alert' }, error),
    h('div', { className: 'hv-instruction-row' },
      versions.length > 0 && !dirty && !conflict && button(
        version ? l('Close history', '收起历史') : l('Instruction history', '指令历史'),
        () => setPreview(version ? null : head), false),
      undo && head === undo && !dirty && !conflict && button(l('Undo restore', '撤销恢复'), () => change('undo', undo), blocked),
      (conflict || error) && button(l('Reload', '重新加载'), () => change('read'), false),
      dirty && !conflict && button(t('Cancel'), discard, false),
      dirty && !conflict && button(t('Save'), () => change('edit'), blocked, true)),
    h(Collapse, { open: Boolean(version) },
      version && h('div', { className: 'hv-instruction-panel' },
        h('div', { className: 'hv-instruction-row' },
          h('span', { className: 'bt-set-hint' }, (index + 1) + ' / ' + versions.length + ' · ',
            new Date(version.createdAt).toLocaleString(language()), ' · ', reason(version.reason)),
          button(l('Newer', '较新'), () => setPreview(versions[index - 1].id), index === 0),
          button(l('Older', '较早'), () => setPreview(versions[index + 1].id), index + 1 === versions.length)),
        h('pre', { tabIndex: 0, 'aria-label': l('Changes on restore', '恢复差异') },
          instructionUpdateDiff(base.instructions, version.instructions)),
        h('details', { key: version.id },
          h('summary', null, l('Full saved instructions', '完整历史指令')),
          h('pre', { tabIndex: 0 }, version.instructions || l('(empty)', '（空）'))),
        h('div', { className: 'hv-instruction-row' },
          h('span', { className: 'bt-set-hint' }, l('− Current   + Restored', '− 当前   + 恢复后')),
          button(l('Restore', '恢复'), () => change('restore', version.id), blocked || version.instructions === base.instructions, true)))))
}
