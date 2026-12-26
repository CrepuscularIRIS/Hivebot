// Run the pinned confirmation hook with real React and the upstream error
// classifiers. Only presentation and the preview/dispatch transport are fixtures.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
const repo=resolve(process.argv[2]),deps=resolve(process.argv[3])
const git=(...args)=>execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
const source=path=>git('show','HEAD:packages/'+path)
const {build}=createRequire(resolve(deps,'package.json'))('esbuild')
const files={
  'hook':source('chat-ui/src/page-routine-action.ts'),
  '@rakazo/core':source('core/src/primitives/client-id.ts')+'\n'+source('core/src/primitives/user-error.ts'),
  './async.js':source('core/src/primitives/async.ts'),
  '@rakazo/contracts':source('contracts/src/integrations/connector-errors.ts')
}
const result=await build({stdin:{contents:`
  import {usePageRoutineConfirmation} from 'hook'
  import {createRoot} from 'react-dom/client'
  const calls=[]
  function App(){
    const {prepare,offer}=usePageRoutineConfirmation({
      preview:async()=>({name:'Review',revision:'a'.repeat(64)}),
      run:async req=>{
        calls.push(req)
        if(calls.length===1)throw new TypeError('Failed to fetch')
        if(calls.length===2)throw new Error('Unreadable',{cause:new SyntaxError('Unexpected end of JSON')})
      },
      onStarted:()=>document.querySelector('output').textContent=JSON.stringify(calls),
      onError:()=>document.querySelector('output').textContent='error'
    })
    return <section><button onClick={()=>{window.signal=new AbortController();prepare({pageId:'p',version:2,routineId:'t'},window.signal.signal)}}>Offer</button>
      {offer&&<div><b>{offer.name}</b><button onClick={offer.cancel}>Cancel</button>
      <button onClick={offer.run}>{offer.retry?'Retry':'Run'}</button></div>}</section>
  }
  createRoot(document.querySelector('main')).render(<App/>)
`,loader:'tsx',resolveDir:deps},bundle:true,write:false,jsx:'automatic',format:'iife',platform:'browser',
  define:{'process.env.NODE_ENV':'"production"'},plugins:[{name:'reference',setup(b){
    b.onResolve({filter:/.*/},args=>Object.hasOwn(files,args.path)?{path:args.path,namespace:'reference'}:undefined)
    b.onLoad({filter:/.*/,namespace:'reference'},args=>({contents:files[args.path],loader:'ts',resolveDir:deps}))
  }}]})
process.stdout.write(result.outputFiles[0].text)
