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
  const {id}=await cmd('create',{name:'Releases',date:true})
  const session=await open(id)
  const recordId=(await write(session,{kind:'create',values:{title:'Launch',due:'2026-04-04'},clientNonce:'before-upgrade'})).record.id
  await boot(next)
  const dates={from:'2026-04-03T00:00:00.000Z',to:'2026-04-06T00:00:00.000Z'}
  const range=async()=> (await cmd('calendar.range',dates)).entries
  const details=()=>cmd('record',{id,recordId})
  assert.equal((await range()).length,0)
  assert.equal((await cmd('calendar.range',{id,...dates})).entries[0].title,'Launch')
  const startsAt='2026-04-05T01:00:00.000Z'
  await cmd('record-time',{id,recordId,expected:1,updatedAt:(await details()).updatedAt,time:{startsAt}})
  const event=await cmd('calendar.createEntry',{title:'Review',startsAt})
  const managed=await open(event.collectionId)
  await boot(old)
  await assert.rejects(run({...session,op:'lists-read'}))
  const legacy=await open(id)
  const values=(await run({...legacy,op:'lists-read'})).records[0].values
  assert.deepEqual(values,{title:'Launch',due:'2026-04-04'})
  await write(legacy,{kind:'update',recordId,values:{title:'Publish'}})
  const visible=await run({...await open(event.collectionId),op:'lists-read'})
  assert.equal(visible.records[0].values.title,'Review')
  assert.ok(!JSON.stringify(visible.records).includes(startsAt))
  await boot(next)
  for(const grant of [managed,legacy])await assert.rejects(run({...grant,op:'lists-read'}))
  assert.deepEqual((await range()).map(e=>[e.title,e.startsAt]),[['Publish',startsAt],['Review',startsAt]])
  console.log('PASS installed Record Links -> Calendar -> Record Links -> Calendar, both times, original date and rollback edit preserved, grants expired')
}finally{lib?.dispose();rmSync(home,{recursive:true,force:true})}
