import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {get} from 'node:http'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import {pageKit} from '../../../integrations/rakazo/page-kit.mjs'

const dir=resolve(process.argv[2])
const base=pathToFileURL(dir+'/')
const k=await import(new URL('markdown-flow.mjs',base))
const hash=s=>'sha256-'+createHash('sha256').update(s).digest('base64')
assert.equal(k.isMermaidFence('Mermaid title="workflow"'),true)
assert.equal(k.isMermaidFence('mermaid2'),false)
assert.equal(k.isProseFence('TEXT','Dear Ana,\nשלום לצוות.'),true)
assert.equal(k.isProseFence('txt','+---+---+\n| A | B |'),false)
assert.equal(k.isProseFence('ts','Hello.'),false)
for(const [source,expected] of [
  ['```mermaid\nA',false],['````mermaid\nA\n```',false],
  ['```mermaid\nA\n\x7e\x7e\x7e',false],['```mermaid\nA\n> ```',true],
  ['\x7e\x7e\x7emermaid\nA\n \x7e\x7e\x7e\x7e',true]
]){
  const block={position:{start:{offset:2},end:{offset:source.length+2}}}
  assert.equal(k.closedFence(block,'> '+source+'\n```'),expected)
}
const para=value=>({tagName:'p',children:[{type:'text',value}]})
const quote={tagName:'blockquote',children:[para('اقتباس عربي.'),para('English.')]}
const item={tagName:'li',children:[para('عنصر عربي.'),para('English continuation.')]}
k.applyDirections({children:[quote,item]})
for(const parent of [quote,item]){
  assert.equal(parent.children[0].properties['data-flow'],'rtl')
  assert.equal(parent.children[1].properties['data-flow'],undefined)
}
assert.equal(k.majorityDirection('API لتثبيت الحزم.'),'rtl')
console.log('PASS actual opening/closing markers, quote offsets, prose vs ASCII drawing and mixed directions')

const image=k.mermaidSvgImage('<svg width="100%" viewBox="-2 -1 320.2 121"><title>Review &amp; ship</title></svg>')
assert.equal(image.alt,'Review & ship')
assert.equal(image.width,321)
assert.match(decodeURIComponent(image.src),/width="320.2" height="121"/)
assert.equal(k.mermaidSvgImage('<svg/>'),undefined)
for(const mode of ['light','dark']){
  const cfg=k.chatMermaidConfig({},mode)
  assert.equal(cfg.securityLevel,'strict')
  assert.ok(!cfg.htmlLabels&&!cfg.flowchart.htmlLabels&&!cfg.startOnLoad)
  for(const key of ['securityLevel','htmlLabels','themeCSS','fontFamily','altFontFamily','maxEdges','secure'])
    assert.ok(cfg.secure.includes(key))
}
console.log('PASS pinned SVG sizing, title and strict config for both modes')

const request=(url,headers={})=>new Promise((resolve,reject)=>{
  get(url,{headers},res=>{
    let text=''
    res.setEncoding('utf8')
    res.on('data',chunk=>text+=chunk)
    res.on('end',()=>resolve({text,status:res.statusCode,csp:res.headers['content-security-policy']}))
  }).on('error',reject)
})
const kit=pageKit(base)
try{
  const {url}=await kit.diagram()
  const headers={'sec-fetch-dest':'iframe'}
  assert.equal(new URL(url).hostname,'127.0.0.1')
  assert.equal((await request(url)).status,404)
  assert.equal((await request(url+'?q=1',headers)).status,404)
  assert.equal((await request(url,{...headers,host:'invalid.test'})).status,404)
  const {status,text,csp}=await request(url,headers)
  assert.equal(status,200)
  assert.equal(hash(text),k.diagramIntegrity)
  const script=text.match(/<script>([\s\S]+)<\/script>$/)[1]
  assert.ok(csp.includes("script-src '"+hash(script)+"'"))
  assert.match(csp,/sandbox allow-scripts;/)
  assert.match(csp,/default-src 'none'/)
  assert.match(csp,/connect-src 'none'/)
  assert.equal(csp.includes('allow-same-origin'),false)
  const notice=readFileSync(resolve(dir,'third-party.txt'),'utf8')
  assert.match(notice,/mermaid 11\.17\.2 MIT/)
  assert.match(notice,/Copyright .*Wilson Page/)
  console.log('PASS opaque loopback frame only, host/path/destination checks, immutable script and file hashes, notices')
}finally{kit.dispose()}
await assert.rejects(kit.diagram())
