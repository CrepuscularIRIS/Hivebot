import {createElement as h, useEffect, useRef, useState} from 'react'
import {ArrowUpRightIcon, CopyIcon, CheckIcon, FileIcon, CodeIcon, GlobeIcon} from '../../../ds-bot/src/client/icons.js'
import {language} from '../../../ds-bot/src/client/i18n.js'

const l = (en,zh) => language().startsWith('zh') ? zh : en
const kinds = {
  pull:['Pull request','拉取请求'], issues:['Issue','议题'], run:['Actions','工作流'],
  commit:['Commit','提交'], file:['Code','代码'], doc:['Document','文档'],
  paper:['Paper','论文'], design:['Design','设计'], x:['Post','帖子']
}

export function PostCard({post, link, writeClipboard}) {
  const {href, host, id, user, label, title} = post
  const [status, setStatus] = useState('')
  const timer = useRef()
  const copyLabel = l('Copy link','复制链接')
  const isX = post.kind==='x'
  const openLabel = isX ? l('View on X','在 X 查看') : l('Open link','打开原链接')
  const icon = host==='github.com' ? CodeIcon : post.kind==='design' ? GlobeIcon : FileIcon
  useEffect(() => () => clearTimeout(timer.current), [])
  async function copy() {
    let ok = false
    try { ok = await writeClipboard(href) } catch { /* show failure in the card */ }
    setStatus(ok ? 'ok' : 'failed')
    clearTimeout(timer.current)
    timer.current = setTimeout(() => setStatus(''), 2200)
  }
  const message = status==='ok' ? l('Copied','已复制') : status ? l('Copy failed','复制失败') : ''
  return h('div', {className:'hv-post','data-source':post.kind,dir:'ltr'},
    h('a', {className:'hv-post-link', href, ...link, title:title || href},
      h('span', {className:'hv-post-source'},
        h('span',{className:'hv-post-mark','aria-hidden':true},isX ? '𝕏' : h(icon,{size:20})),
        h('span',{className:'hv-post-address'},
          h('bdi',null,isX ? (user ? '@'+user : l('Post on X','X 帖子')) : post.name),
          h('span',null,isX ? host+' · '+id : l(...kinds[post.kind])+' · '+post.detail))),
      label ? h('span',{className:'hv-post-caption',dir:'auto'},
        h('small',null,l('Link text','链接文字')),label) : null,
      h('span',{className:'hv-post-open'},isX ? openLabel : host,h(ArrowUpRightIcon,{size:16}))),
    h('button',{type:'button',className:'hv-post-copy','aria-label':copyLabel,title:copyLabel,onClick:copy},
      h(status==='ok'?CheckIcon:CopyIcon,{size:16}),
      h('span',{'aria-live':'polite'},message || copyLabel)))
}
