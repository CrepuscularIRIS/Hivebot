// Run upstream fitPageState against the installed schema and merge implementation.
import {strict as assert} from 'node:assert'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {createRequire,stripTypeScriptTypes} from 'node:module'
import {resolve} from 'node:path'
import {mergeState} from '../../../integrations/rakazo/page-kit.mjs'
const repo=resolve(process.argv[2])
const dest=resolve(process.argv[3])
const git=(...args)=>execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
for(const name of ['NOTICE','LICENSE','html-viewer.html']){
  const path=name.endsWith('.html')?'apps/web/public/'+name:name
  assert.deepEqual(readFileSync(resolve(repo,path)),readFileSync(resolve(dest,name)))
}
const api=createRequire(import.meta.url)(resolve(dest,'compiler.cjs'))
const code=src=>stripTypeScriptTypes(src).replaceAll('export ','')
const declarations=git('show','HEAD:packages/page-kit/src/components.ts')
const components=Function(code(declarations)+'\nreturn PAGE_KIT_COMPONENTS')()
for(const name of components){
  const check=api.checkPageSource('export default function App(){return <'+name+'/>}')
  assert.equal(check.ok,true,name)
}
console.log('PASS original sandbox shell and attribution, validator recognizes',components.length,'component tags (syntax only)')
const raw=git('show','HEAD:packages/db/src/pages/page-reader-state.ts')
const section=raw.slice(raw.indexOf('export function fitPageState'),raw.indexOf('export async function savePageState'))
const fit=Function('PAGE_STATE_MAX_KEYS','PAGE_STATE_MAX_BYTES','pageStateBytes',code(section)+'\nreturn fitPageState')(100,65536,api.pageStateBytes)
let checks=0
for(const count of [0,1,50,99,100]){
  const before=Array.from({length:count},(_,i)=>['k'+i,{i}])
  for(const size of [0,1,512,64000,65200,65400,65500]){
    for(const key of ['k0','k99','extra']){
      const changed={[key]:'x'.repeat(size),next:true}
      assert.deepEqual(JSON.parse(mergeState(api,JSON.stringify(before),changed)),fit(before,changed))
      checks++
    }
  }
}
console.log('PASS original reader state merge and eviction parity',checks,'cases; same installed PageState schema')
const sample=readFileSync(new URL('release.jsx',import.meta.url),'utf8')
assert.deepEqual(api.checkPageSource(sample).abilities,['ask'])
console.log('PASS demo declares ask, no other abilities')
