import {createContext, createElement as h, useContext, useEffect, useRef, useState, useId, useLayoutEffect} from 'react'
import {ArrowUpRightIcon, CopyIcon, CheckIcon, FileIcon, CodeIcon, GlobeIcon} from '../../../ds-bot/src/client/icons.js'
import {language} from '../../../ds-bot/src/client/i18n.js'

const l = (en,zh) => language().startsWith('zh') ? zh : en
const kinds = {
  repo:['Repository','仓库'], video:['Video','视频'], pull:['Pull request','拉取请求'], issues:['Issue','议题'], run:['Actions','工作流'],
  commit:['Commit','提交'], file:['Code','代码'], doc:['Document','文档'],
  paper:['Paper','论文'], design:['Design','设计'], x:['Post','帖子']
}

// Long replies are rendered as independent cached Markdown trees. Keep the
// expansion decision in this message, never on the cached tree or globally.
const Sources = createContext(null)
export function SourceScope({children}) {
  const [groups] = useState(()=>new Map())
  return h(Sources.Provider,{value:groups},children)
}

export function PostCard({post, link, writeClipboard}) {
  const {href, host, id, user, label, title} = post
  const scope = useContext(Sources)
  const anchor = useRef(null)
  const [compact,collapse] = useState(false)
  useLayoutEffect(()=>{
    if (!scope) return
    const set = scope.get(href) ?? new Map()
    const update = () => {
      let first
      for (const ref of set.keys()) {
        if (ref.current && (!first || ref.current.compareDocumentPosition(first.current) & Node.DOCUMENT_POSITION_FOLLOWING)) first=ref
      }
      for (const [ref,change] of set) change(ref!==first)
    }
    scope.set(href,set)
    set.set(anchor,collapse)
    update()
    return ()=>{
      set.delete(anchor)
      if (set.size) update()
      else scope.delete(href)
    }
  },[scope,href])
  const [status, setStatus] = useState('')
  const timer = useRef()
  const copyLabel = l('Copy link','复制链接')
  const isX = post.kind==='x'
  const openLabel = isX ? l('View on X','在 X 查看') : host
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
  if (compact) return h('p',{ref:anchor},
    h(Citation,{source:post},h('a',{href,...link,title:title || href},label || href)))
  return h('div', {ref:anchor,className:'hv-post','data-source':post.kind,dir:'ltr'},
    h('a', {className:'hv-post-link', href, ...link, title:title || href},
      h('span', {className:'hv-post-source'},
        h('span',{className:'hv-post-mark','aria-hidden':true},isX ? '𝕏' : h(icon,{size:20})),
        h('span',{className:'hv-post-address'},
          h('bdi',null,isX ? (user ? '@'+user : l('Post on X','X 帖子')) : post.name),
          h('span',null,isX ? host+' · '+id : [l(...kinds[post.kind]),post.detail].filter(Boolean).join(' · ')))),
      label ? h('span',{className:'hv-post-caption',dir:'auto'},
        h('small',null,l('Link text','链接文字')),label) : null,
      h('span',{className:'hv-post-open'},openLabel,h(ArrowUpRightIcon,{size:16}))),
    h('button',{type:'button',className:'hv-post-copy','data-copy':status || undefined,'aria-label':copyLabel,title:message || copyLabel,onClick:copy},
      h(status==='ok'?CheckIcon:CopyIcon,{size:16}),
      h('span',{'aria-live':'polite'},message || copyLabel)))
}

// Keep the actual link and its open policy intact. The adjacent button previews
// the destination without navigating, even inside a scroll-clipped transcript.
export function Citation({source,children}) {
  const id = useId()
  const wrapper = useRef(null), button = useRef(null), panel = useRef(null)
  const [mode,setMode] = useState('')
  const leave = useRef()
  const peek = () => {
    clearTimeout(leave.current)
    setMode(current => current || 'peek')
  }
  const dismiss = () => {
    clearTimeout(leave.current)
    leave.current = setTimeout(() => {
      if (!wrapper.current?.contains(document.activeElement)) {
        setMode(current => current==='peek' ? '' : current)
      }
    },120)
  }
  useEffect(() => () => clearTimeout(leave.current), [])
  const visible = Boolean(mode)
  useLayoutEffect(() => {
    if (!visible) return
    const tip = panel.current
    tip.showPopover()
    const place = () => {
      const r=button.current.getBoundingClientRect()
      // Use the free margin beside a chat bubble where it fits, so a citation
      // can stay open alongside the matching card on wide screens.
      const edge=wrapper.current.parentElement.getBoundingClientRect().right+20
      const limit=innerWidth-tip.offsetWidth-10
      const beside=edge<=limit && edge>=r.right && edge-r.right<280
      const x=beside ? edge : Math.min(limit, r.left-14)
      const y=beside ? Math.min(r.top,innerHeight-tip.offsetHeight-10)
        : r.bottom+8+tip.offsetHeight<=innerHeight ? r.bottom+8 : r.top-tip.offsetHeight-8
      tip.style.left=Math.max(10,x)+'px'
      tip.style.top=Math.max(8,y)+'px'
    }
    place()
    const outside = event => {
      if (!wrapper.current?.contains(event.target)) setMode('')
    }
    const escape = event => {
      if (event.key!=='Escape') return
      event.stopPropagation()
      event.preventDefault()
      setMode('')
    }
    window.addEventListener('keydown',escape,true)
    window.addEventListener('pointerdown',outside,true)
    window.addEventListener('scroll',outside,true)
    window.addEventListener('resize',place)
    return () => {
      tip.hidePopover()
      window.removeEventListener('keydown',escape,true)
      window.removeEventListener('pointerdown',outside,true)
      window.removeEventListener('scroll',outside,true)
      window.removeEventListener('resize',place)
    }
  },[visible])
  const label = l('Preview source','预览引用')
  return h('span',{className:'hv-cite',ref:wrapper,onMouseEnter:peek,onMouseLeave:dismiss,
    onFocus:peek,onBlur:e=>{if (!e.currentTarget.contains(e.relatedTarget)) setMode('')}},
    children,
    h('button',{type:'button',className:'hv-cite-toggle',ref:button,
      'aria-label':label+' · '+source.host,'aria-expanded':visible,'aria-controls':id,
      'aria-describedby':visible?id:undefined,
      onClick:()=>setMode(current=>current==='pinned'?'':'pinned')},h(GlobeIcon,{size:14})),
    h('span',{popover:'manual',role:'tooltip',id,ref:panel,className:'hv-cite-panel',dir:'ltr'},
      h('span',{className:'hv-cite-origin'},h(GlobeIcon,{size:14}),source.host,
        h('span',null,l(...kinds[source.kind]))),
      h('bdi',null,source.name),
      source.detail && h('span',{className:'hv-cite-detail'},source.detail),
      source.label && h('span',{className:'hv-cite-quote',dir:'auto'},
        h('small',null,l('Link text','链接文字')),source.label)))
}
