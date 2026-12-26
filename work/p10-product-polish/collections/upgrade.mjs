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
try{
  await boot(old)
  const saved=await run({op:'new',text:'Before',title:'Sample'})
  await boot(next)
  const {id}=await run({op:'collections',action:'create',name:'Tasks'})
  const open=async()=>{
    const args={op:'collection-view',expected:1,version:1,pageId:id}
    const view=await run(args)
    return {...args,source:'items',ticket:view.ticket}
  }
  const session=await open()
  await run({...session,op:'lists-write',change:{kind:'create',values:{title:'Friday'},clientNonce:'receipt-1'}})
  assert.equal((await run({op:'get',pageId:saved.id})).text,'Before')
  await boot(old)
  await assert.rejects(run({op:'collections',action:'list'}))
  await run({op:'edit',pageId:saved.id,expected:1,text:'After',title:'Sample'})
  await boot(next)
  await assert.rejects(run({...session,op:'lists-read'}))
  assert.equal((await run({...await open(),op:'lists-read'})).records[0].values.title,'Friday')
  assert.equal((await run({op:'get',pageId:saved.id})).text,'After')
  console.log('PASS installed Page Kit -> Collections -> Page Kit -> Collections, previous page editable, records intact, old grant rejected')
}finally{lib?.dispose();rmSync(home,{recursive:true,force:true})}
