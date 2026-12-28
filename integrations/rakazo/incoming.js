import { createElement as h, useState, useEffect, useRef } from 'react'
import { Dialog } from './ui/dialog.js'
import { language } from './i18n.js'
import { BotMark, RoomAvatar } from './mark.js'
import { CloseIcon, FileIcon } from './icons.js'
import { chatOfSession } from './draft-keep.js'
import { combine, transfer, MAX_TEXT } from './incoming.mjs'

const l = (en, zh) => language().startsWith('zh') ? zh : en
export const shareName = () => l('Share to a chat','分享到会话')
const start = 'hive:share-open'
export function beginShare() { window.dispatchEvent(new Event(start)) }

export function SharePicker({actions,roster,shelf}) {
  const [visible,set] = useState(false)
  useEffect(()=>{
    const show = () => set(true)
    window.addEventListener(start,show)
    return ()=>window.removeEventListener(start,show)
  },[])
  if (!visible || !globalThis.dsBotApp?.localDesk) return null
  return h(Picker,{actions,roster,shelf,close:()=>set(false)})
}

function Picker({actions,roster,shelf,close}) {
  const [payload,set] = useState({text:'',files:[]})
  const [filter,search] = useState('')
  const [error,warn] = useState('')
  const [busy,wait] = useState(false)
  const locked = useRef(false)
  const field = useRef(null)
  const picker = useRef(null)
  const [hover,over] = useState(false)
  useEffect(()=>()=>transfer.cancel(),[])
  const primary = roster.byId[roster.mainBotId]
  const entries = [...(primary?[{kind:'bot',item:primary}]:[]),...shelf.order]
    .filter(({kind,item})=>(kind==='bot'||kind==='room')&&!item.hidden&&!item.hiveArchive&&
      item.name.toLowerCase().includes(filter.trim().toLowerCase()))
  const enabled = !busy && !roster.readOnly && (payload.files.length>0 || payload.text.trim()!=='')
  async function add(text,files) {
    if (locked.current) return
    locked.current=true
    wait(true)
    warn('')
    try { set(await combine(payload,text,files)) }
    catch(e) { warn(e.message==='long'?l('Text exceeds 32,000 characters.','文字超过 32000 字符。'):
      e.message==='many'?l('Choose up to 16 files.','一次最多选择 16 个文件。'):
      l('Could not read this share. Check the file and retry.','无法读取分享内容，请核对文件后重试。')) }
    finally { locked.current=false;wait(false) }
  }
  function drop(e){
    e.preventDefault()
    e.stopPropagation()
    over(false)
    const dt=e.dataTransfer
    if(Array.from(dt.items??[]).some(i=>i.webkitGetAsEntry?.()?.isDirectory)){
      warn(l('Choose files instead of folders.','请单独选择文件，不能添加文件夹。'))
      return
    }
    const files=Array.from(dt.files)
    void add(files.length?'':dt.getData('text/plain')||dt.getData('text/uri-list'),files)
  }
  async function choose(item) {
    const target=chatOfSession(roster,item.id)
    if(!target || !enabled || locked.current)return
    locked.current=true
    wait(true)
    warn('')
    const ok=await transfer.place(item.id,target.part,payload,()=>actions.openSession(item.id))
    if(ok){ close();return }
    locked.current=false
    wait(false)
    warn(l('Draft not placed. Check file limits, chat access and connection.','未放入草稿，请检查附件限制、会话权限和连接。'))
  }
  return h(Dialog,{title:shareName(),label:shareName(),variant:'modal',portal:true,className:'hv-share',
    initialFocusRef:field,focusTrap:true,width:'min(500px,94vw)',onClose:()=>{transfer.cancel();close()}},
    h('div',{className:'hv-share-body',
      onDragOver:e=>{e.preventDefault();e.stopPropagation();over(true)},onDragLeave:()=>over(false),
      onDrop:drop,'data-drag':hover||undefined,
      onPaste:e=>{
        const files=Array.from(e.clipboardData.files)
        if(files.length){e.preventDefault();e.stopPropagation();void add('',files)}
      }},
      h('textarea',{ref:field,className:'bt-input',value:payload.text,disabled:busy,rows:4,
        'aria-label':l('Share preview','分享预览'),placeholder:l('Paste text or drop files here','粘贴文字或将文件拖到这里'),
        onChange:e=>{
          if(e.target.value.length>MAX_TEXT){warn(l('Text exceeds 32,000 characters.','文字超过 32000 字符。'));return}
          set({...payload,text:e.target.value});warn('')
        }}),
      h('input',{ref:picker,type:'file',multiple:true,hidden:true,onChange:e=>{
        const files=Array.from(e.target.files)
        e.target.value=''
        if(files.length)void add('',files)
      }}),
      payload.files.map((file,i)=>h('div',{key:i,className:'hv-share-file'},h(FileIcon),
        h('span',{dir:'auto'},file.name),
        h('button',{type:'button',className:'bt-icon-btn','aria-label':l('Remove ','移除 ')+file.name,
          disabled:busy,onClick:()=>{set({...payload,files:payload.files.filter((_,j)=>j!==i)});warn('')}},h(CloseIcon)))),
      h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled:busy,
        onClick:()=>picker.current.click()},l('Add files','添加文件')),
      h('p',null,l('Choose a chat to append to its draft. Review and send there.','选择会话后追加到草稿。在会话中核对后再发送。')),
      error && h('p',{role:'alert'},error),
      h('input',{className:'bt-input',type:'search',placeholder:l('Find a Bot or group','搜索 Bot 或群聊'),
        'aria-label':l('Find a Bot or group','搜索 Bot 或群聊'),value:filter,onChange:e=>search(e.target.value)}),
      !entries.length && h('p',{role:'status'},l('No matching chats','没有匹配的会话')),
      entries.map(({kind,item})=>h('button',{type:'button',className:'hv-share-target',
        key:kind+item.id,disabled:!enabled,onClick:()=>choose(item)},
        kind==='bot'?h(BotMark,{bot:item,size:28}):h(RoomAvatar,{room:item,roster,size:28}),
        h('span',{dir:'auto',className:'hv-share-name'},item.name),h('small',null,kind==='bot'?'Bot':l('Group','群聊'))))))
}
