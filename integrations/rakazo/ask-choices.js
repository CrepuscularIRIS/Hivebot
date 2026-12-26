import { useLayoutEffect, useRef, useState } from 'react'
import { language, t } from './i18n.js'
import { askSelection, toggleAskChoice } from './upstream/ask-choices.mjs'

// Never use the translated label as a machine value. A bot can give one of
// its own options the same title as the built-in free-text row.
const otherChoice = Symbol('other')

export function useAskChoices({ options, multi, allowOther, initialOwn, own, setOwn, onOwnChange, busy }) {
  const [editing, setEditing] = useState(Boolean(initialOwn))
  const [picked, setPicked] = useState([])
  const input = useRef(null)
  const opener = useRef(null)
  const focusOther = useRef(false)
  const other = allowOther && editing
  const custom = allowOther && !other ? '' : own.trim()
  const selection = askSelection(picked, other ? own : custom || undefined)
  useLayoutEffect(() => {
    if (!focusOther.current) return
    focusOther.current = false
    if (other) input.current?.focus()
    else opener.current?.focus()
  }, [other])

  function cancelOther() {
    if (busy) return
    setEditing(false)
    setOwn('')
    onOwnChange?.('')
    focusOther.current = true
  }

  function pick(value) {
    if (value === otherChoice) {
      // Unchecking hides a draft and excludes it from submission. Esc clears it.
      focusOther.current = true
      setEditing(!editing)
      return true
    }
    if (!multi) return false
    setPicked(current => toggleAskChoice(current, value))
    return true
  }

  const showOther = allowOther && (multi || !other)
  const label = !showOther ? '' : language().startsWith('zh') ? '其他答案'
    : language().startsWith('en') ? 'Something else' : t('Other')
  return {
    pick, selection,
    options: showOther ? [...options, { label, value: otherChoice, key:'other', otherRef:opener }] : options,
    picked: other && multi ? [...picked, otherChoice] : picked,
    showInput: !allowOther || other,
    inputProps: {
      ref: input,
      onCancel: other ? cancelOther : undefined,
      onBlur: other && !multi ? () => { if (!custom && !busy) setEditing(false) } : undefined,
    },
  }
}
