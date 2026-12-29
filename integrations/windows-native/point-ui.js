import {createElement as h,useLayoutEffect,useRef,useState} from 'react'
import {language} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {imageRegion,windowFrame} from './point.mjs'

const text=(en,zh)=>language().startsWith('zh')?zh:en

// The native picker is shared with live preview. Cancel only while this
// request is waiting for its window, never while decoding or reviewing it.
function chooseWindow(signal) {
  const mediaDevices={async getDisplayMedia(options){
    const cancel=()=>window.dsBotApp?.cancelWindowChoice?.()
    signal.addEventListener('abort',cancel,{once:true})
    try{return await navigator.mediaDevices.getDisplayMedia(options)}
    finally{signal.removeEventListener('abort',cancel)}
  }}
  return windowFrame(signal,{navigator:{mediaDevices},document})
}

export function Point({disabled,addFiles,actions}) {
  const [choosing,choose]=useState(false)
  const [feedback,report]=useState('')
  const capture=useRef(null)
  const [image,show]=useState(null)
  const [spot,mark]=useState(null)
  const [busy,setBusy]=useState(false)
  const [review,inspect]=useState(false)
  const crop=useRef(null)
  const epoch=useRef(0)
  const clear=()=>{epoch.current++;capture.current?.abort();capture.current=null}
  const close=()=>{clear();choose(false);report('');show(null);mark(null);inspect(false);setBusy(false)}
  // Dispose the previous composer's callbacks during the session switch,
  // before an asynchronous PNG export can append to the next draft.
  useLayoutEffect(()=>{
    const hide=()=>{if(document.hidden)close()}
    document.addEventListener('visibilitychange',hide)
    return ()=>{clear();document.removeEventListener('visibilitychange',hide)}
  },[])
  useLayoutEffect(()=>{if(disabled)close()},[disabled])
  const pick=async single=>{
    if(busy||disabled||capture.current)return
    const id=++epoch.current
    const current=new AbortController()
    capture.current=current
    setBusy(true)
    if(!single)choose(false)
    report('')
    try{
      const data=single?await chooseWindow(current.signal):await window.dsBotApp.pointScreen()
      if(id!==epoch.current||document.hidden)return
      if(data){choose(false);show(data)}
      else{
        choose(true)
        report(text('Nothing captured. Choose again or cancel.','未截取画面，可以重新选择或取消。'))
      }
    }catch{
      if(id!==epoch.current)return
      choose(true)
      report(single?
        text('No window captured. Choose an open window or cancel.','未截取窗口，请选择已打开的窗口或取消。'):
        text('Screen capture unavailable.','无法截取屏幕。'))
    }finally{
      if(id===epoch.current){capture.current=null;setBusy(false)}
    }
  }
  const select=e=>{
    const img=e.currentTarget
    const b=img.getBoundingClientRect()
    const point=imageRegion(img.naturalWidth,img.naturalHeight,b,e.clientX,e.clientY)
    if(!point)return
    const {left,top,w,h,x,y}=point
    const c=crop.current
    c.width=w;c.height=h
    const ctx=c.getContext('2d')
    ctx.drawImage(img,left,top,w,h,0,0,w,h)
    ctx.beginPath();ctx.arc(x,y,15,0,Math.PI*2)
    ctx.strokeStyle='white';ctx.lineWidth=6;ctx.stroke()
    ctx.strokeStyle='#d72e43';ctx.lineWidth=4;ctx.stroke()
    mark(point)
    inspect(true)
  }
  const attach=()=>{
    if(disabled||busy||!review||!spot||document.hidden)return
    const id=++epoch.current
    setBusy(true)
    crop.current.toBlob(blob=>{
      if(id!==epoch.current||document.hidden)return
      if(blob)addFiles([new File([blob],'point.png',{type:'image/png'})])
      else actions.notice(text('Could not prepare image.','图片生成失败。'))
      close()
    },'image/png')
  }
  const title=text('Point and ask','指点提问')
  if(!window.dsBotApp?.pointScreen)return null
  return h('div',{className:'hv-point'},
    h('button',{type:'button',className:'bt-plus','aria-label':title,title,disabled:busy||disabled,onClick:()=>choose(true)},
      h('svg',{viewBox:'0 0 24 24',width:18,height:18,fill:'none',stroke:'currentColor',strokeWidth:1.7,strokeLinecap:'round'},
        h('circle',{cx:12,cy:12,r:7.5}),h('path',{d:'M12 2v5m0 10v5M2 12h5m10 0h5'}),h('circle',{cx:12,cy:12,r:1}))),
    choosing&&h(Dialog,{variant:'modal',portal:true,title,onClose:close,width:'min(440px,94vw)',focusTrap:true},
      h('div',{className:'hv-point-stage hv-point-source'},
        h('p',null,text('Capture once, then mark a point. Only the crop you approve goes into your draft.',
          '截取一次画面，再标出位置。只有确认过的局部图会加入草稿。')),
        h('button',{type:'button',className:'bt-soft',disabled:busy,onClick:()=>pick(true)},
          text('Choose a window','选择窗口')),
        h('button',{type:'button',className:'bt-soft',disabled:busy,onClick:()=>pick(false)},
          text('Choose a display','选择显示器')),
        (busy||feedback)&&h('p',{role:'status'},busy?text('Waiting for capture…','正在等待画面…'):feedback),
        h('button',{type:'button',className:'bt-soft',onClick:close},text('Cancel','取消')))),
    image&&h(Dialog,{variant:'modal',portal:true,title,onClose:close,width:review?'min(700px,94vw)':'min(1080px,94vw)',focusTrap:true},
      h('div',{className:'hv-point-stage'},
        h('p',null,review?text('Only this crop will be added to your draft. Check it before sending.','只把以下局部图加入草稿，发送前请确认没有隐私内容。'):
          text('Click the point you want to ask about. Nothing has been attached.','点击要提问的位置，此时还没有添加附件。')),
        h('img',{hidden:review,src:image,alt:title,onClick:select,draggable:false}),
        h('canvas',{hidden:!review,ref:crop}),
        h('div',{className:'hv-window-row'},
          h('button',{type:'button',className:'bt-soft',onClick:close},text('Cancel','取消')),
          review&&h('button',{type:'button',className:'bt-soft',disabled:busy,onClick:()=>inspect(false)},text('Pick again','重新选点')),
          review&&h('button',{type:'button',className:'bt-soft',disabled:busy||!spot,onClick:attach},text('Add to draft','加入草稿'))))))
}
