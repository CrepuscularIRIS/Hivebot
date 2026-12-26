import {createElement as h,useState,useRef,useSyncExternalStore} from 'react'
import {language} from './i18n.js'
import {CheckIcon,HideIcon,ImageIcon} from './icons.js'
import {Dialog} from './ui/dialog.js'
import {desktopPins} from './sidebar-groups.mjs'
import {useViewport,viewBottom} from './motion.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
export function ImageAccess({row,sessionId,actions}){
  if(!desktopPins()||!actions?.skipImage||row.via||row.live||!Number.isSafeInteger(row.seq))return null
  const images=row.imageRefs??row.attachments?.filter(x=>x.type==='image').map(x=>x.attachment)
  if(!images?.length)return null
  const files=[...new Map(images.filter(x=>x?.attachmentId).map(x=>[x.attachmentId,x])).values()]
  return files.length?h(ImageMenu,{files,sessionId,actions,seq:row.seq}):null
}

function ImageMenu({files,sessionId,actions,seq}){
  const store=actions.pinStore
  const read=()=>{
    const view=store.getSnapshot()
    if(view.readOnly)return null
    return view.rooms?.find(x=>x.sessionId===sessionId||x.ownParts?.includes(sessionId))??
      view.bots?.find(x=>x.sessionId===sessionId||x.parts?.includes(sessionId))??null
  }
  const owner=useSyncExternalStore(store.subscribe,read,read)
  const trigger=useRef(null)
  const [open,setOpen]=useState(false)
  const [saving,busy]=useState(false)
  const [failed,fail]=useState(false)
  useViewport(open)
  if(!owner)return null
  const group=!!store.getSnapshot().roomsById[owner.id]
  const done=file=>owner.hiveSkipped?.some(x=>x.seq===seq&&x.sessionId===sessionId&&x.attachmentId===file.attachmentId)
  const skipped=files.filter(done)
  const title=l('Images for the model','模型可见图片')
  const hint=l('Skipped images stay in chat. This only affects future turns.','图片留在聊天中，跳过仅影响后续对话。')
  const rect=open&&trigger.current?.getBoundingClientRect()
  const width=Math.min(328,window.innerWidth-24)
  const height=Math.min(340,104+files.length*40)
  const top=rect&&Math.max(12,rect.bottom+height<viewBottom()-16?rect.bottom+5:rect.top-height-5)
  const close=()=>{setOpen(false);trigger.current?.focus({preventScroll:true})}
  const skip=async file=>{
    if(saving||done(file))return
    fail(false);busy(true)
    try{
      await actions.skipImage({id:owner.id,sessionId,group,seq,attachmentId:file.attachmentId})
      close()
    }catch{fail(true)}
    finally{busy(false)}
  }
  return h('div',{className:'hv-image-access','data-text-interaction-exclude':''},
    h('button',{type:'button',ref:trigger,className:'bt-soft bt-soft-sm','aria-label':title,'aria-haspopup':'dialog',
      title:hint,'aria-expanded':open,onClick:()=>{fail(false);setOpen(!open)}},
      h(skipped.length?HideIcon:ImageIcon),skipped.length?l('Skipped ','已跳过 ')+skipped.length+' / '+files.length:title),
    rect?h(Dialog,{variant:'anchored',portal:true,autoFocus:true,focusTrap:true,
      label:title,className:'bt-menu hv-image-menu',width,maxHeight:Math.max(110,viewBottom()-top-12),
      anchor:{within:[trigger],rect:{top,left:Math.max(12,Math.min(window.innerWidth-width-12,rect.right-width))}},onClose:close},
      h('div',{className:'hv-later-head'},h(ImageIcon),h('strong',null,title)),
      h('div',{className:'hv-image-note'},hint),
      files.map((file,i)=>{
        const name=file.name||l('Image ','图片 ')+(i+1)
        const skipped=done(file)
        const text=skipped?l(name+' will be skipped in future turns','后续已跳过 '+name):
          l('Skip '+name+' for the model','对模型跳过 '+name)
        return h('button',{type:'button',key:file.attachmentId,disabled:saving||skipped,title:text,
          onClick:()=>skip(file)},h(skipped?CheckIcon:HideIcon),h('span',{className:'bt-menu-label'},text))
      }),
      failed?h('div',{className:'hv-image-note',role:'alert'},l('Could not skip image. Reopen this chat and try again.','未能跳过图片，请重新打开聊天后重试。')):null):null)
}
