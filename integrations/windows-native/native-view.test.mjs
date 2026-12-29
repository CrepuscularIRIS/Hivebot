import { strict as assert } from 'node:assert'
import test from 'node:test'
import { installWindowPicker } from './native-view.mjs'

function harness() {
  const origin = 'http://127.0.0.1:4111'
  const frame = { url: origin + '/' }
  const selected = { id:'window:3:0',name:'Demo' }
  const request = { frame, securityOrigin:origin + '/', userGesture:true, videoRequested:true, audioRequested:false }
  const granted = []
  const h = { request, granted, selected, sources:[{id:'window:1:0',name:'Self'}, {id:'screen:2:0',name:'Desktop'}, selected] }
  const session = { setDisplayMediaRequestHandler:fn=>{h.send=opts=>fn({...request,...opts}, answer=>granted.push(answer))} }
  const win = { isDestroyed:()=>false, isVisible:()=>!h.hidden, isMinimized:()=>false, getMediaSourceId:()=>'window:1:0',
    webContents:{session,mainFrame:frame,isDestroyed:()=>false} }
  installWindowPicker({win, origin, desktopCapturer:{ getSources:async()=>h.sources },
    Menu:{buildFromTemplate:items=>({popup:({callback})=>{h.items=items;h.finish=callback}})}})
  return h
}
test('reject non-gesture, audio, background, other origins and subframes',()=>{
  const h=harness()
  for(const bad of [{userGesture:false},{audioRequested:true},{securityOrigin:'http://127.0.0.1:41111'},{frame:{...h.request.frame}}]) h.send(bad)
  h.hidden=true
  h.send()
  assert.deepEqual(h.granted, Array(5).fill(null))
})
test('only the selected window after confirmation, no parallel grant',async()=>{
  const h=harness()
  h.send()
  h.send()
  await new Promise(resolve=>setImmediate(resolve))
  assert.equal(h.items.length,4)
  h.items.at(-1).click()
  await h.finish()
  assert.deepEqual(h.granted,[null,{video:h.selected}])
})
test('cancel, stale window and hidden client all deny capture',async()=>{
  for (const reason of ['cancel','renamed','hidden']) {
    const h=harness()
    h.send()
    await new Promise(resolve=>setImmediate(resolve))
    if(reason!=='cancel')h.items.at(-1).click()
    if(reason==='hidden')h.hidden=true
    if(reason==='renamed')h.sources=[{...h.selected,name:'Other'}]
    await h.finish()
    assert.deepEqual(h.granted,[null])
  }
})
