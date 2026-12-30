import {test} from 'node:test'
import assert from 'node:assert/strict'
import {region,imageRegion,pointPicker,windowFrame} from './point.mjs'

test('map normalized display coordinates to a bounded crop',()=>{
  assert.deepEqual(region(2560,1440,.5,.5),{left:960,top:540,w:640,h:360,x:320,y:180})
  assert.deepEqual(region(1600,900,1,1),{left:960,top:540,w:640,h:360,x:639,y:359})
  assert.deepEqual(region(300,240,-1,0),{left:0,top:0,w:300,h:240,x:0,y:0})
  assert.throws(()=>region(0,0,0,1))
})

test('map the displayed pixels only, including fractional DPI and portrait screens',()=>{
  const box={left:-716.5,top:32.25,width:800,height:600}
  assert.equal(imageRegion(2560,1440,box,-315,40),null)
  assert.equal(imageRegion(1440,2560,box,-700,100),null)
  assert.deepEqual(imageRegion(2560,1440,box,-316.5,332.25),region(2560,1440,.5,.5))
  assert.deepEqual(imageRegion(1440,2560,box,-316.5,332.25),region(1440,2560,.5,.5))
  assert.deepEqual(imageRegion(2560,1440,box,83.4,557.2),region(2560,1440,1,1))
  assert.equal(imageRegion(0,0,box,-315,100),null)
})

test('only a foreground owner and unambiguous display selection release a frame',async()=>{
  for(const reason of ['ok','remote','hidden','cancel','ambiguous','changed','lost']){
    let captured=false
    const display={id:2,bounds:{x:-1500,y:-50,width:1500,height:900},scaleFactor:1.5}
    const screens=[{...display,id:1},display]
    const win={isDestroyed:()=>false,isVisible:()=>reason!=='hidden',isMinimized:()=>false,isFocused:()=>true}
    const pick=pointPicker({
      screen:{getAllDisplays:()=>reason==='changed'&&captured?[screens[0]]:screens,getPrimaryDisplay:()=>screens[0]},
      fromWindow:()=>reason!=='remote'&&!(reason==='lost'&&captured),windowOf:()=>win,
      Menu:{buildFromTemplate:items=>({popup:({callback})=>{if(reason!=='cancel')items.at(-1).click(); callback()}})},
      desktopCapturer:{getSources:async ({thumbnailSize})=>{
        assert.deepEqual(thumbnailSize,{width:2250,height:1350})
        captured=true
        return screens.map(d=>({id:'screen:'+d.id+':0',display_id:reason==='ambiguous'?'':String(d.id),
          thumbnail:{isEmpty:()=>false,toDataURL:()=>String(d.id)}}))
      }}
    })
    assert.equal(await pick({}),reason==='ok'?'2':null)
    if(['cancel','remote','hidden'].includes(reason))assert.equal(captured,false)
  }
})

function fakeWindow(){
  const track=Object.assign(new EventTarget(),{
    kind:'video',readyState:'live',stop(){this.readyState='ended'},
  })
  const video={videoWidth:5120,videoHeight:2880,readyState:3,play:async()=>{}}
  const canvas={
    draws:0,getContext:()=>({drawImage:(v,...args)=>{
      assert.equal(v,video)
      assert.deepEqual(args,[0,0,2560,1440])
      canvas.draws++
    }}),toDataURL:()=> 'fixture',
  }
  const stream={getTracks:()=>[track]}
  const document={hidden:false,createElement:name=>({video,canvas})[name]}
  const mediaDevices={getDisplayMedia:async opts=>{
    assert.deepEqual(opts,{video:true,audio:false})
    return stream
  }}
  return {track,video,canvas,stream,document,navigator:{mediaDevices}}
}

test('window snapshot releases the stream before review and limits high-DPI pixel size',async()=>{
  const f=fakeWindow()
  assert.equal(await windowFrame(new AbortController().signal,f),'fixture')
  assert.equal(f.track.readyState,'ended')
  assert.equal(f.video.srcObject,null)
  assert.equal(f.canvas.draws,1)
})

