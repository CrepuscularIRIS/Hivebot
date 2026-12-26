// Compare the installed attachment exports with the contract shipped in the
// pinned Git tree. No live account, audio output, or desktop is needed.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
assert.match(readFileSync(resolve(process.argv[2],'pdfjs-LICENSE.txt'),'utf8'),/Apache License\s+Version 2\.0/)
assert.match(readFileSync(resolve(process.argv[2],'source.txt'),'utf8'),/PDF\.js 6\.5\.438/)
if(process.argv[3]){
  for(const [asset,expected] of Object.entries({
    'pdf.min.mjs':'3a88402882cfa3e7e72c2c9b5149f52f0f88baf1c5b62aa11a41abdbc2072440',
    'pdf.worker.min.mjs':'1e64c8240e54735ec5913b37acd5134747799cb8c6bb3777c70adbc01232d2aa',
    'LICENSE.txt':'0d542e0c8804e39aa7f37eb00da5a762149dc682d7829451287e11b938e94594'
  }))assert.equal(createHash('sha256').update(readFileSync(resolve(process.argv[3],asset))).digest('hex'),expected,asset)
  console.log('PASS original PDF.js 6.5.438 module, worker and license')
}
const url=pathToFileURL(resolve(process.argv[2],'attachments.mjs')).href
const {inferAttachmentMimeType:mime,artifactPreviewKind:kind,isAttachmentAudioMimeType:audio,
  formatSpeechRate:format,nextSpeechRate:next,speechRatePreference:pref,selectFilePreviewContents}=await import(url)
for(const [name,reported,expected] of [
  ['PREVIEW.MD','text/plain','text/markdown'],['table.csv','application/vnd.ms-excel','text/csv'],
  ['tab.tsv','','text/tab-separated-values'],['clip.wav','audio/x-wav','audio/wav'],
  ['clip.m4a','audio/aac','audio/mp4'],['archive.zip','application/x-zip-compressed','application/zip'],
  ['page.htm','','text/html'],['test.log','','text/plain'],['file.json','','application/json'],
  ['report.PDF','','application/pdf'],['demo.mp4','','video/mp4'],['raw.bin','',null],
])assert.equal(mime(name,reported),expected,name)
for(const suffix of ['mp3','m4a','ogg','wav'])assert.ok(audio(mime('voice.'+suffix)))
for(const suffix of ['zip','xlsx','pptx','docx','epub','mov','3gp'])assert.equal(kind(mime('file.'+suffix)),'none')
assert.equal(kind(mime('preview.md')),'markdown')
assert.equal(kind(mime('preview.json')),'text')
assert.equal(kind(mime('page.html')),'html')
assert.equal(kind(mime('report.pdf')),'pdf')
assert.equal(typeof selectFilePreviewContents,'function')
assert.equal(pref.parse('3'),1)
assert.equal(pref.serialize(1),null)
let speed=1
for(const label of ['1×','1.25×','1.5×','2×','1×']){
  assert.equal(format(speed),label)
  speed=next(speed)
}
const source=readFileSync(new URL('../../../integrations/rakazo/chat-rate.mjs',import.meta.url),'utf8')
const memory=new Map()
globalThis.localStorage={getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,v),removeItem:k=>memory.delete(k)}
const rate=await import('data:text/javascript;base64,'+Buffer.from(source.replace('./upstream/attachments.mjs',url)).toString('base64'))
const a={},b={}
const off=rate.bindAudioRate(a)
rate.advanceRate()
assert.equal(a.playbackRate,1.25)
assert.equal(memory.get(pref.key),'1.25')
off()
rate.bindAudioRate(b)
rate.advanceRate()
assert.equal(a.playbackRate,1.25)
assert.equal(b.defaultPlaybackRate,1.5)
rate.advanceRate()
rate.advanceRate()
assert.equal(memory.size,0)
console.log('PASS attachment MIME, previews, playback rate, shared updates and cleanup')
