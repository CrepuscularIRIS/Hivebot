// Switch installed hosts over a disposable SQLite database.
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {tmpdir} from 'node:os'
import {pathToFileURL} from 'node:url'
const load=(app,name)=>import(pathToFileURL(resolve(app,'resources/app/node_modules/ds-bot/src/host/'+name+'.mjs')))
const home=mkdtempSync(join(tmpdir(),'list-upgrade-'))
const [old,next]=process.argv.slice(2)
let lib
async function boot(app){
  lib?.dispose()
  const [{pageLibrary},{pageKit}]=await Promise.all([load(app,'reply-pages'),load(app,'page-kit')])
  lib=pageLibrary(home,()=>'',()=>{},pageKit())
}
const run=args=>lib.request(args,1)
const cmd=(action,args={})=>run({op:'collections',action,...args})
const open=async(pageId,version=1)=>{
  const args={pageId,expected:version,version}
  const {ticket}=await run({...args,op:'collection-view'})
  return {...args,ticket,source:'items'}
}
const write=(grant,change)=>run({...grant,op:'lists-write',change})
const add=async(id,title)=>(await write(await open(id),{kind:'create',clientNonce:'receipt-'+title,values:{title}})).record.id
try{
  await boot(old)
  const {id}=await cmd('create',{name:'Tasks'})
  const {id:target}=await cmd('create',{name:'People'})
  const x=await add(id,'Friday'),y=await add(target,'Robin')
  const details=()=>cmd('record',{id,recordId:x})
  await boot(next)
  assert.deepEqual((await details()).activities,[])
  const {items}=await cmd('link-field',{id,expected:1,target,name:'Owner'})
  const field=items.find(i=>i.id===id).fields.at(-1).id
  const grant=await open(id,2)
  await write(grant,{kind:'update',recordId:x,values:{[field]:[y]}})
  const saved=await details()
  assert.equal(saved.activities.length,1)
  assert.equal(saved.relations[0].title,'Robin')
  await boot(old)
  const legacy=await open(id,2)
  const before=await run({...legacy,op:'lists-read'})
  assert.equal(before.records[0].values.title,'Friday')
  assert.ok(!JSON.stringify(before).includes(y))
  await write(legacy,{kind:'update',recordId:x,values:{title:'Monday'}})
  await boot(next)
  await assert.rejects(run({...grant,op:'lists-read'}))
  await assert.rejects(run({...legacy,op:'lists-read'}))
  const after=await details()
  assert.equal(after.title,'Monday')
  assert.deepEqual(after.relations,saved.relations)
  assert.deepEqual(after.activities,saved.activities)
  console.log('PASS installed Collections -> Record Links -> Collections -> Record Links, no invented activity, old text edit and new links intact, both grants expired')
}finally{lib?.dispose();rmSync(home,{recursive:true,force:true})}
