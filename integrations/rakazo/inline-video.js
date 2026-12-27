import {createElement as h,Fragment,useRef,useEffect,useState} from 'react'
import {artifactPreviewKind,useArtifactPlayback} from './upstream/playback.mjs'
import {fileChunks} from '../shared/file-chunks.js'
import {presentedFileTarget} from './file-target.js'
import {clipBytes,isClip} from './video-bytes.mjs'
import {call} from './api.js'
import {language} from './i18n.js'
import {attachmentCard} from './chat-files.js'
import {DownloadIcon} from './icons.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
export function userAttachment(sessionId,file){
  if(!globalThis.dsBotApp?.localDesk||!sessionId||!file?.attachmentId)return null
  const target={sessionId,attachmentId:file.attachmentId}
  if(!isClip(file,artifactPreviewKind))return attachmentCard(target,file)
  return h(ChatVideo,{key:JSON.stringify(target),target,name:file.name,preload:true})
}

// Presented files can change on disk. Don't read one until the user asks.
// Keep the DS-Bot file row, including its open, reveal and save actions.
export function withPreviews(items,rows){
  if(!globalThis.dsBotApp?.localDesk)return rows
  const clips=[]
  for(const item of items){
    const target=item.target??presentedFileTarget(item.actionUrl)
    if(!target)continue
    const card=isClip(item,artifactPreviewKind)
      ?h(ChatVideo,{key:JSON.stringify(target),target,name:item.name})
      :attachmentCard(target,item,true)
    if(card)clips.push(card)
  }
  return clips.length?h(Fragment,null,clips,rows):rows
}

function save(url,name){
  const link=Object.assign(document.createElement('a'),{href:url,download:name})
  document.body.append(link)
  try{link.click()}finally{link.remove()}
}

function icon(d){
  return h('svg',{viewBox:'0 0 20 20',width:20,height:20,fill:'none',stroke:'currentColor',
    strokeWidth:1.6,strokeLinejoin:'round',strokeLinecap:'round','aria-hidden':true},h('path',{d}))
}

function button(label,onClick,child,disabled=false){
  return h('button',{type:'button',className:'bt-soft bt-soft-sm','aria-label':label,title:label,onClick,disabled},child)
}

function ChatVideo({name,target,preload}){
  const frame=useRef(null),video=useRef(null),pending=useRef(false),download=useRef(null)
  const [requested,request]=useState(false)
  const [saving,setSaving]=useState(false)
  const [error,setError]=useState(false)
  const read=signal=>clipBytes(fileChunks((ep,body)=>call(ep,body,signal),target,{signal}),signal)
  const {state,loadMedia,playbackFailed}=useArtifactPlayback({target:read,mimeType:'video/mp4'})
  const ready=state.status==='ready',controls=requested&&ready
  const hidden=()=>document.hidden||!frame.current?.getClientRects().length
  useEffect(()=>{
    const stop=()=>{
      pending.current=false
      video.current?.pause()
    }
    const check=()=>{if(hidden())stop()}
    const observer=new IntersectionObserver(([entry])=>{
      if(!entry.isIntersecting){check();return}
      if(preload&&!download.current)void loadMedia()
      observer.disconnect()
    },{rootMargin:'240px'})
    observer.observe(frame.current)
    const size=new ResizeObserver(check)
    size.observe(frame.current)
    document.addEventListener('visibilitychange',check)
    window.addEventListener('pagehide',stop)
    return ()=>{
      stop()
      download.current?.abort()
      observer.disconnect()
      size.disconnect()
      document.removeEventListener('visibilitychange',check)
      window.removeEventListener('pagehide',stop)
    }
  },[])
  function start(player){
    pending.current=false
    if(!player||hidden())return
    void player.play().catch(e=>{
      if(e.name!=='AbortError'&&player===video.current)playbackFailed()
    })
  }
  useEffect(()=>{
    if(controls&&pending.current)start(video.current)
  },[controls])
  useEffect(()=>{
    if(!ready)return
    const player=video.current
    return ()=>player?.pause()
  },[ready])
  function play(){
    setError(false)
    request(true)
    if(ready)start(video.current)
    else{
      pending.current=true
      void loadMedia()
    }
  }
  function fullscreen(){
    const player=video.current
    play()
    if(player){
      player.controls=true
      void player.requestFullscreen?.().catch(()=>{})
    }
  }
  async function downloadFile(){
    if(ready)return save(state.src,name)
    const controller=download.current=new AbortController()
    setSaving(true)
    setError(false)
    try{
      const bytes=await read(controller.signal)
      controller.signal.throwIfAborted()
      const url=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'}))
      try{save(url,name)}finally{setTimeout(()=>URL.revokeObjectURL(url),10000)}
    }catch{
      if(!controller.signal.aborted)setError(true)
    }finally{
      download.current=null
      if(!controller.signal.aborted)setSaving(false)
    }
  }
  return h('div',{className:'hv-clip'},
    h('div',{className:'hv-clip-screen',ref:frame},
      ready&&h('video',{ref:video,src:state.src,controls,playsInline:true,preload:'auto',
        'aria-label':name,'aria-hidden':!controls||undefined,onError:playbackFailed}),
      !controls&&(requested&&state.status==='loading'
        ?h('span',{role:'status'},l('Loading preview…','正在加载预览…'))
        :button(l('Play ','播放 ')+name,play,icon('M6 3.5 16.5 10 6 16.5Z'),saving)),
      h('div',{className:'hv-clip-tools'},
        ready&&!controls&&button(l('Fullscreen','全屏'),fullscreen,icon('M3 8V3H8 M12 3H17V8 M17 12V17H12 M8 17H3V12')),
        button(l('Download ','下载 ')+name,downloadFile,h(DownloadIcon),saving||state.status==='loading'))),
    h('div',{className:'hv-clip-caption',title:name},name),
    (error||state.status==='error')&&h('div',{role:'alert'},
      error?l('Could not save this file.','无法保存文件。'):l('Could not play that clip. Try again or download the file.','视频播放失败。请重试或下载文件。')))
}
