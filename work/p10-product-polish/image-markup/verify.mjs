// Use the fixed Rakazo browser export, schema, SVG and render slot code.
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {readFileSync} from 'node:fs'
const dir=resolve(process.argv[2])
const require=createRequire(import.meta.url)
const host=require(resolve(dir,'image-render.cjs'))
// The geometry has no React dependency. The hook itself runs in the real UI replay.
const source=readFileSync(resolve(dir,'image-marks.mjs'),'utf8')
const noReact=source.replace(/import\{[^}]+\}from"react";/g,'')
assert.notEqual(source,noReact)
const ui=await import('data:text/javascript;base64,'+Buffer.from(noReact).toString('base64'))
assert.equal(ui.IMAGE_MARK_NOTE_MAX_LENGTH,500)
assert.deepEqual(ui.imageMarkPointAt(-8,220,500,200),[0,1])
assert.equal(ui.isMarkableImageMimeType('image/gif'),false)
const box={kind:'box',from:[.75,.75],to:[.25,.125]}
assert.deepEqual(ui.imageMarkBox(box),{x:.25,y:.125,width:.5,height:.625})
const pin={kind:'pin',at:[.5,.5]}
assert.equal(host.ImageMarksSchema.safeParse(Array(20).fill(pin)).success,true)
for(const list of [[],Array(21).fill(pin),[{...pin,at:[2,0]}],[{...pin,extra:1}],
  [{kind:'stroke',points:[[0,0]]}],[{kind:'stroke',points:Array(501).fill([0,0])}]]){
  assert.equal(host.ImageMarksSchema.safeParse(list).success,false)
}
const svg=host.imageMarkupSvg([box,pin],400,200)
assert.match(svg,/x="100" y="25" width="200" height="125"/)
assert.match(svg,/cx="200" cy="100"/)
console.log('PASS pinned browser coordinates, reverse box, pin, SVG, GIF, 20 marks, 500 points and 500-character note cap')
let release
const held=new Promise(resolve=>{release=resolve})
const jobs=Array.from({length:4},()=>host.withMarkupRenderSlot(()=>held))
let started=false
const abort=new AbortController()
const extra=host.withMarkupRenderSlot(()=>{started=true},abort.signal)
abort.abort()
await assert.rejects(extra,{name:'AbortError'})
release()
await Promise.all(jobs)
await host.withMarkupRenderSlot(()=>{})
assert.equal(started,false)
console.log('PASS original four concurrent slots, queued cancellation and release')
if(process.argv[3]){
  const {preparePair}=await import(pathToFileURL(resolve(process.argv[3],'image-markup.mjs')))
  const sharp=require(require.resolve('sharp',{paths:[dir]}))
  const bytes=await sharp({create:{width:400,height:200,channels:3,background:'white'}}).png().toBuffer()
  const owner={id:'owner'}
  const rt={botOf:()=>owner,chatOf:()=>'chat',teamWriteLease:()=>1,assertTeamWriteLease:()=>{},
    mobileEndpoint:async()=>({mime:'image/png',data:bytes.toString('base64')})}
  const staged=new Map()
  const items=await preparePair(rt,{id:owner.id,group:false,sessionId:'chat',name:'plan.png',
    artifactId:'sha256:'+'a'.repeat(64),marks:[box,pin]},staged,async item=>{
      const id=String(staged.size)
      staged.set(id,item)
      return {ok:true,value:{id}}
    })
  assert.deepEqual(items.images,['0','1'])
  assert.equal(staged.get('0').data,bytes.toString('base64'))
  const marked=Buffer.from(staged.get('1').data,'base64')
  const px=await sharp(marked).removeAlpha().raw().toBuffer()
  assert.deepEqual([...px.slice(0,3)],[255,255,255])
  const at=3*(100*400+300)
  assert.ok(px[at]>220&&px[at+1]<120&&px[at+2]<120)
  console.log('PASS DS-Bot sharp',sharp.versions.sharp,'unchanged original, white corner and red box edge in PNG')
}
