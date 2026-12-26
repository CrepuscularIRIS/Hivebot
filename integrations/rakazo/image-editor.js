// The same React hook runs the Rakazo editor. Only input, desktop messaging
// and the DS-Bot controls live here.
import {createElement as h,useEffect,useRef,useState} from 'react'
import {language} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {CloseIcon} from './icons.js'
import {useImageMarkup,IMAGE_MARK_NOTE_MAX_LENGTH,IMAGE_MARK_LAYERS,imageMarkAnchor,
  imageMarkBox,imageMarkPointAt} from './upstream/image-marks.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const steps={ArrowRight:[.05,0],ArrowLeft:[-.05,0],ArrowUp:[0,-.05],ArrowDown:[0,.05]}
const clamp=n=>Math.min(1,Math.max(0,n))
function at(event){
  const r=event.currentTarget.getBoundingClientRect()
  return imageMarkPointAt(event.clientX-r.left,event.clientY-r.top,r.width,r.height)
}
function draw(mark,key){
  const style={key,vectorEffect:'non-scaling-stroke'}
  if(mark.kind==='stroke')return h('polyline',{...style,points:mark.points.map(p=>p.join(',')).join(' ')})
  if(mark.kind==='box')return h('rect',{...style,...imageMarkBox(mark)})
  return null
}

