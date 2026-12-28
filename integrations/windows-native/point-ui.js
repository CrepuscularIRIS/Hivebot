import {createElement as h,useEffect,useRef,useState} from 'react'
import {language} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {region} from './point.mjs'

const text=(en,zh)=>language().startsWith('zh')?zh:en

export function Point({disabled,addFiles,actions}) {
  const [image,show]=useState(null)
  const [spot,mark]=useState(null)
  const [busy,setBusy]=useState(false)
  const [review,inspect]=useState(false)
  const crop=useRef(null)
  const epoch=useRef(0)
  const close=()=>{epoch.current++;show(null);mark(null);inspect(false);setBusy(false)}
  useEffect(()=>{
    const hide=()=>{if(document.hidden)close()}
    document.addEventListener('visibilitychange',hide)
    return ()=>{epoch.current++;document.removeEventListener('visibilitychange',hide)}
  },[])
  useEffect(()=>{if(disabled)close()},[disabled])
  const pick=async()=>{
    const id=++epoch.current
    setBusy(true)
    try{
      const data=await window.dsBotApp.pointScreen()
      if(id===epoch.current)show(data)
    }catch{if(id===epoch.current)actions.notice(text('Screen capture unavailable.','无法截取屏幕。'))}
    finally{if(id===epoch.current)setBusy(false)}
  }
  const select=e=>{
    const img=e.currentTarget
    const b=img.getBoundingClientRect()
    if(!img.naturalWidth||!b.width||!b.height)return
    const point=region(img.naturalWidth,img.naturalHeight,(e.clientX-b.left)/b.width,(e.clientY-b.top)/b.height)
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
    const id=epoch.current
    setBusy(true)
    crop.current.toBlob(blob=>{
      if(id!==epoch.current)return
      if(blob)addFiles([new File([blob],'point.png',{type:'image/png'})])
      else actions.notice(text('Could not prepare image.','图片生成失败。'))
      close()
    },'image/png')
  }
  const title=text('Point and ask','指点提问')
  if(!window.dsBotApp?.pointScreen)return null
  return h('div',{className:'hv-point'},
    h('button',{type:'button',className:'bt-plus','aria-label':title,title,disabled:busy||disabled,onClick:pick},
      h('svg',{viewBox:'0 0 24 24',width:18,height:18,fill:'none',stroke:'currentColor',strokeWidth:1.7,strokeLinecap:'round'},
        h('circle',{cx:12,cy:12,r:7.5}),h('path',{d:'M12 2v5m0 10v5M2 12h5m10 0h5'}),h('circle',{cx:12,cy:12,r:1}))),
    image&&h(Dialog,{variant:'modal',portal:true,title,onClose:close,width:review?700:'min(1080px,94vw)',focusTrap:true},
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
