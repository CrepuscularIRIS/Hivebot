// Run inside an isolated directory under the candidate app. Use only dependencies
// locked by DS Bot. No Rakazo workspace install, RPC service or server scripts.
import assert from 'node:assert/strict'
import {writeFileSync,mkdirSync,readFileSync} from 'node:fs'
import {join} from 'node:path'
import {buildMarket} from './market.mjs'

const [host,client]=process.argv.slice(2)
const file=name=>join(name==='plugin-search.mjs'?client:host,name)
for(const path of [host,client])mkdirSync(path,{recursive:true})
const contracts=['meetings/meeting-transcript.prompt','integrations/mcp','integrations/plugins',
  'integrations/connections','integrations/connection-setup-error','text/trim-chars']
writeFileSync('contracts.ts',contracts.map(path=>"export * from './packages/contracts/src/"+path+".ts'").join('\n'))
function extract(text,start,end){
  const a=text.indexOf(start),b=text.indexOf(end,a)
  assert.ok(a>=0&&b>a,'Review upstream export changes')
  return text.slice(a,b)
}
const {market}=await buildMarket({
  bundle:true,minify:true,legalComments:'eof',logLevel:'warning',metafile:true,
  alias:{'@rakazo/contracts':'./contracts.ts'},
  banner:{js:'/* Adapted by Hivebot from Rakazo ed5775f. Apache-2.0. See upstream/LICENSE and NOTICE. */'}
},file,extract)
const dependencies=new Set()
for(const path of Object.keys(market.metafile.inputs)){
  const normalized=path.replaceAll('\\','/')
  if(normalized.includes('node_modules/'))dependencies.add(normalized.split('node_modules/').at(-1).split('/')[0])
}
assert.deepEqual(dependencies,new Set(['zod','yaml']))
writeFileSync(file('third-party.txt'),[...dependencies].sort().map(name=>
  name+'\n'+readFileSync('../node_modules/'+name+'/LICENSE','utf8')).join('\n'))