test('discard late picker grants, abort a stalled frame, and stop all tracks on capture failures',async()=>{
  for(const reason of ['late','hidden','abort','closed','play','audio','empty']){
    const f=fakeWindow()
    const controller=new AbortController()
    const extra={kind:'audio',stop(){this.ended=true},removeEventListener(){}}
    if(reason==='audio')f.stream.getTracks=()=>[f.track,extra]
    if(reason==='empty')f.video.videoWidth=0
    if(reason==='play')f.video.play=async()=>{throw Error('Unavailable')}
    if(reason==='abort'||reason==='closed')f.video.play=()=>new Promise(()=>{})
    const frame=windowFrame(controller.signal,f)
    if(reason==='late')controller.abort()
    if(reason==='hidden')f.document.hidden=true
    if(reason==='abort'||reason==='closed'){
      await Promise.resolve()
      assert.equal(f.video.srcObject,f.stream)
      if(reason==='abort')controller.abort()
      else f.track.dispatchEvent(new Event('ended'))
    }
    if(reason==='late'||reason==='hidden')assert.equal(await frame,null)
    else await assert.rejects(frame)
    assert.equal(f.track.readyState,'ended')
    assert.equal(f.canvas.draws,0)
    assert.ok(!f.video.srcObject)
    if(reason==='audio')assert.equal(extra.ended,true)
  }
})

function displayCase({onSelect=()=>{},onCapture=()=>{},duplicate=false}={}){
  const display={id:2,bounds:{x:-1600,y:-80,width:1600,height:900},scaleFactor:1.5,rotation:0}
  const main={...display,id:1,bounds:{...display.bounds,x:0,y:0},scaleFactor:1}
  const state={focused:true,display,captures:0,reads:0,labels:[]}
  const screens=[main,duplicate?{...display,id:1}:display]
  const win={isDestroyed:()=>false,isVisible:()=>true,isMinimized:()=>false,isFocused:()=>state.focused}
  const pick=pointPicker({
    screen:{getAllDisplays:()=>screens,getPrimaryDisplay:()=>main},
    fromWindow:()=>true,windowOf:()=>win,
    Menu:{buildFromTemplate:items=>({popup:({callback})=>{
      state.labels=items.slice(3).map(i=>i.label)
      items.at(-1).click()
      onSelect(state)
      callback()
    }})},
    desktopCapturer:{getSources:async ({thumbnailSize})=>{
      state.captures++
      state.request=thumbnailSize
      await onCapture(state)
      return [{id:'screen:2:0',display_id:'2',thumbnail:{
        isEmpty:()=>false,toDataURL:()=>{state.reads++;return 'selected'}
      }}]
    }}
  })
  return {state,pick}
}

test('display owner losing focus cancels before capture or before release',async()=>{
  for(const stage of ['onSelect','onCapture']){
    const {state,pick}=displayCase({[stage]:s=>{s.focused=false}})
    assert.equal(await pick({}),null,stage)
    assert.equal(state.reads,0)
    assert.equal(state.captures,stage==='onSelect'?0:1)
    state.focused=true
  }
})

test('mixed DPI displays are distinguishable and a moved, rotated or ambiguous display needs fresh consent',async()=>{
  const {state,pick}=displayCase()
  assert.equal(await pick({}),'selected')
  assert.deepEqual(state.request,{width:2400,height:1350})
  assert.match(state.labels[1],/150%/)
  assert.match(state.labels[1],/-1600/)
  for(const options of [
    {onSelect:s=>{s.display.bounds.x=40}},
    {onSelect:s=>{s.display.scaleFactor=1.25}},
    {onCapture:s=>{s.display.rotation=180}},
    {duplicate:true}
  ]){
    const run=displayCase(options)
    assert.equal(await run.pick({}),null)
    assert.equal(run.state.captures,options.onCapture?1:0)
    assert.equal(run.state.reads,0)
  }
})
