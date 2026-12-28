// Test-only Electron main. Run only on a disposable hosted Windows runner or
// the verified private Linux Xvfb pair. Keep all pixels in memory.
import {app,BrowserWindow,desktopCapturer,screen} from 'electron'
import {createServer} from 'node:http'
import {once} from 'node:events'
import {setTimeout as wait} from 'node:timers/promises'
import {randomUUID} from 'node:crypto'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import {writeFileSync} from 'node:fs'
import {installWindowPicker} from './native-view.mjs'
import {pointPicker,region} from './point.mjs'

const root=fileURLToPath(new URL('.',import.meta.url))
const ci=process.platform==='win32'&&process.env.GITHUB_ACTIONS==='true'&&process.env.HIVE_RUNNER==='github-hosted'
const privateTest=process.platform==='linux'&&process.env.HIVE_MEDIA_PAIR==='verified'&&
  /^\/tmp\/hive-replay\.\w+$/.test(process.env.HOME??'')&&/^:\d+$/.test(process.env.DISPLAY??'')&&
  process.env.DISPLAY!==process.env.INNER
if(!ci&&!privateTest)throw Error('Refusing workstation capture.')
const lines=[]
function log(value){
  lines.push(value)
  writeFileSync(join(root,'result.txt'),lines.join('\n')+'\n')
}
const timeout=setTimeout(()=>{log('FAIL timeout');app.exit(1)},45000)
let step='startup'
app.setPath('userData',join(root,'profile'))
app.on('window-all-closed',()=>{})
async function exercise(){
  await app.whenReady()
  const title='HiveMedia'+randomUUID()
  const http=createServer((_,response)=>{
    response.setHeader('Content-Type','text/html')
    response.end('<!doctype html><title>Test view</title><body style="background:#444"><video autoplay muted></video></body>')
  })
  http.listen(0,'127.0.0.1')
  await once(http,'listening')
  const origin='http://127.0.0.1:'+http.address().port
  const opts={width:320,height:230,frame:false,webPreferences:{sandbox:true,nodeIntegration:false,contextIsolation:true}}
  const target=new BrowserWindow({...opts,x:24,y:34,title,backgroundColor:'#ff0000'})
  await target.loadURL('data:text/html,'+encodeURIComponent('<title>'+title+'</title><body style="background:#ff0000">'))
  const win=new BrowserWindow({...opts,x:405,y:45})
  const run=code=>win.webContents.executeJavaScript(code,true)
  let selection='Cancel',selections=0
  // Only the OS menu choice is scripted. Exercise the unmodified production
  // handlers and real device enumeration, stream, pixels, and track teardown.
  const Menu={buildFromTemplate:items=>({popup:({callback})=>{
    const matched=items.filter(i=>selection==='screen'?i.label?.startsWith('Display 1 · '):i.label===selection)
    if(matched.length===1){
      selections++
      matched[0].click()
    }
    void callback()
  }})}
  installWindowPicker({win,origin,desktopCapturer,Menu,chinese:false})
  await win.loadURL(origin+'/')
  win.focus()
  await wait(900)
  const request=`(async()=>{
    try{
      const stream=await navigator.mediaDevices.getDisplayMedia({video:true,audio:false})
      document.querySelector('video').srcObject=stream
      return stream.getTracks().map(track=>track.kind).join(',')
    }catch(e){return e.name}
  })()`
  step='cancel'
  assert.notEqual(await run(request),'video')
  assert.equal(selections,1)
  log('PASS real window picker cancellation produced no stream')
  step='capture'
  selection=title
  assert.equal(await run(request),'video')
  assert.equal(selections,2)
  const read=async color=>{
    for(let i=0;i<60;i++){
      const ok=await run(`(()=>{
        const v=document.querySelector('video')
        if(!v.videoWidth||v.readyState<2)return false
        const c=document.createElement('canvas').getContext('2d')
        c.drawImage(v,0,0,8,8)
        const pixel=c.getImageData(4,4,1,1).data
        return pixel[${color}]>185 && pixel[${2-color}]<60
      })()`)
      if(ok)return
      await wait(100)
    }
    throw Error('Color not observed')
  }
  step='red'
  await read(0)
  step='blue'
  await target.webContents.executeJavaScript("document.body.style.background='#0000ff'")
  await read(2)
  log('PASS video only, first red then blue from a separate live window')
  step='fullscreen'
  const fullscreen=await run(`(async()=>{
    const v=document.querySelector('video')
    await v.requestFullscreen()
    const active=document.fullscreenElement===v
    await document.exitFullscreen()
    return active
  })()`)
  assert.equal(fullscreen,true)
  assert.equal(await run(`(()=>{
    const video=document.querySelector('video')
    const track=video.srcObject.getVideoTracks()[0]
    track.stop()
    video.srcObject=null
    return track.readyState
  })()`),'ended')
  log('PASS full screen, exit and video track ended')
  step='point'
  win.focus()
  await wait(750)
  const fromWindow=event=>event.sender===win.webContents
  const pick=pointPicker({Menu,desktopCapturer,screen,fromWindow,windowOf:()=>win,chinese:false})
  selection='Cancel'
  assert.equal(await pick({sender:win.webContents}),null)
  assert.equal(selections,3)
  selection='screen'
  assert.equal(await pick({sender:target.webContents}),null)
  const data=await pick({sender:win.webContents})
  assert.equal(selections,4)
  assert.ok(typeof data==='string'&&data.startsWith('data:image/png;base64,'))
  const [w,h]=Buffer.from(data.split(',')[1],'base64').subarray(16,24).toString('hex').match(/.{8}/g).map(x=>parseInt(x,16))
  assert.ok(w>0&&h>0)
  const r=region(w,h,1,1)
  assert.equal(r.left+r.w,w)
  assert.equal(r.top+r.h,h)
  log('PASS display cancel, wrong sender refused, actual '+w+'x'+h+' source, bottom-right crop bounded')
  http.close()
  log('PASS Electron '+process.versions.electron+' '+process.platform)
}
exercise().then(()=>{clearTimeout(timeout);app.exit(0)},error=>{
  log('FAIL '+step+' '+error.name)
  app.exit(1)
})
