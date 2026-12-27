// Chromium's embedded PDF viewer can paint only its toolbar in Electron.
// Keep DS-Bot's controls. Render one bounded page from local bytes at a time.
import {createElement as h,useEffect,useRef,useState} from 'react'
import {ZoomControls,PDF_ZOOM_STEPS} from '../../../app/ui/src/file-preview.js'
import {ChevronLeftIcon,ChevronRightIcon} from './icons.js'
import {language,t} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
async function engine(){
  const base=new URL('./vendor/pdfjs-6.5.438/',document.baseURI)
  const moduleURL=new URL('pdf.min.mjs',base).href
  const pdf=await import(/* @vite-ignore */ moduleURL)
  pdf.GlobalWorkerOptions.workerSrc=new URL('pdf.worker.min.mjs',base).href
  return pdf
}
function arrow(label,Icon,disabled,onClick){
  return h('button',{type:'button',className:'bt-icon-btn',title:label,'aria-label':label,disabled,onClick},h(Icon))
}

export function Pdf({bytes,name}){
  const [doc,loaded]=useState(null),[error,failed]=useState(null)
  const [page,setPage]=useState(1),[zoom,setZoom]=useState(null)
  const [width,measure]=useState(0),[busy,drawing]=useState(true)
  const stage=useRef(null),canvas=useRef(null)
  useEffect(()=>{
    let alive=true,job
    const resize=new ResizeObserver(([entry])=>measure(Math.floor(entry.contentRect.width)))
    resize.observe(stage.current)
    engine().then(pdf=>{
      if(!alive)return
      job=pdf.getDocument({data:bytes.slice(),useWorkerFetch:false,useWasm:false,enableXfa:false,
        disableAutoFetch:true,maxImageSize:16*1024*1024})
      job.onPassword=()=>{
        if(alive)failed(l('Password required. Download the PDF to open it.','该 PDF 需要密码，请下载后打开。'))
        void job.destroy().catch(()=>{})
      }
      return job.promise
    }).then(value=>{if(alive)loaded(value)},()=>{
      if(alive)failed(prev=>prev||t('Could not load PDF preview'))
    })
    return ()=>{
      alive=false
      resize.disconnect()
      void job?.destroy().catch(()=>{})
    }
  },[bytes])
  useEffect(()=>{
    if(!doc||!width)return
    let alive=true,task
    drawing(true)
    stage.current.scrollTop=0
    stage.current.scrollLeft=0
    doc.getPage(page).then(async sheet=>{
      if(!alive)return
      const base=sheet.getViewport({scale:1})
      const size=Math.min(4096,Math.max(1,width-32)*(zoom??100)/100)
      const ratio=Math.min(devicePixelRatio||1,2)
      const scale=Math.min(size*ratio/base.width,8192/base.height,
        Math.sqrt(8*1024*1024/(base.width*base.height)))
      if(!(scale>0&&Number.isFinite(scale)))throw Error('Invalid page geometry')
      const viewport=sheet.getViewport({scale})
      const el=canvas.current
      el.width=Math.max(1,Math.floor(viewport.width))
      el.height=Math.max(1,Math.floor(viewport.height))
      el.style.width=(el.width/ratio)+'px'
      task=sheet.render({canvas:el,viewport})
      await task.promise
      if(alive)drawing(false)
    }).catch(()=>{if(alive)failed(t('Could not load PDF preview'))})
    return ()=>{alive=false;task?.cancel()}
  },[doc,width,page,zoom])
  return h('div',{className:'dsb-pv-pdf-wrap'},
    h('div',{className:'dsb-pv-banner dsb-pv-pdf-bar'},
      h('div',{className:'dsb-pv-pdf-left'},
        arrow(l('Previous page','上一页'),ChevronLeftIcon,page<=1,()=>setPage(page-1)),
        h('span',{'aria-live':'polite'},doc?page+' / '+doc.numPages:'…'),
        arrow(l('Next page','下一页'),ChevronRightIcon,!doc||page>=doc.numPages,()=>setPage(page+1))),
      h(ZoomControls,{zoom,steps:PDF_ZOOM_STEPS,onChange:setZoom,allowFit:true,fitLabel:t('Fit to width')})),
    h('div',{className:'dsb-pv-pdf-stage hv-pdf-stage',ref:stage},
      error?h('div',{role:'alert'},error):busy?h('span',{className:'hv-file-loading',role:'status','aria-label':t('Loading…')}):null,
      h('canvas',{ref:canvas,role:'img','aria-label':name+' · '+page,'data-zoom':zoom??'fit',
        style:{visibility:error||busy?'hidden':'visible'}})))
}
