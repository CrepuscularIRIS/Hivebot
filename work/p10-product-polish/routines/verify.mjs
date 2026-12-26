// Run directly against the Page Kit compiler and, when supplied, the installed DSH.
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const assets=resolve(process.argv[2]),host=process.argv[3]&&resolve(process.argv[3])
const require=createRequire(import.meta.url)
const api=require(assets+'/compiler.cjs')
const {calendarRoutines}=await import(host?pathToFileURL(host+'/routines.mjs'):'../../../integrations/rakazo/routines.mjs')
const task={id:'t1',sessionId:'s',botId:'chief',status:'active',title:'Review',prompt:'Not in calendar',time:'09:25:00.000',
  timeZone:'Asia/Shanghai',kind:'daily',scheduledAt:'2026-06-01T01:25:00.000Z',createdAt:'2026-05-31T23:03:00.000Z'}
const week={from:'2026-06-01T00:00:00.000Z',to:'2026-06-08T00:00:00.000Z'}
const span={from:'2027-03-13T05:00:00.000Z',to:'2027-03-16T04:00:00.000Z'}
const gap={...task,time:'02:30:00.000',timeZone:'America/New_York',scheduledAt:'2027-03-13T07:30:00.000Z'}
const dates=(tasks,input=week,engine)=>calendarRoutines(api,tasks,input,engine).entries.map(e=>e.startsAt)
const projected=calendarRoutines(api,[task],week)
assert.equal(projected.entries.length,7)
assert.equal(projected.entries[0].startsAt,task.scheduledAt)
assert.ok(!JSON.stringify(projected).includes(task.prompt))
assert.deepEqual(dates([{...task,kind:'weekly',weekdays:[7]}]),['2026-06-07T01:25:00.000Z'])
assert.deepEqual(dates([{...task,kind:'at'},{...task,kind:'after',scheduledAt:week.to}]),[task.scheduledAt])
assert.deepEqual(dates([{...task,status:'paused'},{...task,status:'ended'},{...task,mode:'script'}]),[])
assert.deepEqual(dates([{...task,roomId:'group',botId:undefined,kind:'at'}]),[task.scheduledAt])
assert.throws(()=>dates([task],{...week,to:'2027-06-08T00:00:00.000Z'}))
const capped=calendarRoutines(api,Array.from({length:201},(_,i)=>({...task,id:'t'+i})),week)
assert.equal(capped.entries.length,500)
assert.equal(capped.limited,true)
console.log('PASS daily, Sunday, one-off, group ownership, no prompts, upper bound exclusive, paused and script filtering, 186 days, 200 tasks and 500 dates')
if(host){
  const engine=await import(pathToFileURL(createRequire(host+'/schedules.js').resolve('@deepseek-ai/dsh-schedule')))
  const native=(row,range)=>{
    const values=[]
    for(let at=row.scheduledAt;at&&at<range.to;){
      if(at>=range.from)values.push(at)
      at=engine.resolveRecurringOccurrence({...row,scheduledAt:at},Date.parse(at)).nextScheduledAt
      if(values.length>300)throw Error('unexpected frequency')
    }
    return values
  }
  const upstream=api.calendarOccurrences({id:gap.id,botId:gap.botId,active:true,crons:['30 2 * * *'],
    timezone:gap.timeZone,name:gap.title,nextRunAt:new Date(gap.scheduledAt)},new Date(span.from),new Date(span.to))
  assert.equal(upstream.length,3)
  const expected=native(gap,span)
  assert.deepEqual(expected,['2027-03-13T07:30:00.000Z','2027-03-15T06:30:00.000Z'])
  assert.deepEqual(dates([gap],span,engine),expected)
  console.log('PASS America/New_York 2027-03-14 02:30, Rakazo moved to 03:00, DSH skipped the gap, Hivebot follows the executing engine')
  const cron=expression=>({...task,...engine.createCronScheduleRecord('t1','Fixture',{expression,time_zone:'UTC'},Date.parse(week.from)-1,'Sample')})
  const month={...week,to:'2026-08-01T00:00:00.000Z'}
  for(const expression of ['0 9 * * 1-5','0 9 */3 * *','30 10 * * 0']){
    const entry=cron(expression)
    assert.deepEqual(dates([entry],month,engine),native(entry,month))
  }
  assert.deepEqual(dates([cron('*/5 * * * *'),{...task,kind:'every',everySeconds:3600}],week,engine),[])
  assert.equal(dates([{...task,kind:'every',everySeconds:86400}],week,engine).length,7)
  console.log('PASS DSH 0.3.0-rc.5 resolver, weekday and stepped cron across months, Sunday zero, high-frequency suppression, daily interval')
}
