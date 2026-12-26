// Use real installed modules, a dedicated profile and a local-only page.
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const load=(app,file)=>import(pathToFileURL(resolve(app,'resources/app/node_modules/ds-bot/src/host/'+file+'.mjs')))
const [before,after]=process.argv.slice(2)
const [old,current,{buttonPage}]=await Promise.all([load(before,'reply-pages'),load(after,'reply-pages'),load(after,'page-buttons')])
const home=mkdtempSync(join(tmpdir(),'page-ask-'))
const open=module=>module.pageLibrary(home,()=>{},()=>{})
const source='const App = () => <Page title="Plan"><Button label="Ask" onClick={() => askBot("Next?")} /></Page>;\nexport default App;\n'
let lib
try{
  lib=open(old)
  const user=await lib.request({op:'new',title:'Private',text:source})
  const {pageId}=await lib.fromBot({title:'Plan',source,pin:true},null,()=>({botId:'nova',groupId:null}))
  const get=()=>lib.request({op:'get',pageId})
  await lib.request({op:'pin',destination:'chat',pageId,expected:1,pinned:true})
  lib.dispose()
  lib=open(current)
  assert.equal(buttonPage(user),null)
  assert.equal(buttonPage(await get())[0].text,'Next?')
  await lib.request({op:'rename',pageId,title:'Plan 2',expected:1})
  lib.dispose()
  lib=open(old)
  const rolled=await get()
  assert.equal(rolled.title,'Plan 2')
  assert.equal(rolled.text,source.trim())
  assert.ok(rolled.pinned&&rolled.chatPinned)
  lib.dispose()
  lib=open(current)
  assert.equal((await get()).version,2)
  assert.equal(buttonPage(await get())[0].text,'Next?')
  assert.equal(buttonPage(await lib.request({op:'get',pageId:user.id})),null)
  console.log('PASS chat-tools -> page-ask -> chat-tools -> page-ask: v2, source and both pins retained, standalone inert')
}finally{lib?.dispose();rmSync(home,{recursive:true,force:true})}
