import {test} from 'node:test'
import assert from 'node:assert/strict'
import {region,pointPicker} from './point.mjs'

test('map normalized display coordinates to a bounded crop',()=>{
  assert.deepEqual(region(2560,1440,.5,.5),{left:960,top:540,w:640,h:360,x:320,y:180})
  assert.deepEqual(region(1600,900,1,1),{left:960,top:540,w:640,h:360,x:639,y:359})
  assert.deepEqual(region(300,240,-1,0),{left:0,top:0,w:300,h:240,x:0,y:0})
  assert.throws(()=>region(0,0,0,1))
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
