import {createElement as h,useEffect,useRef,useState} from 'react'
import {CodeIcon,CopyIcon,CheckIcon} from '../../../ds-bot/src/client/icons.js'
import {language} from '../../../ds-bot/src/client/i18n.js'
import {call} from '../../../ds-bot/src/client/api.js'
import {mermaidSvgImage} from '../../../ds-bot/src/client/upstream/markdown-flow.mjs'

const local=(en,zh)=>language().startsWith('zh')?zh:en
const limit=50000
let frame, idle, serial=Promise.resolve()

// Resolve the actual DS-Bot theme, including color-mix and translucent tokens.
// Mermaid computes shades from hex, not from CSS variable names.
function palette(){
  const dark=document.body.hasAttribute('data-ds-dark-theme')
  const ctx=document.createElement('canvas').getContext('2d',{willReadFrequently:true})
  const style=getComputedStyle(document.body)
  const blend=(base,paint,opacity=1)=>{
    ctx.globalAlpha=1
    ctx.fillStyle=base
    ctx.fillRect(0,0,1,1)
    ctx.globalAlpha=opacity
    ctx.fillStyle=paint
    ctx.fillRect(0,0,1,1)
    return '#'+Array.from(ctx.getImageData(0,0,1,1).data.slice(0,3),n=>n.toString(16).padStart(2,'0')).join('')
  }
  const token=name=>style.getPropertyValue('--bt-'+name).trim()
  const card=blend(dark?'#191919':'#ffffff',token('main'))
  const foreground=blend(card,token('ink')||(dark?'white':'black'))
  return {mode:dark?'dark':'light',colors:{card,foreground,mutedForeground:blend(card,foreground,.68),
    accent:blend(card,token('accent'),dark ? .29 : .13),secondary:blend(card,foreground,.09),
    muted:blend(card,foreground,.045),destructiveFill:blend(card,token('danger'),.3),
    destructiveForeground:foreground}}
}

function dispose(){
  frame?.remove()
  frame=null
}

async function sandbox(signal){
  if(frame?.isConnected)return frame
  const result=await call('reply-pages',{op:'diagram-viewer'},signal)
  const url=new URL(result.url)
  if(url.origin!=='http://127.0.0.1:'+url.port||!url.port||url.username||url.password||
     !/^\/viewer\/[a-zA-Z0-9_-]{32}\/diagram$/.test(url.pathname)||url.search||url.hash)
    throw Error('Diagram renderer unavailable')
  signal.throwIfAborted()
  const el=document.createElement('iframe')
  el.setAttribute('sandbox','allow-scripts')
  el.setAttribute('aria-hidden','true')
  el.allow="camera 'none'; microphone 'none'; geolocation 'none'; clipboard-read 'none'; clipboard-write 'none'"
  el.tabIndex=-1
  el.inert=true
  el.referrerPolicy='no-referrer'
  el.className='hv-diagram-measure'
  frame=el
  // An iframe load also fires for an HTTP error page. Wait for the
  // hash-pinned script in this exact opaque frame before sending source.
  await new Promise((resolve,reject)=>{
    const ready=event=>{
      if(event.source!==el.contentWindow||event.origin!=='null'||event.data!=='hivebot:diagram-ready')return
      window.removeEventListener('message',ready)
      resolve()
    }
    window.addEventListener('message',ready,{signal})
    signal.addEventListener('abort',()=>reject(signal.reason),{once:true})
    el.onerror=reject
    el.src=url.href
    document.body.append(el)
  })
  return el
}

