import {createElement as h,Fragment,lazy,Suspense,useEffect,useRef,useState,useSyncExternalStore} from 'react'
import {artifactPreviewKind,formatSpeechRate,inferAttachmentMimeType,isAttachmentAudioMimeType,selectFilePreviewContents} from './upstream/attachments.mjs'
import {useArtifactPlayback} from './upstream/playback.mjs'
import {advanceRate,bindAudioRate,currentRate,subscribeRate} from './chat-rate.mjs'
import {attachmentBytes,maxClip} from './video-bytes.mjs'
import {presentedFileTarget} from './file-target.js'
import {call} from './api.js'
import {fileChunks} from '../shared/file-chunks.js'
import {Dialog} from './ui/dialog.js'
import {CheckIcon,CopyIcon,CloseIcon,DownloadIcon,EyeIcon,FileIcon} from './icons.js'
import {fileSizeText,writeClipboard} from './dsh-primitives.js'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const previewable=kind=>['text','markdown','html','pdf'].includes(kind)
const failed=()=>l('Could not load this file.','文件加载失败。')
const loading=()=>h('span',{role:'status',className:'hv-file-loading','aria-label':l('Loading preview…','正在加载预览…')})
const icon=(title,onClick,Icon,extra)=>h('button',{type:'button',className:'bt-icon-btn',title,'aria-label':title,
  onClick,...extra},h(Icon))
const saveLabel=name=>l('Download ','下载 ')+name
const previewLabel=name=>l('Preview ','预览 ')+name

function describe(file){
  const reported=String(file.mediaType||file.mimeType||file.mime||'').split(';')[0].trim().toLowerCase()
  const mime=inferAttachmentMimeType(file.name,reported)||reported||'application/octet-stream'
  return {mime,kind:artifactPreviewKind(mime)}
}
export function attachmentCard(target,file,delivered=false){
  if(!file?.name||file.bytes>maxClip)return null
  const {mime,kind}=describe(file)
  const audio=isAttachmentAudioMimeType(mime)
  if(delivered&&!audio)return null
  return h(audio?AudioCard:FileCard,{key:JSON.stringify([target,file.name]),name:file.name,
    size:file.bytes,target,mime,kind})
}

// Add an action to the existing deliverable row. No second document card,
// no filesystem paths sent to the browser's download or preview API.
export function previewAction(item){
  if(!globalThis.dsBotApp?.localDesk||!item.name)return null
  const target=item.target??presentedFileTarget(item.actionUrl)
  const {kind,mime}=describe(item)
  if(!target||!previewable(kind))return null
  return {key:'preview',render:()=>h(FileCard,{key:JSON.stringify(target),target,name:item.name,mime,kind,compact:true})}
}

function read(target,signal){
  const stream=fileChunks((ep,body)=>call(ep,body,signal),target,{signal})
  return attachmentBytes(stream,signal,{allowEmpty:true})
}

function save(name,bytes){
  const url=URL.createObjectURL(new Blob([bytes],{type:'application/octet-stream'}))
  const link=Object.assign(document.createElement('a'),{download:name,href:url})
  document.body.append(link)
  try{link.click()}finally{link.remove();setTimeout(()=>URL.revokeObjectURL(url),10000)}
}

function useDownload(target,name){
  const [busy,setBusy]=useState(false)
  const [error,report]=useState(false)
  const pending=useRef(null)
  useEffect(()=>()=>pending.current?.abort(),[])
  async function download(bytes){
    if(pending.current)return
    const controller=pending.current=new AbortController()
    setBusy(true)
    report(false)
    try{
      const data=bytes??await read(target,controller.signal)
      controller.signal.throwIfAborted()
      save(name,data)
    }catch{
      if(!controller.signal.aborted)report(true)
    }finally{
      pending.current=null
      if(!controller.signal.aborted)setBusy(false)
    }
  }
  const warning=error&&h('div',{role:'alert'},l('Could not download '+name+'. Try again.','无法下载 '+name+'，请重试。'))
  return {busy,download,warning}
}

