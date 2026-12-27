// Load the desktop's native document viewers only inside an open preview.
import {createElement as h,Fragment,useEffect,useMemo,useState,useRef} from 'react'
import {call} from './api.js'
import {Pdf} from './chat-pdf.js'
import {HtmlPreviewFrame,HtmlPreviewNotice} from '../../../app/ui/src/file-preview.js'
import {prepareHtmlPreview} from '../../../app/ui/src/html-preview.js'
import {MarkdownImageSession} from '../../../app/ui/src/markdown-image.js'
import {MarkdownText} from './dsh-primitives.js'
import {t} from './i18n.js'


function Interactive({name,html,close}){
  const [url,set]=useState(null)
  const ref=useRef(null),sent=useRef(false),onClose=useRef(close)
  onClose.current=close
  useEffect(()=>{
    const controller=new AbortController()
    const receive=e=>{
      if(ref.current&&e.source===ref.current.contentWindow&&e.origin==='null'&&e.data?.type==='rakazo-page:escape')onClose.current()
    }
    window.addEventListener('message',receive)
    call('reply-pages',{op:'attachment-viewer'},controller.signal).then(value=>{
      if(!controller.signal.aborted)set(value)
    },()=>{if(!controller.signal.aborted)set(false)})
    return ()=>{controller.abort();window.removeEventListener('message',receive)}
  },[])
  if(url===false)return h('div',{role:'alert'},t('Preview unavailable in this environment'))
  if(!url)return h('div',{role:'status'},t('Loading…'))
  // A srcdoc here would inherit the DS-Bot shell's script policy. Send only the
  // sanitized document to the nested Rakazo viewer, with no Page Kit capabilities.
  return h('div',{className:'dsb-pv-html-wrap'},h('iframe',{title:name,ref,src:url,
    className:'dsb-pv-frame dsb-pv-html',sandbox:'allow-scripts',referrerPolicy:'no-referrer',
    allow:"camera 'none'; microphone 'none'; geolocation 'none'; clipboard-read 'none'; clipboard-write 'none'",
    onLoad:()=>{
      if(!sent.current){
        sent.current=true
        ref.current.contentWindow.postMessage(html,'*')
      }
    }}))
}

function Html({name,text,close}){
  const [interactive,toggle]=useState(false)
  const doc=useMemo(()=>prepareHtmlPreview(text,{interactive}),[text,interactive])
  if(!doc)return h('pre',null,text)
  return h(Fragment,null,
    h('div',{className:'hv-file-line hv-html-mode'},
      h(HtmlPreviewNotice,{interactive}),
      h('button',{type:'button',className:'bt-soft bt-soft-sm','aria-pressed':interactive,
        onClick:()=>toggle(!interactive)},interactive?t('Disable interactive scripts'):t('Enable interactive scripts'))),
    interactive?h(Interactive,{name,html:doc.html,close}):h(HtmlPreviewFrame,{html:doc.html,title:name}))
}

export default function Content({kind,name,text,bytes,close}){
  if(kind==='pdf')return h(Pdf,{name,bytes})
  if(kind==='html')return h(Html,{name,text,close})
  if(kind==='markdown')return h('article',{'data-file-preview-body':'',className:'dsb-pv-md'},
    h(MarkdownImageSession.Provider,{value:{previewOnly:true}},h(MarkdownText,{text})))
  return h('pre',{'data-file-preview-body':''},text)
}
