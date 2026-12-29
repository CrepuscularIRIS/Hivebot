// Translate a point into an image-local crop, independent of monitor offsets and DPI.
export function region(width,height,x,y) {
  if (![width,height,x,y].every(Number.isFinite) || width < 1 || height < 1) throw Error('Invalid display')
  const clamp=(n,max)=>Math.min(max,Math.max(0,Math.round(n)))
  const px=clamp(x*width,width-1), py=clamp(y*height,height-1)
  const w=Math.min(width,640),h=Math.min(height,360)
  const left=clamp(px-w/2,width-w),top=clamp(py-h/2,height-h)
  return {left,top,w,h,x:px-left,y:py-top}
}

export function pointPicker({Menu,desktopCapturer,screen,fromWindow,windowOf,chinese}) {
  let pending=false
  return async event=>{
    if(pending || !fromWindow(event)) return null
    const win=windowOf()
    const valid=()=>win && win===windowOf() && !win.isDestroyed() && win.isVisible() && !win.isMinimized() && fromWindow(event)
    if(!valid() || !win.isFocused())return null
    pending=true
    try {
      const displays=screen.getAllDisplays()
      const chosen=await new Promise(resolve=>{
        let pick=null
        const menu=Menu.buildFromTemplate([
          {label:chinese?'截取一个屏幕，仅在本机选点':'Capture one display to mark a point locally',enabled:false},
          {label:chinese?'取消':'Cancel',click:()=>{pick=null}},
          {type:'separator'},
          ...displays.map((d,i)=>({label:(chinese?'屏幕 ':'Display ')+(i+1)+' · '+d.bounds.width+' × '+d.bounds.height+
              (d.id===screen.getPrimaryDisplay().id?(chinese?'（主屏）':' (primary)'):''),
            click:()=>{pick=d}}))
        ])
        menu.popup({window:win,callback:()=>resolve(pick)})
      })
      if(!chosen||!valid())return null
      const sig=ds=>JSON.stringify(ds.map(d=>[d.id,d.bounds,d.scaleFactor]))
      if(sig(displays)!==sig(screen.getAllDisplays()))return null
      const ratio=Math.min(chosen.scaleFactor,2560/Math.max(chosen.bounds.width,chosen.bounds.height))
      const sources=await desktopCapturer.getSources({types:['screen'],thumbnailSize:{
        width:Math.round(chosen.bounds.width*ratio),height:Math.round(chosen.bounds.height*ratio)}})
      if(!valid()||sig(displays)!==sig(screen.getAllDisplays()))return null
      const matches=sources.filter(s=>s.id.startsWith('screen:')&&(s.display_id===String(chosen.id)||
        (!s.display_id&&displays.length===1&&sources.length===1)))
      if(matches.length!==1||matches[0].thumbnail.isEmpty())return null
      return matches[0].thumbnail.toDataURL()
    } catch {return null}
    finally {pending=false}
  }
}

// Use exactly the window approved by Native's preview picker. The stream is
// never retained for review and failure must not fall back to a full screen.
export async function windowFrame(signal,{navigator,document}=globalThis) {
  if(signal.aborted||document.hidden)return null
  const stream=await navigator.mediaDevices.getDisplayMedia({video:true,audio:false})
  let video,timer,rejectWait
  const stop=()=>rejectWait?.(new Error('Capture interrupted'))
  try {
    const tracks=stream.getTracks()
    if(signal.aborted||document.hidden)return null
    if(tracks.length!==1||tracks[0].kind!=='video'||tracks[0].readyState!=='live')throw Error('Window unavailable')
    const track=tracks[0]
    video=document.createElement('video')
    video.muted=true
    video.playsInline=true
    video.srcObject=stream
    const interrupted=new Promise((_,reject)=>{rejectWait=reject})
    signal.addEventListener('abort',stop,{once:true})
    track.addEventListener('ended',stop,{once:true})
    timer=setTimeout(stop,8000)
    await Promise.race([video.play(),interrupted])
    if(signal.aborted||document.hidden)return null
    if(!video.videoWidth||!video.videoHeight||track.readyState!=='live'||video.readyState<2)throw Error('No frame')
    const scale=Math.min(1,2560/Math.max(video.videoWidth,video.videoHeight))
    const canvas=document.createElement('canvas')
    canvas.width=Math.max(1,Math.round(video.videoWidth*scale))
    canvas.height=Math.max(1,Math.round(video.videoHeight*scale))
    canvas.getContext('2d').drawImage(video,0,0,canvas.width,canvas.height)
    return canvas.toDataURL('image/png')
  } finally {
    clearTimeout(timer)
    signal.removeEventListener('abort',stop)
    for(const track of stream.getTracks()){
      track.removeEventListener('ended',stop)
      track.stop()
    }
    if(video)video.srcObject=null
  }
}
