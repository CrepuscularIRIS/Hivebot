import {test} from 'node:test'
import assert from 'node:assert/strict'
import {win32, posix} from 'node:path'
import {projectImages} from './skip-image.mjs'

// Only the marker is stubbed here. skip-image/verify.mjs runs the upstream compiler.
for (const [os,base,path] of [['Windows','C:\\Work\\My Team',win32],['Linux','/tmp/My Team',posix]]) {
  test(os + ' relay hides the original path and OCR but keeps a namesake from another turn',()=>{
    const name='计划 1.png'
    const rpcId='message-A'
    const picture=key=>({type:'image',attachment:{name,attachmentId:'sha256:'+key.repeat(64)}})
    const a=picture('a'),b=picture('b')
    const file=x=>path.join(base,x.attachmentId.slice(7),name)
    const label=x=>JSON.stringify(x.name)
    const header=x=>'[Image '+label(x)+' (read-only copy saved at '+JSON.stringify(file(x))+'), read by OCR:]'
    const note=x=>header(x)+'\n'+x.attachmentId+'\n[End of image '+label(x)+']'
    const rt={roomOf:id=>id==='team'?{hiveSkipped:[{rpcId,attachmentId:a.attachment.attachmentId}]}:null}
    const source={role:'room',kind:'bot',roomId:'team',hiveImageOrigins:['message-B',rpcId]}
    const text=note(b.attachment)+'\n'+note(a.attachment)
    const msg={role:'user',source,content:[{type:'text',text},b,a]}
    const project=messages=>projectImages(rt,'member',messages,label,file,{skippedImageMarker:()=>'<skip>'})
    const [next]=project([msg])
    assert.equal(next.content[0].text,note(b.attachment)+'\n')
    assert.equal(next.content[1],b)
    assert.deepEqual(next.content[2],{type:'text',text:'<skip>'})
    assert.deepEqual(next.source.hiveImageOrigins,['message-B'])
    assert.equal(msg.content[0].text,text)
    assert.equal(project([next])[0],next)
    const other={...msg,source:{...source,roomId:'other'}}
    assert.equal(project([other])[0],other)
  })
}
