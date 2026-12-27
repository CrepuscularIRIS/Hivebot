// Explicit read-only test, never run during startup or the offline test suite.
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'

const {marketHost,githubText}=await import(pathToFileURL(resolve(process.argv[2],'plugin-market.mjs')))
let reads=0,errors=0
const items={},log=new Set()
const market=marketHost({teamWriteLease(){},assertTeamWriteLease(){},readOnly(){}},{
  library:()=>items,read:async(...args)=>{
    reads++
    log.add(new URL(args[0]).hostname)
    try{return await githubText(...args)}catch(err){if(++errors<=3)console.log('read failed',err.name,err.market??err.cause?.code??err.message.slice(0,45));throw err}
  }})
const pin='ed5775f18219387c9f31d97cae4e241a1c96ea2e'
const source='https://github.com/elie222/rakazo@'+pin+'#examples/plugins/hello-world'
const data=await market({op:'preview',source,online:true})
console.log('Public GitHub',data.ok,Array.from(log),data.reason??data.preview.sha)
assert.equal(data.preview?.sha,pin)
assert.deepEqual(data.preview.components.map(c=>c.name),['say-hello'])
assert.deepEqual(items,{})
console.log('PASS pinned public repository preview, no installation')

if(process.argv.includes('--catalog')){
  reads=0
  const start=Date.now()
  const catalog=await market({op:'catalog',online:true})
  console.log('Catalog ms',Date.now()-start,'requests',reads,'errors',errors,'incomplete',catalog.incomplete)
  assert.equal(catalog.ok,true)
  for(const name of ['Cursor','xAI']){
    const rows=catalog.entries.filter(item=>item.registry===name)
    console.log(name,'entries',rows.length,'unavailable',catalog.unavailable.includes(name))
  }
  console.log('Skipped upstream entries',catalog.skipped)
  assert.equal(catalog.unavailable.length,0)
  assert.ok(catalog.entries.length>5)
  assert.deepEqual(items,{})
  console.log('PASS opt-in public catalogs, no installation')
}
