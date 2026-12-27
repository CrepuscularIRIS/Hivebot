import {createContext,createElement as h,useContext,useEffect,useRef,useState} from 'react'
import {call} from './api.js'
import {language} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {CloseIcon,CodeIcon} from './icons.js'

export const ChatCharts=createContext(false)
const l=(en,zh)=>language().startsWith('zh')?zh:en
// DS previews are truncated and may start with a group member's name.
// Only consume a chart fence followed by JSON, never parse incomplete JSON.
export function chartPreview(text){
  return typeof text==='string'?text.replace(/\x60{3}(chart|products)\s*\{[\s\S]*$/,(_,kind)=>
    kind==='chart'?l('Chart','图表'):l('Products','商品')):text
}
const dark=()=>document.body.hasAttribute('data-ds-dark-theme')
const button=(text,onClick)=>h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick},text)

function PlotFrame({code,name,close,ready}){
  const node=useRef(null),sent=useRef(false)
  const [view,set]=useState(null),[status,mark]=useState('loading'),[revision,retry]=useState(0)
  const callbacks=useRef(null)
  callbacks.current={close,ready}
  useEffect(()=>{
    const controller=new AbortController()
    sent.current=false
    set(null)
    mark('loading')
    callbacks.current.ready?.(false)
    const fail=()=>{
      if(controller.signal.aborted)return
      clearTimeout(timer)
      mark('error')
      callbacks.current.ready?.(false)
      controller.abort()
    }
    const timer=setTimeout(fail,15000)
    const receive=e=>{
      if(controller.signal.aborted||!node.current||e.source!==node.current.contentWindow||e.origin!=='null')return
      if(e.data?.type==='rakazo-page:escape')callbacks.current.close?.()
      if(e.data?.type!=='rakazo-page:height')return
      if(e.data.height===0)return fail()
      if(e.data.height!==1)return
      clearTimeout(timer)
      mark('ready')
      callbacks.current.ready?.(true)
    }
    window.addEventListener('message',receive)
    call('reply-pages',{op:'chart-viewer',code,theme:dark()?'dark':'light'},controller.signal).then(result=>{
      if(!result?.url||!result.document)return fail()
      if(!controller.signal.aborted)set(result)
    },fail)
    return ()=>{controller.abort();clearTimeout(timer);window.removeEventListener('message',receive)}
  },[code,revision])
  return h('div',{className:'hv-plot-view'},
    status==='error'?h('div',{role:'alert'},l('Could not load chart','图表加载失败'),
      button(l('Try again','重试'),()=>retry(n=>n+1))):
    view&&h('iframe',{title:name,ref:node,src:view.url,sandbox:'allow-scripts',referrerPolicy:'no-referrer',
      allow:"camera 'none'; microphone 'none'; geolocation 'none'; clipboard-read 'none'; clipboard-write 'none'",
      onLoad:()=>{
        if(!sent.current&&node.current){
          sent.current=true
          node.current.contentWindow.postMessage(view.document,'*')
        }
      }}),
    status==='loading'&&h('span',{role:'status'},l('Loading chart…','加载图表中…')))
}

function Card({code,children}){
  const card=useRef(null),closeRef=useRef(null)
  const [near,visible]=useState(false),[full,expand]=useState(false),[source,show]=useState(false)
  const [theme,setTheme]=useState(dark),[loaded,ready]=useState(false)
  const [name]=useState(()=>{
    try{
      const title=JSON.parse(code).spec?.title
      if(typeof title==='string'&&title.trim())return title.trim().slice(0,240)
    }catch{}
    return l('Chart','图表')
  })
  useEffect(()=>{
    const observer=new IntersectionObserver(([entry])=>visible(entry.isIntersecting),{rootMargin:'160px 0px'})
    observer.observe(card.current)
    const scheme=new MutationObserver(()=>setTheme(dark()))
    scheme.observe(document.body,{attributes:true,attributeFilter:['data-ds-dark-theme']})
    return ()=>{observer.disconnect();scheme.disconnect()}
  },[])
  const close=()=>expand(false)
  const codeLabel=l('Show source','查看源数据')
  const closeLabel=l('Close chart','关闭图表')
  return h('div',{className:'hv-plot',ref:card},
    h('div',{className:'hv-plot-bar'},
      h('button',{type:'button',className:'bt-icon-btn',title:codeLabel,'aria-label':codeLabel,
        'aria-pressed':source,onClick:()=>show(!source)},h(CodeIcon)),
      !source&&loaded&&near&&button(l('Expand','放大'),()=>expand(true))),
    source?children:near&&h(PlotFrame,{code,name,ready,key:String(theme)}),
    full&&h(Dialog,{portal:true,label:name,onClose:close,focusTrap:true,initialFocusRef:closeRef,
      width:'min(76rem,94vw)',height:'min(82vh,960px)',className:'hv-file-dialog hv-plot-dialog'},
      h('div',{className:'bt-ui-dialog-head hv-file-line'},
        h('h2',{className:'bt-ui-dialog-title hv-file-title'},l('Chart','图表')),
        h('button',{type:'button',className:'bt-icon-btn',ref:closeRef,title:closeLabel,
          'aria-label':closeLabel,onClick:close},h(CloseIcon))),
      h(PlotFrame,{code,name,close,key:String(theme)})))
}

export function ChatChart(props){
  return useContext(ChatCharts)&&props.code.length<=200000?h(Card,props):props.children
}
