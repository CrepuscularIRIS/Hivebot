// Compile the pinned React component, retaining its date bucketing, navigation
// and click handling. Only peripheral UI and i18n dependencies are stubbed.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
const repo=resolve(process.argv[2])
const fromKit=createRequire(resolve(process.argv[3],'package.json'))
const {build}=fromKit('esbuild')
const git=(...args)=>execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
const src=git('show','HEAD:apps/web/src/components/views/calendar-view.tsx')
const dates=git('show','HEAD:packages/core/src/calendar/local-day.ts')
const titles=git('show','HEAD:packages/core/src/collections/record-format.ts')
const control=`
import {createRoot} from 'react-dom/client'
const records=Array.from({length:5},(_,i)=>({
  id:i,values:{title:'Review '+i},startsAt:startOfDayLocal(new Date()).toISOString(),endsAt:null
}))
createRoot(document.querySelector('main')).render(<CollectionCalendarView records={records}
  fields={[{id:'title',primary:true,type:'text'}]} onSelectRecord={r=>document.querySelector('output').textContent=r.values.title} />)
`
const result=await build({
  stdin:{contents:src+control,loader:'tsx',resolveDir:resolve(process.argv[3])},bundle:true,write:false,
  jsx:'automatic',format:'iife',platform:'browser',define:{'process.env.NODE_ENV':'"production"'},
  plugins:[{name:'fixture',setup(b){
    b.onResolve({filter:/^(@lingui|@rakazo|lucide-react)/},r=>({namespace:'fixture',path:r.path}))
    b.onLoad({filter:/.*/,namespace:'fixture'},r=>{
      const pieces={
        '@lingui/react/macro':`export const Trans=({children})=>children
          export const useLingui=()=>({t:([s])=>s,i18n:{date:(d,o)=>d.toLocaleDateString('en-US',o)}})`,
        'lucide-react':"export const ChevronLeft=()=>'<', ChevronRight=()=>'>'",
        '@rakazo/ui-web':`export const Button=({variant,size,...props})=><button {...props}/>`,
        '@rakazo/core':dates+'\n'+titles.slice(titles.indexOf('export function collectionRecordTitle('),titles.indexOf('/** Formats a record value'))
      }
      assert.ok(pieces[r.path])
      return {contents:pieces[r.path],loader:'tsx',resolveDir:resolve(process.argv[3])}
    })
  }}]
})
process.stdout.write(result.outputFiles[0].text)
