import {createElement as h, useLayoutEffect, useRef, useState, useSyncExternalStore} from 'react'
import {openPages,useChatPages,pageLabels} from './pages-ui.js'
import {PinIcon, PinMarkIcon, CloseIcon,FileIcon} from './icons.js'
import {Dialog} from './ui/dialog.js'
import {language, t} from './i18n.js'
import {useViewport, viewBottom} from './motion.js'
import {desktopPins} from './sidebar-groups.mjs'
import {maskSecrets} from '../shared/secret-mask.js'
import {same, valid, LIMIT} from '../shared/message-pins.mjs'

const label = (en, zh) => language().startsWith('zh') ? zh : en
const title = () => label('Pinned messages','置顶消息')
const remove = () => label('Unpin message','取消置顶消息')
const empty = () => null
const noop = () => () => {}
const pinKey = p => JSON.stringify([p.sessionId,p.role,p.messageId])
// A snippet lives only as long as the pinned bubble. Never persist text, even
// after revealing a masked secret in the chat.
const snippets = new WeakMap()

function save(actions, item, pin, pinned) {
  return actions.pinMessage({id:item.id, sessionId:pin.sessionId, role:pin.role, messageId:pin.messageId, pinned})
    .catch(error=>actions.reportError(error,'message'))
}

export function usePin({actions, sessionId, role, messageId, text}) {
  const store = desktopPins() && messageId ? actions?.pinStore : null
  const read = () => {
    const snap = store.getSnapshot()
    if (snap.readOnly) return null
    return snap.byId[sessionId] ?? snap.roomsById[sessionId] ?? null
  }
  const item = useSyncExternalStore(store?.subscribe ?? noop,store ? read : empty,empty)
  const [busy,setBusy] = useState(false)
  const pin = {sessionId,role,messageId}
  const pinned = item?.hivePins?.some(p=>same(p,pin)) === true
  useLayoutEffect(()=>{
    if (!pinned || !text) return
    if (!snippets.has(store)) snippets.set(store,new Map())
    const previews = snippets.get(store)
    const key = pinKey({sessionId,role,messageId})
    previews.set(key,Array.from(pageLabels(maskSecrets(text)).replace(/\s+/g,' ').trim()).slice(0,160).join(''))
    return ()=>previews.delete(key)
  },[pinned,store,sessionId,role,messageId,text])
  if (!item || !valid(pin,!!store.getSnapshot().roomsById[sessionId])) return null
  return {pinned, busy, title:pinned ? remove() : label('Pin message','置顶消息'),
    toggle:()=>{
      if (busy) return
      setBusy(true)
      void save(actions,item,pin,!pinned).finally(()=>setBusy(false))
    }}
}

export function PinButton(props) {
  const pin = usePin(props)
  return pin && h('button',{type:'button',className:'bt-tool',disabled:pin.busy,
    title:pin.title,'aria-label':pin.title,'aria-pressed':pin.pinned,
    onClick:e=>{e.stopPropagation();pin.toggle()}},h(pin.pinned ? PinMarkIcon : PinIcon))
}


export function MessagePins({sessionId,roster,actions}) {
  const trigger = useRef(null)
  const [open,setOpen] = useState(false)
  const [pending,setPending] = useState(null)
  const room = roster.roomsById[sessionId]
  const owner = room ?? roster.byId[sessionId]
  const pins = owner?.hivePins ?? []
  const {items,pinned:pages,target}=useChatPages(room,owner,!roster.readOnly)
  const total=pins.length+pages.length
  const caption=pages.length?label('Pinned','已置顶'):title()
  useViewport(open)
  useLayoutEffect(()=>{if (!total) setOpen(false)},[total])
  if (!desktopPins() || !total && !items.length) return null
  const rect = open && trigger.current?.getBoundingClientRect()
  const width = Math.min(352,window.innerWidth-24)
  const close = ()=>{setOpen(false); trigger.current?.focus({preventScroll:true})}
  const jump = pin=>{
    close()
    // Do not broaden to every part of a room: event sequences can repeat.
    actions.openSession(owner.sessionId ?? owner.id,{...pin,group:!!room,anchorPart:pin.sessionId})
  }
  return h('span',{className:'hv-pin-trigger'},
    items.length?h('button',{type:'button',className:'bt-icon-btn bt-head-search hv-chat-pages',
      title:label('Chat pages','会话页面'),'aria-label':label('Chat pages','会话页面'),
      onClick:()=>openPages({target:{...target,name:owner.name}})},h(FileIcon),items.length):null,
    total?h('button',{type:'button',ref:trigger,className:'bt-icon-btn bt-head-search',title:caption,
      'aria-label':caption,'aria-haspopup':'dialog','aria-expanded':open,onClick:()=>setOpen(!open)},
      h(PinIcon),total):null,
    rect ? h(Dialog,{variant:'anchored',portal:true,focusTrap:true,autoFocus:true,
      label:caption,className:'bt-menu hv-pin-menu',width,maxHeight:Math.max(96,viewBottom()-rect.bottom-18),
      anchor:{within:[trigger],rect:{top:rect.bottom+5,left:Math.max(12,Math.min(window.innerWidth-width-12,rect.left-width/2))}},
      onClose:close},
    h('div',{className:'hv-later-head'},h(PinMarkIcon),h('strong',null,caption),
      h('span',{className:'bt-row-preview'},pages.length?pages.length+' '+label(pages.length===1?'page':'pages','页')+' · '+label('Messages ','消息 '):null,pins.length+' / '+LIMIT)),
    pages.map(page=>h('div',{className:'hv-pin-line hv-pinned-page',key:page.id},
      h('button',{type:'button',onClick:()=>{close();openPages({pageId:page.id})}},
        h(FileIcon),h('span',{className:'bt-row-title'},page.title)))),
    pins.map(pin=>{
      const key = pinKey(pin)
      const preview = snippets.get(actions.pinStore)?.get(key)
      return h('div',{key,className:'hv-pin-line'},
        h('button',{type:'button',onClick:()=>jump(pin)},
          h('span',{className:'bt-row-body'},
            h('span',{className:'bt-row-title'},preview || label('View original message','查看原消息')),
            h('span',{className:'bt-row-preview'},pin.role==='prompt' ? label('You','你') : owner.name,
              ' · ',new Date(pin.at).toLocaleString(language(),{month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})))),
        !roster.readOnly && h('button',{type:'button',title:remove(),'aria-label':remove(),disabled:pending!==null,
          onClick:()=>{setPending(key);void save(actions,owner,pin,false).finally(()=>setPending(null))}},h(CloseIcon)))
    })) : null)
}