function AudioCard({target,mime,name}){
  const {busy,download,warning}=useDownload(target,name)
  const {state,loadMedia,playbackFailed}=useArtifactPlayback({target:signal=>read(target,signal),mimeType:mime})
  const rate=formatSpeechRate(useSyncExternalStore(subscribeRate,currentRate,currentRate))
  const ref=useRef(null)
  const ready=state.status==='ready',pending=state.status==='loading'
  useEffect(()=>{
    const audio=ref.current
    if(!audio)return
    const release=bindAudioRate(audio)
    const stop=()=>audio.pause()
    const check=()=>{if(document.hidden||!audio.getClientRects().length)stop()}
    const observer=new ResizeObserver(check)
    observer.observe(audio)
    window.addEventListener('pagehide',stop)
    document.addEventListener('visibilitychange',check)
    if(!document.hidden&&audio.getClientRects().length)
      void audio.play().catch(e=>{if(e.name==='NotSupportedError'&&ref.current===audio)playbackFailed()})
    return ()=>{
      stop()
      release()
      observer.disconnect()
      window.removeEventListener('pagehide',stop)
      document.removeEventListener('visibilitychange',check)
    }
  },[ready])
  return h('div',{className:'hv-voice-file'},
    h('div',{className:'hv-file-line'},
      !ready&&h('button',{type:'button',className:'bt-soft bt-soft-sm','aria-label':l('Play ','播放 ')+name,
        disabled:pending,'aria-busy':pending,onClick:()=>void loadMedia()},
        pending?loading():h('svg',{width:16,height:16,viewBox:'0 0 20 20','aria-hidden':true},
          h('path',{d:'M6 3.5 16.5 10 6 16.5Z',fill:'currentColor'}))),
      h('span',{title:name,className:'hv-file-title'},name),
      h('button',{type:'button',className:'bt-soft bt-soft-sm','aria-label':l('Playback speed: ','播放速度：')+rate,onClick:advanceRate},rate),
      icon(saveLabel(name),()=>download(),DownloadIcon,{disabled:busy})),
    ready&&h('audio',{ref,src:state.src,preload:'metadata',controls:true,controlsList:'noplaybackrate',
      'aria-label':name,onError:playbackFailed}),
    state.status==='error'&&h('div',{role:'alert'},failed()),warning)
}

function FileCard({target,name,size,kind,compact}){
  const [open,show]=useState(false)
  const {busy,download,warning}=useDownload(target,name)
  const allowed=previewable(kind)
  const title=allowed?previewLabel(name):saveLabel(name)
  const action=()=>allowed?show(true):download()
  return h(Fragment,null,
    compact?icon(title,action,EyeIcon):h('div',{className:'hv-file-card'},
      h('div',{className:'bt-ufile'},
        h('button',{type:'button',title,'aria-label':title,'data-message-attachment':'',
          disabled:!allowed&&busy,className:'hv-file-main',onClick:action},
          h('span',{className:'dsb-ufile-icon','aria-hidden':true},h(FileIcon)),
          h('span',{className:'bt-ufile-text'},h('span',{className:'bt-ufile-name'},name),
            h('span',{className:'bt-ufile-meta'},[name.split('.').pop().toUpperCase().slice(0,8),fileSizeText(size)].filter(Boolean).join(' · ')))),
        allowed&&icon(saveLabel(name),()=>download(),DownloadIcon,{disabled:busy})),
      warning),
    open&&h(Preview,{target,name,kind,close:()=>show(false)}))
}

function Preview({target,name,kind,close}){
  const [Content]=useState(()=>lazy(()=>import('./chat-file-content.js')))
  const closeRef=useRef(null),body=useRef(null),timer=useRef(null)
  const [state,set]=useState(null)
  const [attempt,retry]=useState(0)
  const [copied,mark]=useState(null)
  const {busy,download,warning}=useDownload(target,name)
  useEffect(()=>{
    const controller=new AbortController()
    read(target,controller.signal).then(bytes=>{
      if(controller.signal.aborted)return
      if(kind==='pdf'){set({bytes});return}
      try{set({bytes,text:new TextDecoder('utf-8',{fatal:true}).decode(bytes)})}
      catch{set({bytes,error:l('This file is not valid UTF-8 text.','该文件不是有效的 UTF-8 文本。')})}
    },()=>{if(!controller.signal.aborted)set({error:failed()})})
    return ()=>{controller.abort();clearTimeout(timer.current)}
  },[attempt])
  const canCopy=state?.text!==undefined&&(kind==='text'||kind==='markdown')
  async function copy(){
    const ok=await writeClipboard(state.text).catch(()=>false)
    if(!body.current)return
    mark(ok)
    clearTimeout(timer.current)
    timer.current=setTimeout(()=>mark(null),2500)
  }
  return h(Dialog,{portal:true,label:name,onClose:close,focusTrap:true,initialFocusRef:closeRef,
    width:'min(960px,94vw)',height:'min(900px,88vh)',className:'hv-file-dialog',
    onKeyDownCapture:e=>selectFilePreviewContents(e,body.current?.querySelector('[data-file-preview-body]'))},
    h('div',{className:'bt-ui-dialog-head hv-file-line'},
      h('h2',{className:'bt-ui-dialog-title hv-file-title',title:name},name),
      canCopy&&icon(copied?l('Copied','已复制'):l('Copy ','复制 ')+name,copy,copied?CheckIcon:CopyIcon),
      icon(saveLabel(name),()=>download(state?.bytes),DownloadIcon,{disabled:busy||!state}),
      icon(l('Close preview','关闭预览'),close,CloseIcon,{ref:closeRef})),
    warning,
    copied===false&&h('textarea',{readOnly:true,value:state.text,'aria-label':l('Select and copy','选择并复制'),onFocus:e=>e.target.select()}),
    h('div',{ref:body,className:'hv-file-body'},
      !state?loading():state.error?h('div',{role:'alert'},state.error,
        !state.bytes&&h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>{set(null);retry(n=>n+1)}},l('Retry','重试'))):
        h(Suspense,{fallback:loading()},h(Content,{name,kind,close,...state}))))
}
