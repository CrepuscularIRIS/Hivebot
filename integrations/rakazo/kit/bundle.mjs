// Build only from the fixed Rakazo Git tree staged by page_kit.py.
import {build} from 'esbuild'
import {mkdirSync,writeFileSync,readFileSync,existsSync} from 'node:fs'
import {resolve,join} from 'node:path'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
const root=resolve(process.argv[2])
mkdirSync(root,{recursive:true})
const file=name=>join(root,name)
const common={
  bundle:true,minify:true,legalComments:'eof',logLevel:'warning',metafile:true,
  alias:{
    '@rakazo/contracts/chart-limits':'./packages/contracts/src/threads/chart-limits.ts',
    '@rakazo/contracts':'./packages/contracts/src/index.ts',
    '@rakazo/core/plot':'./packages/core/src/plot/plot-spec.ts',
    '@rakazo/core/page-review':'./packages/core/src/pages/review.ts',
    '@rakazo/core':'./packages/core/src/primitives/async.ts',
    '@rakazo/ui-tokens':'./packages/ui-tokens/src/index.ts'
  },
  define:{'process.env.NODE_ENV':'"production"'},
  banner:{js:'/* Hivebot build of Rakazo ed5775f. Apache-2.0. See LICENSE, NOTICE and third-party.txt. */'}
}
const browser=await build({...common,entryPoints:['packages/page-kit/src/runtime.tsx'],
  format:'iife',platform:'browser',target:['es2020','safari15'],jsx:'automatic',outfile:file('runtime.js')})
// Keep custom pages on the original bundle. Only the host's immutable list
// template gets the desktop details action. Never send its result into the frame.
const recordsPath='packages/page-kit/src/kit/records.tsx'
const original=readFileSync(recordsPath,'utf8')
const anchor='      <div className="rk-form-end">'
assert.equal(original.split(anchor).length,2,'Review upstream RecordEditor changes')
const adapted=original.replace(anchor,anchor+`
        {editing && onFinish && list.id === 'items' ? (
          <Button label={document.documentElement.lang==='zh'?'记录详情':'Record details'}
            disabled={saving || Object.keys(draft).length>0}
            onClick={()=>{
              window.parent.postMessage({type:'rakazo-page:list',source:'items',
                id:'record-details',read:{details:editing.id}},'*')
              onFinish()
            }} />
        ) : null}`)
const managed=await build({...common,entryPoints:['packages/page-kit/src/runtime.tsx'],
  format:'iife',platform:'browser',target:['es2020','safari15'],jsx:'automatic',outfile:file('records.js'),
  plugins:[{name:'hivebot-record-details',setup(builder){
    builder.onLoad({filter:/[\\/]kit[\\/]records\.tsx$/},args=>{
      assert.equal(args.path,resolve(recordsPath))
      return {contents:adapted,loader:'tsx'}
    })
  }}]})
assert.match(readFileSync(file('records.js'),'utf8'),/record-details/)
assert.ok(!/<\/script/i.test(readFileSync(file('records.js'),'utf8')))
await build({...common,entryPoints:['packages/core/src/calendar/local-day.ts'],
  format:'esm',platform:'browser',target:'es2020',outfile:file('local-day.js')})
const definitions=readFileSync('packages/db/src/artifacts/collections.ts','utf8')
const fields=definitions.match(/export const DEFAULT_CALENDAR_FIELDS: CollectionField\[\] = (\[[\s\S]*?\n\]);/)
assert.ok(fields,'Review the system calendar fields')
await import('./event-bundle.mjs')
const host=await build({...common,stdin:{resolveDir:process.cwd(),contents:[
  "export * from './event-entry.ts'",
  'export const DEFAULT_CALENDAR_FIELDS = '+fields[1],
  "export {buildComposerMentionOptions, resolveComposerSendPlan} from './packages/core/src/composer/composer-mentions.ts'",
  "export {routineRunAt,routineRunLateness,formatCompactDuration,routineHistoryPage} from './packages/core/src/routines/routine-runs.ts'",
  "export {calendarOccurrences} from './packages/core/src/calendar/occurrences.ts'",
  "export {CalendarEntrySchema,CalendarRangeInput,CreateCalendarEntryInput,UpdateCalendarEntryInput,DeleteCalendarEntryInput} from './packages/contracts/src/artifacts/calendar.ts'",
  "export {pageCollectionBindings} from './packages/page-kit/src/compile.ts'",
  "export {collectionRecordTitle} from './packages/core/src/collections/record-format.ts'",
  "export {CollectionRecordRelationLinkSchema,CollectionRecordActivitySchema} from './packages/contracts/src/artifacts/collections.ts'",
  "export {parseRecordValues} from './packages/core/src/collections/record-values.ts'",
  "export {CreateCollectionInput,UpdateCollectionInput,defaultCollectionFields} from './packages/contracts/src/artifacts/collections.ts'",
  "export {ReadPageCollectionInputSchema,WritePageCollectionInputSchema,PageCollectionReadSchema,PageCollectionWriteSchema} from './packages/contracts/src/artifacts/page-collections.ts'",
  "export {checkPageSource} from './packages/page-kit/src/validate.ts'",
  "export {pageViewerDocument,pageStateRequest,pageAskRequest,pageRoutineActionRequest} from './packages/core/src/computers/artifact-sandbox.ts'",
  "export {PageStateSchema,pageStateBytes} from './packages/contracts/src/artifacts/page-reader-state.ts'",
].join('\n')},format:'cjs',platform:'node',target:'node24',outfile:file('compiler.cjs')})
const compiler=createRequire(import.meta.url)(file('compiler.cjs'))
const fixture='export default function Plan(){const [n,set]=usePageState("count",0);return <Page title="Plan"><Button label="Ask" onClick={()=>askBot("Next?").then(()=>set(n+1))}/></Page>}'
const checked=compiler.checkPageSource(fixture)
assert.equal(checked.ok,true,JSON.stringify(checked.errors))
assert.deepEqual(checked.abilities,['ask'])
assert.equal(compiler.checkPageSource('import fs from "node:fs";'+fixture).ok,false)
assert.ok(!/<\/script/i.test(readFileSync(file('runtime.js'),'utf8')))
const web=await (await import('./web-bundle.mjs')).compileWeb(build,common,file)
const licenses=new Map()
for(const result of [browser,managed,host,web]){
  for(const {inputs} of Object.values(result.metafile.outputs))for(const path of Object.keys(inputs)){
    if(!path.startsWith('node_modules/'))continue
    const folder=path.match(/^node_modules\/(?:@[^/]+\/)?[^/]+/)[0]
    if(licenses.has(folder))continue
    const pkg=JSON.parse(readFileSync(join(folder,'package.json')))
    const license=['LICENSE','LICENSE.md','LICENSE.txt','LICENSE-MIT','license','license.md','LICENSE-MIT.txt','COPYING']
      .map(f=>join(folder,f)).find(existsSync)
    assert.ok(license,'Missing license for '+folder)
    licenses.set(folder,pkg.name+' '+pkg.version+' '+pkg.license+'\n'+readFileSync(license,'utf8'))
  }
}
writeFileSync(file('third-party.txt'),[...licenses.values()].sort().join('\n\n'))
console.log('PASS Rakazo Page Kit compile and runtime, bundled license files:',licenses.size)
