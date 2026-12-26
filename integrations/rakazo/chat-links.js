import { Fragment, createElement as h, useRef, useSyncExternalStore } from 'react'
import { language, t } from './i18n.js'
import { SettingRow, SwitchRow } from './ui/controls.js'
import { Dialog } from './ui/dialog.js'
import { decode, preferences } from './link-policy.mjs'
import * as policy from './upstream/chat-links.mjs'

const copy = (en, zh) => language().startsWith('zh') ? zh : en
const prefs = preferences(() => localStorage, policy)
const listeners = new Set()
function subscribe(fn) {
  listeners.add(fn)
  window.addEventListener('storage', fn)
  return () => {
    window.removeEventListener('storage', fn)
    listeners.delete(fn)
  }
}
function notify() {
  for (const fn of listeners) fn()
}
function save(edit, actions) {
  try { edit() }
  catch { actions.notice(copy('Could not save your link preferences.', '无法保存链接设置。')) }
  notify()
}

export function ChatLinkSettings({ actions, readOnly }) {
  const {direct, sites} = decode(useSyncExternalStore(subscribe, prefs.snapshot))
  return h(Fragment, null,
    h(SwitchRow, {
      label: copy('Open chat links without asking', '直接打开聊天链接'),
      hint: copy('Turn off to check the destination first, except for sites you trust on this device.',
        '关闭后，打开链接前会显示目标地址。在此设备上信任的站点除外。'),
      settingId: 'hive-direct-links', on: direct, disabled: readOnly,
      onChange: value => save(() => prefs.setDirect(value), actions),
    }),
    sites.length ? h(SettingRow, {
      label: copy('Trusted sites', '信任的站点'), stack: true, settingId: 'hive-link-sites',
      hint: copy('Includes subdomains. Remove a site to ask again when confirmation is on.',
        '包含子域名。移除站点后，启用确认时会再次询问。'),
    }, h('div', {className: 'hv-link-sites'}, sites.map(site => h('div', {key: site},
      h('bdi', {dir:'ltr'}, site), h('button', {
        type: 'button', disabled: readOnly, className: 'bt-soft bt-soft-sm',
        'aria-label': copy('Remove ', '移除 ') + site,
        onClick: () => save(() => prefs.remove(site), actions),
      }, copy('Remove', '移除')))))) : null)
}

// Keep the pending destination independent of a streaming row or table redraw.
let pending = null
const current = () => pending
function dismiss() {
  pending = null
  notify()
}

export function chatLinkBehavior(raw, preview) {
  const parts = policy.markdownLinkDisplayParts(raw)
  if (!parts) return {href: undefined}
  const url = parts.before + parts.host + parts.after
  function open() {
    if (preview) preview()
    else window.open(url, '_blank', 'noopener,noreferrer')
  }
  function activate(event) {
    if (event.button !== 0 && event.button !== 1) return
    event.preventDefault()
    if (!event.isTrusted || pending) return
    if (!prefs.confirm(url, location.origin)) return open()
    pending = {parts, url, open}
    notify()
  }
  return {href: url, target: '_blank', rel: 'noopener noreferrer', onClick: activate, onAuxClick: activate}
}

export function ChatLinkPrompt({ actions }) {
  const request = useSyncExternalStore(subscribe, current)
  const cancel = useRef(null)
  if (!request) return null
  const {url, parts} = request
  const site = policy.markdownLinkSite(url)
  const title = copy('Open external link?', '打开外部链接？')
  function accept(remember) {
    if (pending !== request) return
    dismiss()
    request.open()
    if (remember) save(() => prefs.trust(url), actions)
  }
  return h(Dialog, {
    portal: true, variant: 'modal', role: 'alertdialog', focusTrap: true,
    title, label: title, initialFocusRef: cancel, onClose: dismiss,
    width: 'min(448px, 94vw)', className: 'hv-link-prompt',
    dataAttrs: {'aria-describedby': 'hv-link-destination'},
    footer: h(Fragment, null,
      h('button', {type:'button', ref: cancel, className:'bt-soft', onClick:dismiss}, t('Cancel')),
      site && h('button', {type:'button', className:'bt-soft hv-link-always', onClick:() => accept(true)},
        copy('Always open ', '始终打开 ') + site),
      h('button', {type:'button', className:'bt-send', onClick:() => accept(false)}, copy('Open', '打开'))),
  }, h('p', {id:'hv-link-destination', dir:'ltr'},
    parts.before, h('strong', null, parts.host), parts.after))
}
