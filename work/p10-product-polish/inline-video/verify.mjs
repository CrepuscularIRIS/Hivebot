import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {readFileSync} from 'node:fs'
import {isClip} from '../../../integrations/rakazo/video-bytes.mjs'
// Test the real contract without requiring React in the build checker.
// Playback itself runs in the installed React app in desktop.py.
const js=readFileSync(resolve(process.argv[2],'playback.mjs'),'utf8')
const raw=js.replace(/import\{[^}]+\}from"react";/g,'')
assert.notEqual(raw,js)
const {artifactPreviewKind:kind,useArtifactPlayback}=await import('data:text/javascript;base64,'+Buffer.from(raw).toString('base64'))
assert.equal(typeof useArtifactPlayback,'function')
assert.equal(kind('VIDEO/MP4; codecs=avc1'),'video')
for(const mediaType of ['video/quicktime','video/3gpp','text/html','audio/mp4','application/pdf'])
  assert.equal(isClip({name:'demo.mp4',mediaType},kind),false)
assert.equal(isClip({name:'test',mediaType:'video/mp4'},kind),true)
console.log('PASS pinned attachment contract, MP4 only, playback export')
