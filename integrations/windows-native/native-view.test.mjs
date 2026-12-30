import { strict as assert } from 'node:assert'
import test from 'node:test'
import { EventEmitter } from 'node:events'
import { installWindowPicker } from './native-view.mjs'

function harness() {
  const origin = 'http://127.0.0.1:4111'
  const frame = { url: origin + '/' }
  const selected = { id:'window:3:0',name:'Demo' }
  const request = { frame, securityOrigin:origin + '/', userGesture:true, videoRequested:true, audioRequested:false }
  const granted = []
  const h = { request, granted, selected, sources:[{id:'window:1:0',name:'Self'}, {id:'screen:2:0',name:'Desktop'}, selected] }
  const session = { setDisplayMediaRequestHandler:fn=>{h.send=opts=>fn({...request,...opts}, answer=>granted.push(answer))} }
  const win = h.win = Object.assign(new EventEmitter(), { isDestroyed:()=>false, isVisible:()=>!h.hidden, isFocused:()=>!h.blurred, isMinimized:()=>false, getMediaSourceId:()=>'window:1:0',
    webContents:Object.assign(new EventEmitter(), {session,mainFrame:frame,isDestroyed:()=>false}) })
  installWindowPicker({win, origin, desktopCapturer:{ getSources:async()=>h.blocked ?? h.sources },
    Menu:{buildFromTemplate:items=>({closePopup:()=>h.closed=true,popup:({callback})=>{h.items=items;h.finish=callback}})}})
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

const turn = () => new Promise(resolve => setImmediate(resolve))
test('hide, minimize, navigation and renderer loss retire pending menus even after the client returns', async () => {
  for (const event of ['hide','minimize','did-start-navigation','render-process-gone','closed']) {
    const h = harness()
    h.send()
    await turn()
    const finishOld = h.finish
    h.items.at(-1).click()
    if (event === 'did-start-navigation') h.win.webContents.emit(event, {}, h.request.frame.url, false, true)
    else if (event === 'render-process-gone') h.win.webContents.emit(event)
    else h.win.emit(event)
    assert.deepEqual(h.granted,[null],event)
    assert.equal(h.closed,true)
    h.send()
    await turn()
    await finishOld()
    assert.deepEqual(h.granted,[null])
    h.items.at(-1).click()
    await h.finish()
    assert.deepEqual(h.granted,[null,{video:h.selected}])
    assert.equal(h.win.listenerCount('hide'),0)
    assert.equal(h.win.webContents.listenerCount('did-start-navigation'),0)
  }
})
test('late enumeration after cancellation cannot overwrite a fresh picker',async()=>{
  const h=harness()
  let resume
  h.blocked=new Promise(r=>{resume=r})
  h.send()
  h.win.emit('hide')
  h.blocked=null
  h.send()
  await turn()
  const current=h.finish
  assert.equal(typeof current,'function')
  resume(h.sources)
  await turn()
  assert.equal(h.finish,current)
  h.items.at(-1).click()
  await current()
  assert.deepEqual(h.granted,[null,{video:h.selected}])
})
test('revalidation cannot grant an ambiguous or stale title after selection',async()=>{
  for (const named of ['Demo', 'Demo\n', 'Demo\u202e']) {
    const h=harness()
    h.send()
    await turn()
    h.items.at(-1).click()
    h.sources=[...h.sources,{id:'window:4:0',name:named}]
    await h.finish()
    assert.deepEqual(h.granted,[null],named)
  }
})
test('visually identical menu titles are not selectable alongside uniquely named windows',async()=>{
  const h=harness()
  h.sources.push({id:'window:4:0',name:'Demo'},{id:'window:5:0',name:'Other'})
  h.send()
  await turn()
  assert.equal(h.items.filter(i=>i.label==='Demo' && i.enabled!==false).length,0)
  h.items.find(i=>i.label==='Other').click()
  await h.finish()
  assert.deepEqual(h.granted,[{video:h.sources.at(-1)}])
})
test('only the requesting frame can cancel during final source validation',async()=>{
  const h=harness()
  h.send()
  await turn()
  h.items.at(-1).click()
  let resume
  h.blocked=new Promise(r=>{resume=r})
  const finish=h.finish()
  const notify=(frame,channel)=>h.win.webContents.emit('ipc-message',{senderFrame:frame},channel)
  notify({...h.request.frame},'hive:cancel-window-choice')
  notify(h.request.frame,'hive:other')
  assert.deepEqual(h.granted,[])
  notify(h.request.frame,'hive:cancel-window-choice')
  assert.deepEqual(h.granted,[null])
  assert.equal(h.win.webContents.listenerCount('ipc-message'),0)
  resume(h.sources)
  await finish
  assert.deepEqual(h.granted,[null])
})
test('stalled enumeration times out and permits a new request without timing out the open menu',async t=>{
  t.mock.timers.enable({apis:['setTimeout']})
  const h=harness()
  h.blocked=new Promise(()=>{})
  h.send()
  t.mock.timers.tick(15001)
  assert.deepEqual(h.granted,[null])
  h.blocked=null
  h.send()
  await turn()
  t.mock.timers.tick(60000)
  h.items.at(-1).click()
  await h.finish()
  assert.deepEqual(h.granted,[null,{video:h.selected}])
})
test('background requests and loss of focus during source checks never grant video',async()=>{
  for(const stage of ['request','first','final','refocused']){
    const h=harness()
    let resume
    const delay=()=>{h.blocked=new Promise(resolve=>{resume=resolve})}
    if(stage==='request')h.blurred=true
    if(stage==='first')delay()
    h.send()
    await turn()
    if(stage!=='request'){
      let finish
      if(stage!=='first'){
        h.items.at(-1).click()
        delay()
        finish=h.finish()
      }
      h.blurred=true
      if(stage==='refocused'){
        h.win.emit('blur')
        h.blurred=false
      }
      resume(h.sources)
      await finish
      await turn()
    }
    assert.deepEqual(h.granted,[null],stage)
    assert.equal(h.win.listenerCount('blur'),0)
  }
})
test('temporary focus transfer to the native menu is allowed while choosing',async()=>{
  const h=harness()
  h.send()
  await turn()
  h.blurred=true
  h.win.emit('blur')
  h.items.at(-1).click()
  const finish=h.finish()
  h.blurred=false
  await finish
  assert.deepEqual(h.granted,[{video:h.selected}])
})
