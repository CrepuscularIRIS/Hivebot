import {createElement as h,createContext,useContext,useEffect,useState,useRef,useMemo,Fragment} from 'react'
import {ImageLightbox} from '../../../app/ui/src/image-lightbox.js'
import {ImageEditor} from './image-editor.js'
import {language} from './i18n.js'
import {ChevronLeftIcon,ChevronRightIcon,PencilIcon} from './icons.js'
import {isMarkableImageMimeType} from './upstream/image-marks.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const context=createContext(null)
export const useGallery=()=>useContext(context)?.open

// Don't collapse a pending or earlier row whose hidden pictures would be
// unreachable. A repeated attachment is one slide in the chat carousel.
export function useGalleryStack(sid,files){
  const gallery=useContext(context)
  if(!gallery||sid!==gallery.sessionId||files.length<4||
    new Set(files.map(f=>f?.attachmentId)).size!==files.length||
    !files.every(f=>!f?.previewUrl&&gallery.ids.has(f?.attachmentId)))return null
  return {count:files.length,label:l('Show all '+files.length+' pictures','查看全部 '+files.length+' 张图片')}
}

function pictures(rows){
  const seen=new Map()
  for(const row of rows){
    const blocks=row.kind==='user'?(row.attachments??row.imageRefs?.map(attachment=>({type:'image',attachment}))):
      row.kind==='assistant'?row.images:null
    for(const block of blocks??[]){
      const file=block.attachment
      if(!file?.attachmentId||seen.has(file.attachmentId)||(row.kind==='user'&&block.type!=='image'))continue
      seen.set(file.attachmentId,file)
    }
  }
  return Array.from(seen.values())
}

export function ChatGallery({sessionId,actions,roster,readOnly,rows,loadImage,children}){
  const [selected,select]=useState(null)
  const trigger=useRef(null)
  const enabled=!!(actions?.imageMarkup&&globalThis.dsBotApp?.localDesk)
  const images=useMemo(()=>enabled?pictures(rows):[],[rows,enabled])
  const open=useMemo(()=>(sid,id,target)=>{
    if(sid!==sessionId||!images.some(file=>file.attachmentId===id))return false
    trigger.current=target
    select(id)
    return true
  },[sessionId,images])
  const value=useMemo(()=>({sessionId,open,ids:new Set(images.map(f=>f.attachmentId))}),[images,open,sessionId])
  const index=images.findIndex(f=>f.attachmentId===selected)
  useEffect(()=>{if(index<0&&selected)select(null)},[index,selected])
  const group=roster?.rooms?.find(r=>r.sessionId===sessionId||r.id===sessionId)
  const owner=group??roster?.bots?.find(b=>b.sessionId===sessionId||b.id===sessionId)
  const chat=(!owner||readOnly||roster?.readOnly)?null:
    {id:owner.id,sessionId,group:!!group,name:owner.name||owner.id}
  const close=()=>{
    select(null)
    const button=trigger.current
    requestAnimationFrame(()=>{
      if(button?.isConnected&&document.activeElement===document.body)button.focus({preventScroll:true})
    })
  }
  return h(context.Provider,{value},children,index<0?null:
    h(Viewer,{images,index,select,actions,chat,sessionId,loadImage,close}))
}

function Thumb({file,offset,loadImage,sessionId,select}){
  const [src,set]=useState(null)
  useEffect(()=>{
    let alive=true
    loadImage(sessionId,file.attachmentId).then(url=>{if(alive)set(url)})
    return ()=>{alive=false}
  },[sessionId,file.attachmentId,loadImage])
  const d=Math.abs(offset)
  return h('button',{type:'button',className:'hv-gallery-thumb',
    'aria-label':l('Show ','查看 ')+file.name,'aria-current':offset===0?'true':undefined,
    onClick:()=>select(file.attachmentId),tabIndex:d>1?-1:0,
    style:{transform:'translate(-50%,-50%) translateX('+offset*88+'px) translateZ('+(-d*28)+'px) scale('+(1-d*.2)+')',
      opacity:d ? .35 : 1,zIndex:4-d}},
    src?h('img',{src,alt:'',draggable:false}):file.name)
}

