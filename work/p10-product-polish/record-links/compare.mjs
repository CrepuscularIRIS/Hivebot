// Run the pinned queries with Prisma fixtures, compare to the SQLite desktop host.
import {strict as assert} from 'node:assert'
import {execFileSync} from 'node:child_process'
import {mkdtempSync,rmSync} from 'node:fs'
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
const src=git('show','HEAD:packages/db/src/artifacts/collections.ts')
const funcs=src.slice(src.indexOf('export function recordDisplayTitle'),src.indexOf('function toCollectionDto'))+
  src.slice(src.indexOf('export async function listCollectionRecordRelations'))
const read=(_,v)=>v
const {relations,activities}=Function('requireVisibleCollection','readCollectionFields','readRecordValues','ClientError',
  stripTypeScriptTypes(funcs.replaceAll('export ',''))+
  ';return {relations:listCollectionRecordRelations,activities:listCollectionRecordActivities}')(
  async()=>{},read,read,Error)
const home=mkdtempSync(join(tmpdir(),'compare-links-'))
const lib=pageLibrary(home,()=>'',()=>{},pageKit(pathToFileURL(resolve(process.argv[3])+'/')))
const run=req=>lib.request(req,1)
const cmd=(action,rest)=>run({op:'collections',action,...rest})
const actor={spaceId:'s',userId:'local'}
async function write(id,version,change){
  const args={pageId:id,version,expected:version}
  const {ticket}=await run({...args,op:'collection-view'})
  return (await run({...args,ticket,op:'lists-write',source:'items',change})).record
}
async function seed(name,title){
  const {id,items}=await cmd('create',{name})
  const collection={id,name,fields:items.find(l=>l.id===id).fields,memberUserId:null}
  const record=await write(id,1,{kind:'create',clientNonce:'receipt-'+name,values:{title}})
  return {...record,collection}
}
try{
  const fromRecord=await seed('Launch','Prepare'),toRecord=await seed('People','Robin')
  const id=fromRecord.collection.id
  const {items}=await cmd('link-field',{id,expected:1,target:toRecord.collection.id,name:'Owner'})
  const fieldId=items.find(l=>l.id===id).fields.at(-1).id
  await write(id,2,{kind:'update',recordId:fromRecord.id,values:{[fieldId]:[toRecord.id]}})
  const edge={fieldId,fromRecord,toRecord}
  for(const row of [fromRecord,toRecord]){
    const collectionId=row.collection.id, recordId=row.id
    const actual=await cmd('record',{id:collectionId,recordId})
    const db={
      collectionRecord:{findFirst:({where})=>{
        assert.deepEqual(where,{id:recordId,collectionId,spaceId:'s'})
        return {id:recordId}
      }},
      collectionRecordRelation:{findMany:({where})=>{
        assert.equal(where.spaceId,'s')
        const out=Object.hasOwn(where,'fromRecordId')
        const key=out?'toRecord':'fromRecord'
        assert.equal(out?where.fromRecordId:where.toRecordId,recordId)
        if(out!==(row===fromRecord))return []
        return [edge,{...edge,[key]:{...edge[key],archivedAt:new Date()}},
          ...[{memberUserId:'else'},{archivedAt:new Date()}].map(hidden=>
            ({...edge,[key]:{...edge[key],collection:{...edge[key].collection,...hidden}}}))]
      }},
      collectionRecordActivity:{findMany:({where,orderBy,take})=>{
        assert.deepEqual(where,{spaceId:'s',recordId,OR:[{memberUserId:null},{memberUserId:'local'}]})
        assert.deepEqual(orderBy,[{occurredAt:'desc'}])
        assert.equal(take,100)
        return actual.activities.map(e=>({...e,occurredAt:new Date(e.occurredAt),createdAt:new Date(e.createdAt),private:'extra'}))
      }}
    }
    assert.deepEqual(actual.relations,await relations(db,actor,collectionId,recordId))
    assert.deepEqual(actual.activities,await activities(db,actor,collectionId,recordId))
  }
  console.log('PASS original ed5775f query functions with fixture rows vs SQLite, both directions, hidden target filtering in reference, activity projection, sort and limit contract')
  console.log('Scope: simulated Prisma, no remote server, no validation of multi-member ACL or upstream event producers')
}finally{lib.dispose();rmSync(home,{recursive:true,force:true})}