export function ImageEditor({src,file,chat,actions,back,close}){
  const {id,group,sessionId}=chat
  const form=useImageMarkup({artifactId:file.attachmentId,threadId:sessionId,
    target:group?{groupId:id}:{botId:id}})
  const [decoded,ready]=useState(false)
  const [cursor,move]=useState(null)
  const [pending,sending]=useState(false)
  const [error,fail]=useState(false)
  const pointer=useRef(null),notes=useRef([]),locked=useRef(false)
  const prepared=useRef(null),lastSend=useRef(null),alive=useRef(false)
  const discard=pair=>actions.imageMarkup({op:'discard',id:pair.id}).catch(()=>{})
  const clear=()=>{
    if(prepared.current)void discard(prepared.current)
    prepared.current=null
  }
  useEffect(()=>{
    alive.current=true
    return ()=>{alive.current=false;clear()}
  },[])
  const submit=async()=>{
    if(locked.current||!form.message||!decoded||pointer.current!=null)return
    locked.current=true
    sending(true)
    fail(false)
    try{
      await form.send(form.sendNonce(),{
        async markUp(input){
          if(prepared.current?.nonce===input.clientNonce)return prepared.current
          clear()
          const pair=await actions.imageMarkup({op:'prepare',id,group,sessionId,name:file.name,
            artifactId:file.attachmentId,marks:input.marks})
          prepared.current={...pair,nonce:input.clientNonce}
          return pair
        },
        async send(input){
          const pair=prepared.current
          if(!alive.current||pair?.id!==input.artifactIds[1])throw Error('Chat closed')
          const fresh=lastSend.current!==input.clientNonce
          lastSend.current=input.clientNonce
          try{
            await actions.send(sessionId,input.text,{images:pair.images,requestId:input.clientNonce,fresh,mode:'queue'})
          }catch(e){
            if(e?.code==='bot/stale')clear()
            throw e
          }
        },
        remove:input=>discard({id:input.artifactId})
      })
      if(alive.current)close()
    }catch{
      if(alive.current)fail(true)
    }finally{
      locked.current=false
      if(alive.current)sending(false)
    }
  }
  const focus=()=>{const n=form.marks.length;requestAnimationFrame(()=>notes.current[n]?.focus())}
  const start=event=>{
    if(!decoded||pending||form.full||event.button!==0||pointer.current!=null)return
    if(form.tool==='pin'){form.add({kind:'pin',at:at(event)});focus();return}
    pointer.current=event.pointerId
    event.currentTarget.setPointerCapture(event.pointerId)
    form.start(at(event))
  }
  const finish=(event,keep)=>{
    if(pointer.current!==event.pointerId)return
    pointer.current=null
    if(keep)form.extend(at(event))
    if(form.finish(keep))focus()
  }
  const key=event=>{
    if(!decoded||pending||form.full||pointer.current!=null||event.ctrlKey||event.altKey||event.metaKey)return
    const delta=steps[event.key]
    if(delta){
      event.preventDefault()
      const [x,y]=cursor??[.5,.5]
      move([clamp(x+delta[0]),clamp(y+delta[1])])
    }else if(event.key==='Enter'||event.key===' '){
      event.preventDefault()
      form.add({kind:'pin',at:cursor??[.5,.5]})
      focus()
    }
  }
  const cancel=()=>{if(!locked.current)back()}
  return h(Dialog,{portal:true,variant:'lightbox',focusTrap:true,onClose:cancel,
    className:'hv-mark',label:l('Mark up','标注图片')},
    h('button',{className:'dsb-lightbox-close',disabled:pending,onClick:cancel,'aria-label':l('Close','关闭')},h(CloseIcon)),
    h('div',{className:'hv-mark-art'},
      h('img',{src,alt:file.name,draggable:false,onLoad:e=>ready(e.currentTarget.naturalWidth>0),
        onError:()=>{ready(false);fail(true)}}),
      h('svg',{role:'application','aria-label':l('Mark a spot','标记位置'),tabIndex:0,
        viewBox:'0 0 1 1',preserveAspectRatio:'none',onKeyDown:key,onBlur:()=>move(null),
        onPointerDown:start,onPointerMove:e=>{if(pointer.current===e.pointerId)form.extend(at(e))},
        onPointerUp:e=>finish(e,true),onPointerCancel:e=>finish(e,false),onLostPointerCapture:e=>finish(e,false)},
        IMAGE_MARK_LAYERS.map(([stroke,strokeWidth])=>h('g',{key:stroke,stroke,strokeWidth,
          strokeLinecap:'round',strokeLinejoin:'round',fill:'none'},form.shown.map(draw))),
        cursor?h('circle',{cx:cursor[0],cy:cursor[1],r:.014,stroke:'#ff3b30',fill:'none',
          strokeWidth:2,vectorEffect:'non-scaling-stroke'}):null),
      form.shown.map((m,i)=>{
        const [x,y]=imageMarkAnchor(m)
        return h('span',{className:'hv-mark-number',key:i,'aria-hidden':true,
          style:{left:x*100+'%',top:y*100+'%'}},i+1)
      })),
    h('div',{className:'hv-mark-panel'},
      h('div',{className:'hv-mark-notes'},form.notes.map((value,i)=>h('label',{key:i},
        h('span',{className:'hv-mark-number'},i+1),
        h('input',{className:'bt-input',value,disabled:pending,ref:el=>{notes.current[i]=el},
          'aria-label':l('Note ','说明 ')+(i+1),placeholder:l('What should change?','希望修改哪里？'),
          maxLength:IMAGE_MARK_NOTE_MAX_LENGTH,onChange:e=>form.setNote(i,e.target.value)})))),
      h('div',{className:'hv-mark-bar'},
        [['stroke',l('Draw','画笔')],['box',l('Box','框选')],['pin',l('Pin','标点')]].map(([tool,name])=>
          h('button',{key:tool,className:'bt-soft bt-soft-sm',disabled:pending,'aria-pressed':form.tool===tool,
            onClick:()=>form.setTool(tool)},name)),
        h('button',{className:'bt-soft bt-soft-sm',disabled:pending||!form.marks.length,onClick:form.undo},l('Undo','撤销')),
        h('span',{style:{flex:1}}),
        h('button',{className:'bt-soft bt-soft-sm',disabled:pending,onClick:cancel},l('Cancel','取消')),
        h('button',{className:'bt-primary bt-soft bt-soft-sm',disabled:pending||!decoded||!form.message,onClick:submit},
          pending?l('Sending…','发送中…'):l('Send','发送'))),
      h('div',{className:'hv-mark-note',role:error?'alert':'status'},error?
        l('Delivery unconfirmed. Check the chat before retrying.','未能确认发送，请核对会话后重试。'):
        l('Sends the original again, the marked copy and your notes to ','将重新发送原图、标注副本和说明给 ')+chat.name+
        ' · '+form.marks.length+'/20')))
}