function Viewer({images,index,select,actions,chat,sessionId,loadImage,close}){
  const file=images[index],id=file.attachmentId
  const [image,loaded]=useState(null)
  const [retry,again]=useState(0)
  const [editing,edit]=useState(false)
  const [zoom,scale]=useState(1)
  const [pan,move]=useState([0,0])
  const drag=useRef(null)
  const src=image?.id===id?image.url:null
  useEffect(()=>{
    let alive=true,owned
    loadImage(sessionId,id,{preview:false}).then(url=>{
      if(!alive){if(url?.startsWith('blob:'))URL.revokeObjectURL(url);return}
      owned=url
      loaded({id,url})
    })
    return ()=>{alive=false;if(owned?.startsWith('blob:'))URL.revokeObjectURL(owned)}
  },[id,sessionId,loadImage,retry])
  const resize=n=>{
    scale(Math.min(6,Math.max(1,n)))
    move([0,0])
  }
  const choose=next=>{if(next!==id){edit(false);resize(1);select(next)}}
  const step=delta=>choose(images[(index+delta+images.length)%images.length].attachmentId)
  const many=images.length>1
  const onKey=e=>{
    if(!many||e.ctrlKey||e.altKey||e.shiftKey||e.metaKey||e.target?.closest?.('input,textarea,[contenteditable=true],[role=menu]'))return
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
      e.preventDefault()
      e.stopPropagation()
      step(e.key==='ArrowLeft'?-1:1)
    }
  }
  const nav=many?h(Fragment,null,
    h('button',{className:'hv-gallery-prev bt-soft','aria-label':l('Previous image','上一张'),onClick:()=>step(-1)},h(ChevronLeftIcon)),
    h('button',{className:'hv-gallery-next bt-soft','aria-label':l('Next image','下一张'),onClick:()=>step(1)},h(ChevronRightIcon)),
    h('div',{className:'hv-gallery-bottom'},
      h('div',{className:'hv-gallery-strip'},images.slice(Math.max(index-3,0),index+4).map((f,i)=>
        h(Thumb,{key:f.attachmentId,file:f,offset:i-Math.min(index,3),loadImage,sessionId,select:choose}))),
      h('div',{className:'dsb-lightbox-cap','aria-live':'polite'},file.name+' · '+(index+1)+' / '+images.length))):null
  const waiting=image?.id===id?h('button',{className:'bt-soft',onClick:()=>{loaded(null);again(n=>n+1)}},
    l('Retry image','重新加载图片')):h('span',{className:'dsb-lightbox-cap'},l('Loading…','加载中…'))
  if(editing&&chat)return h(ImageEditor,{key:id,src,file,chat,actions,back:()=>edit(false),close})
  const allow=chat&&isMarkableImageMimeType(file.mediaType??file.mime??file.mimeType)&&!(/\.gif$/i.test(file.name))
  const controls=h(Fragment,null,nav,
    src&&h('div',{className:'hv-gallery-tools'},
      h('button',{className:'bt-soft bt-soft-sm','aria-label':l('Zoom out','缩小'),disabled:zoom===1,onClick:()=>resize(zoom-.5)},'−'),
      h('button',{className:'bt-soft bt-soft-sm','aria-label':l('Reset zoom','重置缩放'),onClick:()=>resize(1)},Math.round(zoom*100)+'%'),
      h('button',{className:'bt-soft bt-soft-sm','aria-label':l('Zoom in','放大'),disabled:zoom===6,onClick:()=>resize(zoom+.5)},'+'),
      allow?h('button',{className:'bt-soft bt-soft-sm',onClick:()=>edit(true)},h(PencilIcon),l('Mark up','标注')):null))
  const imageProps={key:id,draggable:false,onError:()=>loaded({id,url:null}),style:{transform:'translate('+pan[0]+'px,'+pan[1]+'px) scale('+zoom+')',
    cursor:zoom>1?'grab':'zoom-in',touchAction:'none'},
    onDoubleClick:()=>resize(zoom===1?2:1),
    onWheel:e=>{if(!e.ctrlKey)resize(zoom+(e.deltaY<0 ? .5 : -.5))},
    onPointerDown:e=>{
      if(zoom<=1||e.button!==0)return
      e.currentTarget.setPointerCapture(e.pointerId)
      drag.current=[e.clientX-pan[0],e.clientY-pan[1]]
    },
    onPointerMove:e=>{
      if(!drag.current||!e.currentTarget.hasPointerCapture(e.pointerId))return
      const clip=(v,w)=>Math.min(w*(zoom-1)/2,Math.max(-w*(zoom-1)/2,v))
      move([clip(e.clientX-drag.current[0],e.currentTarget.clientWidth),clip(e.clientY-drag.current[1],e.currentTarget.clientHeight)])
    },
    onLostPointerCapture:()=>{drag.current=null}}
  return h(ImageLightbox,{open:true,src,alt:file.name,downloadName:file.name,onClose:close,
    gallery:{controls,waiting,onKey,imageProps}})
}
