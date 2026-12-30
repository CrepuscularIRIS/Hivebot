import {createElement as h, useEffect, useRef, useState} from 'react'
import {ArrowUpRightIcon, CopyIcon, CheckIcon} from '../../../ds-bot/src/client/icons.js'
import {language} from '../../../ds-bot/src/client/i18n.js'

export function PostCard({post, link, writeClipboard}) {
  const {href, host, id, user, label, title} = post
  const [status, setStatus] = useState('')
  const timer = useRef()
  const l = (en,zh) => language().startsWith('zh') ? zh : en
  const copyLabel = l('Copy link','复制链接')
  const openLabel = l('View on X','在 X 查看')
  useEffect(() => () => clearTimeout(timer.current), [])
  async function copy() {
    let ok = false
    try { ok = await writeClipboard(href) } catch { /* show failure in the card */ }
    setStatus(ok ? 'ok' : 'failed')
    clearTimeout(timer.current)
    timer.current = setTimeout(() => setStatus(''), 2200)
  }
  const message = status==='ok' ? l('Copied','已复制') : status ? l('Copy failed','复制失败') : ''
  return h('div', {className:'hv-post',dir:'ltr'},
    h('a', {className:'hv-post-link', href, ...link, title:title || href},
      h('span', {className:'hv-post-source'},
        h('span',{className:'hv-post-mark','aria-hidden':true},'𝕏'),
        h('span',{className:'hv-post-address'},
          h('bdi',null,user ? '@'+user : l('Post on X','X 帖子')),
          h('span',null,host+' · '+id))),
      label ? h('span',{className:'hv-post-caption',dir:'auto'},
        h('small',null,l('Link text','链接文字')),label) : null,
      h('span',{className:'hv-post-open'},openLabel,h(ArrowUpRightIcon,{size:16}))),
    h('button',{type:'button',className:'hv-post-copy','aria-label':copyLabel,title:copyLabel,onClick:copy},
      h(status==='ok'?CheckIcon:CopyIcon,{size:16}),
      h('span',{'aria-live':'polite'},message || copyLabel)))
}
