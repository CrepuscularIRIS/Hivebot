import { createElement as h, useEffect, useRef, useState } from 'react'
import { ChevronRightIcon, CloseIcon } from './icons.js'
import { language } from './i18n.js'
import { readSeenRunErrorIds, rememberSeenRunErrorId, runErrorOffersRetry } from './upstream/run-retry.mjs'

const seenAtLoad = readSeenRunErrorIds()
const dismissed = new Set()
const zh = () => language().startsWith('zh')
const modelFix = new Set(['UNKNOWN_MODEL', 'MODEL_UNSUPPORTED', 'UNSUPPORTED_CONTENT',
  'UNSUPPORTED_REASONING_EFFORT', 'INVALID_CONFIG', 'UNSUPPORTED_OPTION', 'NO_ADAPTER'])

export function retryAllowed(scope, code, model) {
  if (!scope) return !globalThis.dsBotApp?.localDesk
  if (!scope.retryable || scope.superseded || scope.receipt) return false
  return runErrorOffersRetry(modelFix.has(code) && scope.model === model ? { recovery:'model' } : {})
}

// DS-Bot's own proxy bridge can return 502 before any provider is reached.
export function gatewayFailure(code, status) {
  // A gateway may send an OpenAI invalid_request_error body with a 5xx status.
  // Preserve DSH's retry decision, but don't attribute this to the user's input.
  if (code !== 'SERVER' && code !== 'INVALID_REQUEST') return null
  if (status === 504) return zh() ? '等待模型网关响应超时（504）。' : 'The model gateway timed out (504).'
  if (status !== 502) return null
  return zh() ? `模型请求未通过网关（${status}）。` : `Model request failed at the gateway (${status}).`
}

export function connectionHint(code, status) {
  if (code !== 'TRANSPORT' && code !== 'TIMEOUT' && !gatewayFailure(code, status)) return null
  return h('div', {className:'bt-fail-hint'}, zh()
    ? '请检查网络和模型网关，连接恢复后点「重试」。'
    : 'Check your network and model gateway. Retry when the connection is back.')
}

// Use DS-Bot's inline failure row, not a second floating message. Only remember
// an error after the user can actually see it, including when a sheet closes.
export function useFailureNotice(scope, current) {
  const id = current ? scope?.id : undefined
  const ref = useRef(null)
  const [override, change] = useState(null)
  const compact = id && (override?.id === id ? override.closed : dismissed.has(id) || seenAtLoad.has(id))
  useEffect(() => {
    const node = ref.current
    if (!node || !id || compact) return
    let observer, mutations, frame, finished = false
    const cleanup = () => {
      observer?.disconnect()
      mutations?.disconnect()
      cancelAnimationFrame(frame)
      document.removeEventListener('visibilitychange', check)
      document.removeEventListener('transitionend', check)
    }
    function check() {
      cancelAnimationFrame(frame)
      frame = requestAnimationFrame(() => {
        if (finished || document.visibilityState !== 'visible') return
        const rect = node.getBoundingClientRect()
        const x = (Math.max(0,rect.left) + Math.min(innerWidth,rect.right))/2
        const y = (Math.max(0,rect.top) + Math.min(innerHeight,rect.bottom))/2
        if (!rect.width || !rect.height || rect.bottom <= 0 || rect.top >= innerHeight ||
            rect.right <= 0 || rect.left >= innerWidth) return
        if (!node.contains(document.elementFromPoint(x,y))) {
          mutations ??= new MutationObserver(check)
          mutations.observe(document.body,{childList:true,attributes:true,subtree:true})
          return
        }
        finished = true
        rememberSeenRunErrorId(id)
        cleanup()
      })
    }
    document.addEventListener('visibilitychange', check)
    document.addEventListener('transitionend', check)
    observer = new IntersectionObserver(entries => {
      if (entries.at(-1)?.isIntersecting) check()
      else mutations?.disconnect()
    })
    observer.observe(node)
    return cleanup
  },[id,compact])
  function close() {
    rememberSeenRunErrorId(id)
    dismissed.add(id)
    if (dismissed.size > 100) dismissed.delete(dismissed.values().next().value)
    change({id,closed:true})
    requestAnimationFrame(() => document.querySelector('.dsb-composer textarea')?.focus({ preventScroll:true }))
  }
  function expand() {
    dismissed.delete(id)
    change({id,closed:false})
  }
  return {
    ref, compact,
    dismiss: id ? h('button',{type:'button',className:'bt-icon-btn bt-run-dismiss',
      'aria-label':zh()?'收起错误提示':'Dismiss error',onClick:close},h(CloseIcon)) : null,
    expand: text => h('button',{type:'button',className:'bt-soft bt-soft-sm bt-run-expand',
      'aria-expanded':false,onClick:expand},h(ChevronRightIcon),text),
    hint: id && !scope.retryable ? h('div',{className:'bt-fail-hint'},zh()
      ? '请先核对已有结果。需要继续时，请发送新的指令。'
      : 'Check the work already done. Send a new instruction to continue.') : null,
  }
}
