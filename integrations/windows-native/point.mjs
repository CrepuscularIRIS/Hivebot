// Translate a point into an image-local crop, independent of monitor offsets and DPI.
export function region(width,height,x,y) {
  if (![width,height,x,y].every(Number.isFinite) || width < 1 || height < 1) throw Error('Invalid display')
  const clamp=(n,max)=>Math.min(max,Math.max(0,Math.round(n)))
  const px=clamp(x*width,width-1), py=clamp(y*height,height-1)
  const w=Math.min(width,640),h=Math.min(height,360)
  const left=clamp(px-w/2,width-w),top=clamp(py-h/2,height-h)
  return {left,top,w,h,x:px-left,y:py-top}
}

// The preview uses object-fit: contain. Ignore clicks in any letterboxing,
// and translate fractional CSS pixels using the decoded frame, not OS DPI.
export function imageRegion(width,height,box,x,y) {
  if(![width,height,box.width,box.height,box.left,box.top,x,y].every(Number.isFinite) ||
     Math.min(width,height,box.width,box.height)<=0)return null
  const scale=Math.min(box.width/width,box.height/height)
  const w=width*scale,h=height*scale
  const px=x-box.left-(box.width-w)/2,py=y-box.top-(box.height-h)/2
  if(px<0||py<0||px>=w||py>=h)return null
  return region(width,height,px/w,py/h)
}

function layout(displays) {
  return JSON.stringify(displays.map(({id,bounds:b,scaleFactor,rotation})=>
    [id,b.x,b.y,b.width,b.height,scaleFactor,rotation]))
}

export function pointPicker({Menu,desktopCapturer,screen,fromWindow,windowOf,chinese}) {
  let pending=false
  return async event=>{
    if(pending || !fromWindow(event)) return null
    const win=windowOf()
    const valid=()=>win && win===windowOf() && !win.isDestroyed() && win.isVisible() &&
      !win.isMinimized() && win.isFocused() && fromWindow(event)
    if(!valid())return null
    pending=true
    try {
      const displays=screen.getAllDisplays()
      if(!displays.length || new Set(displays.map(d=>d.id)).size!==displays.length)return null
      const initial=layout(displays)
      const unchanged=()=>valid()&&initial===layout(screen.getAllDisplays())
      const primary=screen.getPrimaryDisplay().id
      const chosen=await new Promise(resolve=>{
        let pick=null
        const menu=Menu.buildFromTemplate([
          {label:chinese?'截取一个屏幕，仅在本机选点':'Capture one display to mark a point locally',enabled:false},
          {label:chinese?'取消':'Cancel',click:()=>{pick=null}},
          {type:'separator'},
          ...displays.map((d,i)=>({label:(chinese?'屏幕 ':'Display ')+(i+1)+' · '+d.bounds.width+' × '+d.bounds.height+
              ' · '+Math.round(d.scaleFactor*100)+'%'+
              (displays.length>1?' · ('+d.bounds.x+', '+d.bounds.y+')':'')+
              (d.id===primary?(chinese?'（主屏）':' (primary)'):''),
            click:()=>{pick=d}}))
        ])
        menu.popup({window:win,callback:()=>resolve(pick)})
      })
      if(!chosen||!unchanged())return null
      const ratio=Math.min(chosen.scaleFactor,2560/Math.max(chosen.bounds.width,chosen.bounds.height))
      const sources=await desktopCapturer.getSources({types:['screen'],thumbnailSize:{
        width:Math.round(chosen.bounds.width*ratio),height:Math.round(chosen.bounds.height*ratio)}})
      if(!unchanged())return null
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