// Keep the opaque frame out of the conversation. Send only source + palette
// over a one-use channel, never user markup, JS callbacks or a desktop API.
function render(source,theme,stale){
  const run=async()=>{
    if(stale())return null
    clearTimeout(idle)
    const ctl=new AbortController()
    const {port1,port2}=new MessageChannel()
    let timer
    try{
      const work=async()=>{
        const el=await sandbox(ctl.signal)
        ctl.signal.throwIfAborted()
        if(stale())return null
        return new Promise((resolve,reject)=>{
          port1.onmessage=e=>resolve(e.data)
          port1.onmessageerror=reject
          el.contentWindow.postMessage({source,theme},'*',[port2])
        })
      }
      const svg=await Promise.race([work(),new Promise((_,reject)=>{
        timer=setTimeout(()=>reject(Error('Diagram timeout')),18000)
      })])
      if(typeof svg!=='string'||svg.length>8_000_000)return null
      const image=mermaidSvgImage(svg)
      return image&&Number.isFinite(image.width)&&Number.isFinite(image.height)?image:null
    }catch(error){
      dispose()
      throw error
    }finally{
      clearTimeout(timer)
      ctl.abort()
      port1.close()
      port2.close()
      idle=setTimeout(dispose,45000)
    }
  }
  serial=serial.then(run,run)
  return serial
}

export function ChatDiagram({source,writeClipboard,children}){
  const card=useRef(null),timer=useRef(null)
  const [near,activate]=useState(false)
  const [theme,setTheme]=useState(()=>JSON.stringify(palette()))
  const [image,show]=useState(null),[raw,toggle]=useState(false)
  const [copy,setCopy]=useState(''),[failed,fail]=useState(false),[attempt,retry]=useState(0)
  useEffect(()=>{
    const observer=new IntersectionObserver(([entry])=>{
      if(entry.isIntersecting){activate(true);observer.disconnect()}
    },{rootMargin:'200px'})
    observer.observe(card.current)
    const changes=new MutationObserver(()=>setTheme(JSON.stringify(palette())))
    changes.observe(document.body,{attributes:true,attributeFilter:['data-ds-dark-theme','style','class']})
    return ()=>{changes.disconnect();observer.disconnect();clearTimeout(timer.current)}
  },[])
  useEffect(()=>{
    if(!near||!source||source.length>limit)return
    let stale=false
    fail(false)
    render(source,JSON.parse(theme),()=>stale).then(value=>{
      if(!stale)show(value)
    },()=>{if(!stale){show(null);fail(true)}})
    return ()=>{stale=true}
  },[source,theme,near,attempt])
  const doCopy=async()=>{
    let ok=false
    try{ok=await writeClipboard(source)}catch{}
    clearTimeout(timer.current)
    setCopy(ok?'done':'manual')
    if(ok)timer.current=setTimeout(()=>setCopy(''),1700)
  }
  const button=(name,Icon,onClick,pressed)=>h('button',{type:'button',className:'bt-icon-btn',
    title:name,'aria-label':name,'aria-pressed':pressed,onClick},h(Icon))
  const label=copy==='done'?local('Copied','已复制'):local('Copy diagram source','复制图示源码')
  return h('div',{className:'hv-diagram',ref:card},
    !image?children:h('div',{className:'hv-diagram-box'},
      h('div',{className:'hv-diagram-bar'},
        h('span',{role:'status'},copy==='done'?label:'Mermaid'),
        button(raw?local('Show diagram','查看图示'):local('Show source','查看源码'),CodeIcon,()=>toggle(!raw),raw),
        button(label,copy==='done'?CheckIcon:CopyIcon,doCopy)),
      copy==='manual'?h('label',null,local('Select and copy manually','请选择并手动复制'),
        h('textarea',{value:source,readOnly:true,onFocus:e=>e.target.select()})):null,
      raw?children:h('figure',{tabIndex:0,'aria-label':image.alt},
        h('img',{...image,alt:image.alt==='Diagram'?local('Diagram','图示'):image.alt,
          style:{'--hv-graphic-width':image.width+'px'},onError:()=>{show(null);fail(true)}}))),
    failed?h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>retry(n=>n+1)},
      local('Retry diagram','重试绘图')):null)
}
