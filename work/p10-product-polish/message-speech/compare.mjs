// Read only the pure keyboard and speech helpers at the audited commit.
import assert from 'node:assert/strict'
import {stripTypeScriptTypes} from 'node:module'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {quoteKey,speechText} from '../../../integrations/rakazo/speech.mjs'

const ref=resolve(process.argv[2])
const git=(...args)=>execFileSync('git',['-C',ref,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
async function functions(path,a,b) {
  const src=readFileSync(resolve(ref,path),'utf8')
  const first=src.indexOf(a),last=src.indexOf(b,first+1)
  assert.ok(first>0 && last>first)
  const code=stripTypeScriptTypes(src.slice(first,last))
  return import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'))
}

const keys=await functions('apps/web/src/pages/shell/shell-shortcuts.ts',
  'export function primaryModifier','const DISMISS_EDITABLE_SELECTOR')
let total=0
for(const key of ['l','L','m'])for(let i=0;i<128;i++){
  const apple=!!(i&1)
  const e={key,metaKey:!!(i&2),ctrlKey:!!(i&4),altKey:!!(i&8),shiftKey:!!(i&16),
    repeat:!!(i&32),isComposing:!!(i&64)}
  assert.equal(quoteKey(e,apple),!keys.isComposingKey(e) && keys.isQuoteShortcut(e,{apple,desktop:true}))
  total++
}
console.log('PASS Rakazo desktop quote shortcut + composition guard',total,'combinations')
const speech=await functions('packages/core/src/calls/speech-text.ts','function describeCodeBlock','const BOUNDARY')
const cases=['','Plain text.','3.14','Hello, 世界！','开会时间是周四。','**bold** and _italic_',
  '[See notes](https://example.test)','Read <https://example.test> now','Done ✅','- [x] Ship',
  '`index.js`','`/src/tools/main.ts`','Use the API at https://example.test.','# Handoff',
  '```js\nconst x = 42\n```','```py\nprint("hi")\n```','![](x.png)','![Results](x.png)',
  'First line\nSecond line','- Alpha\n- Beta','1. Do it\n2. Done','> summary',
  'snake_case','\u007e\u007eold\u007e\u007e',
  'First.\n\nNext.','A/B and v1.2','See foo/bar/notes.md now','```sh\nipconfig','**Ready**?']
for(const input of cases) {
  const actual=speechText(input),expected=speech.speakable(input)
  if (actual!==expected) console.log('DIFF',JSON.stringify({input,actual,expected}))
}
assert.deepEqual(cases.map(v=>speechText(v)),cases.map(v=>speech.speakable(v)))
console.log('PASS Rakazo speakable',cases.length,'fixed text and Markdown cases')

const table='| Title | Price |\n| --- | --- |\n| Cup | $2 |'
assert.equal(speech.speakable(table),'Title, PriceCup, $2')
assert.equal(speechText(table),'Title, Price. Cup, $2')
console.log('Known difference: pause between Markdown table rows; upstream merges PriceCup')
