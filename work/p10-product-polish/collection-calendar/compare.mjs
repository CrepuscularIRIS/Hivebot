// Original range implementation with fixture Prisma rows and production SQLite host.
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
const file=name=>git('show','HEAD:'+name)
const src=file('packages/db/src/artifacts/calendar.ts')
const dates=file('packages/core/src/calendar/local-day.ts')
const ui=file('apps/web/src/pages/space/Calendar.tsx')
const collection=file('packages/db/src/artifacts/collections.ts')
const fields=collection.slice(collection.indexOf('export const DEFAULT_CALENDAR_FIELDS'),collection.indexOf('export const DEFAULT_CALENDAR_VIEWS'))
const part=(text,a,b)=>{const i=text.indexOf(a),j=text.indexOf(b,i);assert.ok(i>=0&&j>i);return text.slice(i,j)}
const code=fields+part(collection,'export function recordDisplayTitle','function toCollectionDto')+
  part(src,'const MAX_CALENDAR_RANGE_MS','function routineCalendarVisibilityWhere')+
  part(src,'function parseEntryStatus','function createRoutinesCalendarSource')+
  part(src,'async function mergeCalendarSources','export async function listWorkspaceCalendarRange')+
  dates+'\n'+part(ui,'function parseLocalInputToIso','function formatEntryTime')
const read=(_,v)=>v
const {source,merge,allDayEnd,defaults,keys,grid}=Function('readCollectionFields','readRecordValues','CALENDAR_COLLECTION_KIND','CalendarEntryStatusSchema',
  stripTypeScriptTypes(code.replaceAll('export ',''))+
  ';return {source:createCollectionRecordsCalendarSource,merge:mergeCalendarSources,allDayEnd:parseEndInputToIso,defaults:DEFAULT_CALENDAR_FIELDS,keys:entryDayKeys,grid:monthGridDays}')(
    read,read,'calendar',{safeParse:value=>({success:true,data:value})})
const assets=pathToFileURL(resolve(process.argv[3])+'/')
const local=await import(new URL('local-day.js',assets))
const home=mkdtempSync(join(tmpdir(),'compare-calendar-'))
const lib=pageLibrary(home,()=>'',()=>{},pageKit(assets))
const cmd=(action,args)=>lib.request({op:'collections',action:'calendar.'+action,...args},1)
try{
  const rows=[]
  const from=new Date('2026-03-07T00:00:00Z'),to=new Date('2026-03-10T00:00:00Z')
  for(const [title,start,end,allDay=false,status='planned'] of [
    ['Earlier','05','07'],['Overlap','06','08'],['First','07',null,true],['Timed','07','09'],
    ['Done','08',null,false,'done'],['Hidden','09',null,false,'cancelled'],['Next','10',null]
  ]){
    const iso=n=>'2026-03-'+n+'T00:00:00.000Z'
    const entry=await cmd('createEntry',{title,startsAt:iso(start),endsAt:end&&iso(end),allDay,status,notes:title})
    rows.push({id:entry.recordId,collectionId:entry.collectionId,startsAt:new Date(iso(start)),endsAt:end&&new Date(iso(end)),
      allDay,values:{title,notes:title,status},collection:{fields:defaults,kind:'calendar'}})
  }
  const fixture=source({collectionRecord:{findMany({where,take,orderBy}) {
    assert.deepEqual(where.collection,{archivedAt:null,OR:[{memberUserId:null},{memberUserId:'local'}]})
    assert.deepEqual(orderBy,[{startsAt:'asc'},{id:'asc'}])
    assert.equal(take,250)
    return rows.filter(r=>r.startsAt<where.startsAt.lt && (r.endsAt?r.endsAt>where.OR[0].endsAt.gt:r.startsAt>=where.OR[1].startsAt.gte))
  }}})
  for(const includeCancelled of [true,false]){
    const expected=await merge([fixture],{userId:'local',spaceId:'s',from,to,includeCancelled})
    const {entries}=await cmd('range',{from:from.toISOString(),to:to.toISOString(),includeCancelled})
    assert.deepEqual(entries.map(({collectionName,updatedAt,...rest})=>rest),expected)
  }
  console.log('PASS ed5775f original collection source, title projection and merge with Prisma fixture vs SQLite, overlap, boundaries, all-day priority, status and cancellation')
  for(const tz of ['America/New_York','Asia/Shanghai','Europe/Berlin','UTC']){
    process.env.TZ=tz
    for(const d of ['2026-03-08','2026-03-29','2026-10-25','2026-11-01','2028-02-29','2026-12-31']){
      const start=new Date(d+'T00:00:00'),last=allDayEnd(d,true)
      const days=local.monthGridDays(start)
      assert.deepEqual(days,grid(start))
      assert.equal(days.length,42)
      assert.equal(days[0].getDay(),0)
      assert.equal(local.addDaysLocal(start,1).toISOString(),last)
      assert.deepEqual(local.entryDayKeys(start.toISOString(),last,days),[d])
      for(const n of [-20,-2,0,2,15,40]){
        const end=local.addDaysLocal(start,n).toISOString()
        assert.deepEqual(local.entryDayKeys(start.toISOString(),end,days),keys(start.toISOString(),end,days))
      }
    }
    console.log('PASS installed helper vs original local days and Calendar.tsx end input, DST, leap day and year crossing',tz)
  }
  console.log('Scope: no live Prisma, multi-member, routines, meeting or third-party services')
}finally{lib.dispose();rmSync(home,{recursive:true,force:true})}
