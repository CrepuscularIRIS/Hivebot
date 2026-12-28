// Isolated main-process tests. Never use a real session or user export.
import assert from 'node:assert/strict'
import {mkdtemp,readFile,rm,symlink,writeFile,readdir} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {audit} from '../../../integrations/rakazo/team-audit.mjs'

const folder=await mkdtemp(join(tmpdir(),'hive-export-'))
try{
  const file=join(folder,'audit.jsonl')
  const row={organizationId:'org',actorId:'me',action:'credential.changed',id:'1',outcome:'success',
    createdAt:new Date().toISOString(),metadata:{secret:'not for display',provider:'public'},ipAddress:'not for display'}
  const snapshot={org:{organizationId:'org',manage:false},auditSpace:'space'}
  let choice,downloads=0,ticket='one',result=row,page={events:[row],nextCursor:null}
  const state={user:'me',abort:new AbortController(),pickAudit:async()=>choice}
  const previous={snapshot,ticket,audit:{events:[],next:null,filter:{action:row.action}}}
  const check=(ok,why)=>{if(!ok)throw new Error(why)}
  const rpc=(_,scope,paths)=>{
    assert.deepEqual(scope,{space:'space'})
    assert.deepEqual([...paths],['/rpc/audit/events'])
    return {audit:{events:async data=>{assert.equal(data.limit,50);return page}}}
  }
  const download=async(_,space,filter)=>{
    assert.equal(space,'space')
    assert.deepEqual(filter,previous.audit.filter)
    downloads++
    return JSON.stringify(result)+'\n'
  }
  const run=(op='exportAudit',filter)=>audit(state,previous,{op,filter},rpc,check,
    (v,n=4096)=>typeof v==='string'&&v.length>0&&v.length<=n,async()=>({ticket}),download)
  for(const bad of [{from:'today'},{from:row.createdAt,to:row.createdAt},{outcome:'invalid'}])
    await assert.rejects(run('filterAudit',bad),/auditInput/)
  await assert.rejects(run('filterAudit',{actorId:'another'}),/orgAccess/)
  await assert.rejects(run('moreAudit'),/orgChanged/)
  assert.equal((await run()).audit.notice,'canceled')
  assert(!JSON.stringify(state.org).includes('not for display'))
  for(choice of ['relative.jsonl',file+'.exe'])await assert.rejects(run(),/auditSave/)
  choice=file
  ticket='another'
  await assert.rejects(run(),/orgChanged/)
  assert.equal(downloads,0)
  ticket=previous.ticket
  for(const other of [{actorId:'another'},{organizationId:'another'}]){
    result={...row,...other}
    page.events=[result]
    await assert.rejects(run(),/orgAccess/)
    await assert.rejects(run('openAudit'),/orgAccess/)
  }
  assert.deepEqual(await readdir(folder),[])
  result=row
  page.events=[row,row]
  await assert.rejects(run('openAudit'),/invalid/)
  page.events=[row]
  await writeFile(file,'existing')
  await assert.rejects(run(),/auditSave/)
  if(process.platform!=='win32'){
    choice=file+'.link.jsonl'
    await symlink(file,choice)
    await assert.rejects(run(),/auditSave/)
  }
  assert.equal(await readFile(file,'utf8'),'existing')
  choice=file+'.new.jsonl'
  assert.equal((await run()).audit.notice,'saved')
  assert.deepEqual(JSON.parse(await readFile(choice,'utf8')),row)
  console.log('PASS audit filters, cancel, stale role, cross-scope denial, projection, duplicate rows, exclusive save')
}finally{await rm(folder,{recursive:true,force:true})}
