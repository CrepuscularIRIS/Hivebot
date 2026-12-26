// Run the upstream pure projections and idempotency function, not its database.
import {strict as assert} from 'node:assert'
import {execFileSync} from 'node:child_process'
import {mkdtempSync,rmSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {tmpdir} from 'node:os'
import {stripTypeScriptTypes} from 'node:module'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {pageLibrary} from '../../../integrations/rakazo/reply-pages.mjs'
import {pageKit} from '../../../integrations/rakazo/page-kit.mjs'

const repo=resolve(process.argv[2])
const git=(...args)=>execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
const src=git('show','HEAD:apps/api/src/content/page-collections.ts')
const upstream=Function('createHash',stripTypeScriptTypes(
  src.slice(src.indexOf('function shownRecord'),src.indexOf('type Deps'))+
  src.slice(src.indexOf('function createdId'),src.indexOf('const services =')))+
  'return {shownFields,shownRecord,createdId}')(createHash)
const root=mkdtempSync(join(tmpdir(),'compare-list-'))
const lib=pageLibrary(root,()=>'',()=>{},pageKit(pathToFileURL(resolve(process.argv[3])+'/')))
const run=r=>lib.request(r,1)
try{
  const {id,items}=await run({op:'collections',action:'create',name:'Launch',date:true})
  const {fields}=items[0]
  const owner={pageId:id,expected:1,version:1}
  const {ticket}=await run({...owner,op:'collection-view'})
  const change={kind:'create',clientNonce:'new-entry',values:{title:'Release',status:'Open',notes:'Note',due:'2026-12-26'}}
  const {record}=await run({...owner,ticket,op:'lists-write',source:'items',change})
  assert.equal(record.id,upstream.createdId({userId:'local'},{pageId:id,sourceId:'items'},change))
  console.log('PASS upstream createdId on a real create with local as the viewer')
  let count=0
  for(let mask=1;mask<16;mask++){
    const keys=fields.filter((_,i)=>mask&(1<<i)).map(f=>f.id).reverse()
    for(const mode of ['read','edit']){
      const binding={collection:id,fields:keys,allow:['update']}
      const text='/* page-sources '+JSON.stringify({items:binding})+' */\n'+
        'export default function App(){const list=useCollection("items");return <Page><RecordTable list={list}/></Page>}'
      const page=await run({op:'new',title:'Projection',text})
      const base={pageId:page.id,version:1,expected:1}
      const view=await run({...base,op:'frame'})
      const req={...base,ticket:view.ticket}
      await run({...req,op:'lists-connect',mode})
      const result=await run({...req,op:'lists-read',source:'items'})
      const wanted=upstream.shownFields(fields,binding,{items:binding})
      assert.deepEqual(result.fields,wanted)
      assert.deepEqual(result.records,[upstream.shownRecord(record,wanted)])
      assert.deepEqual(result.can,mode==='edit'?binding.allow:[])
      await run({...req,op:'lists-close'})
      count++
    }
  }
  console.log('PASS original shownFields and shownRecord across',count,'field masks and access modes')
}finally{lib.dispose();rmSync(root,{recursive:true,force:true})}
