// Exercise the pinned React disclosure with its own fixture and Base UI.
// Only plain English translation, note rendering and unused remote details are stubbed.
import { execFileSync } from 'node:child_process'
import { createRequire } from 'node:module'
import { resolve } from 'node:path'
import assert from 'node:assert/strict'
const repo=resolve(process.argv[2]), deps=resolve(process.argv[3])
const git=(...args)=>execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
const read=path=>git('show','HEAD:'+path)
function part(path,start,end){
  const body=read(path), a=body.indexOf(start), b=body.indexOf(end,a)
  assert.ok(a>=0 && b>a)
  return body.slice(a,b)
}
const {build}=createRequire(resolve(deps,'package.json'))('esbuild')
const files={
  card:read('apps/web/src/components/messages/ToolActivityDisclosure.tsx'),
  '@rakazo/ui-web/components/ui/collapsible':read('packages/ui-web/src/components/ui/collapsible.tsx'),
  '@rakazo/ui-web/lib/utils':read('packages/ui-web/src/lib/utils.ts'),
  '@rakazo/core':part('packages/core/src/routines/routine-runs.ts','export function formatCompactDuration','/** When a run is shown'),
  '../../lib/chat/tool-activity-view':part('apps/web/src/lib/chat/tool-activity-view.ts','export function toolStepCount','export function shouldRenderToolCard'),
  '@lingui/react/macro':`export const Trans=({children})=>children
    export const Plural=({value,one,other})=>(value===1?one:other).replace('#',value)`,
  '@rakazo/chat-ui/web':'export const ChatMarkdown=({children})=>children',
  './CodeModeActivity':"export function CodeModeDetails(){throw Error('Unexpected remote activity')}",
}
const fixture=part('apps/web/e2e/fixtures/tool-activity.tsx','const STEP_LABELS','const createdAt')
const result=await build({stdin:{loader:'tsx',resolveDir:deps,contents:`
  import {ToolOnlyNarration} from 'card'
  import {createRoot} from 'react-dom/client'
  const root=createRoot(document.querySelector('main'))
  window.renderPhase=live=>{
    ${fixture}
    root.render(<ToolOnlyNarration live={live} blocks={[stepsBlock]} />)
  }
`},bundle:true,write:false,platform:'browser',format:'iife',jsx:'automatic',
  define:{'process.env.NODE_ENV':'"production"'},plugins:[{name:'pinned',setup(b){
    b.onResolve({filter:/.*/},arg=>Object.hasOwn(files,arg.path)?{path:arg.path,namespace:'ref'}:undefined)
    b.onLoad({filter:/.*/,namespace:'ref'},arg=>({contents:files[arg.path],loader:'tsx',resolveDir:deps}))
  }}]})
process.stdout.write(result.outputFiles[0].text)
