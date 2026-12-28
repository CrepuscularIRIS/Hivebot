import {test} from 'node:test'
import assert from 'node:assert/strict'
import {meetingTitle,meetingOf,minutes} from './minutes.mjs'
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
