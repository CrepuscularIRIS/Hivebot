import {test} from 'node:test'
import assert from 'node:assert/strict'
import {meetingTitle,meetingOf,minutes,monthGrid,excerpts} from './minutes.mjs'
test('local meeting dates round trip, invalid calendar days rejected',()=>{
  const start='2028-02-29T23:45'
  assert.deepEqual(meetingOf(meetingTitle(' Review ',start)),{start,subject:'Review'})
  assert.equal(meetingOf('Plain document'),null)
  assert.throws(()=>meetingTitle('No','2027-02-29T15:00'))
  assert.throws(()=>meetingTitle(' ',start))
})
test('local extracts preserve attribution and exact sentences',()=>{
  assert.deepEqual(minutes('讨论。决定下周发布。待办由小张负责。\n讨论。'),{
    highlights:['讨论。'],decisions:['决定下周发布。'],tasks:['待办由小张负责。']})
})

test('questions, reservations and withdrawals are not affirmative decisions or assignments',()=>{
  const review=['发布日待确认。','不同意直接上线。','是否决定上线？','Decision not approved.',
    'No action required.', 'We haven’t decided.', 'Action cancelled.', '尚未确认负责人。','暂不确认。','不能同意。']
  const result=minutes(review.join('\n')+'\nDecision: keep v1. Action: Mei will test it.\n决定未来按周发布。')
  assert.deepEqual(result.review,review)
  assert.deepEqual(result.tasks,['Action: Mei will test it.'])
  assert.deepEqual(result.decisions,['Decision: keep v1.','决定未来按周发布。'])
})

test('exact first source offsets survive emoji, repeated quotes, CRLF and a longer preceding sentence',()=>{
  const source='🗓 林负责回归。\r\n   负责回归。\n负责回归。\n签字待确认。'
  const groups=excerpts(source)
  assert.equal(groups.tasks.length,2)
  assert.equal(groups.tasks[1].start,source.indexOf('   ')+3)
  for(const {line,start,end} of Object.values(groups).flat())assert.equal(source.slice(start,end),line)
})
test('local calendar stays on the intended day, including leap day and year boundaries',()=>{
  const rows=['2028-02-29T00:00 · A','2028-02-29T23:59 · B','2028-03-01T00:00 · C','2028-02-29 notes','2028-02-30T09:30 · invalid'].map(title=>({title}))
  const grid=monthGrid('2028-02',rows)
  assert.equal(grid.offset,1)
  assert.equal(grid.days.length,29)
  assert.deepEqual(grid.days.at(-1),{date:'2028-02-29',count:2})
  assert.equal(grid.days.filter(d=>d.count>0).length,1)
  assert.equal(monthGrid('2026-12',[]).next,'2027-01')
  assert.equal(monthGrid('2027-01',[]).previous,'2026-12')
  assert.equal(monthGrid('2027-02',[]).days.length,28)
  assert.equal(monthGrid('',[]),null)
  assert.equal(monthGrid('2027-13',[]),null)
})
