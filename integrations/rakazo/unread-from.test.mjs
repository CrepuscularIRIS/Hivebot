import {test} from 'node:test'
import assert from 'node:assert/strict'
import {acknowledge,boundary,origin,writeMark} from './unread-from.mjs'

const sid='team'
const from={sessionId:sid,role:'response',messageId:'line:3',token:'a'}
const visit={entered:55,from}
const ask={kind:'user',seq:3,time:50}
const reply={kind:'post',messageId:'line:3',time:50}

test('one profile write preserves DS boolean flags, no content, explicit read removes anchor',()=>{
  const marks=writeMark({elsewhere:true},sid,true,{...from,text:'private',path:'private'},'a')
  assert.equal(marks.team,true)
  assert.deepEqual(origin(marks,sid),from)
  assert.ok(!JSON.stringify(marks).includes('private'))
  assert.deepEqual(writeMark(marks,sid,false),{elsewhere:true})
  assert.deepEqual(writeMark(marks,sid,true),{elsewhere:true,team:true})
  assert.equal(origin({...marks,team:false},sid),undefined)
})
test('old render cannot consume a repeated mark at the same anchor or a plain mark',()=>{
  const a=writeMark({},sid,true,from,'a')
  const b=writeMark(a,sid,true,from,'b')
  assert.equal(acknowledge(b,sid,'a'),b)
  assert.deepEqual(acknowledge(b,sid,'b'),{})
  assert.deepEqual(acknowledge({team:true},sid,'a'),{team:true})
})
test('group line belongs to one part even with duplicate numbering, time, role and text',()=>{
  const rows=[ask,{...reply,sessionId:'old'},reply]
  assert.equal(boundary(rows,sid,visit).divider,reply)
  assert.equal(boundary(rows.slice(0,2),sid,visit),null)
  assert.equal(boundary([ask,{...reply,messageId:'line:4'}],sid,visit),null)
  assert.equal(boundary([reply],sid,visit).divider,null)
  assert.equal(boundary([reply],sid,visit,true).divider,reply)
  assert.equal(boundary([...rows,{kind:'user',seq:5,time:56}],sid,visit).divider,null)
})
test('first incoming after a prompt; activity, pending chunks and own messages never start it',()=>{
  const own={...visit,from:{...from,role:'prompt',messageId:'event:3'}}
  const rows=[ask,{kind:'assistant',seq:4,texts:[]},{kind:'tool'}, {...ask,seq:6},
    {kind:'assistant',seq:7,texts:['still writing'],streaming:true}]
  assert.equal(boundary(rows,sid,own).divider,null)
  const answer={kind:'assistant',seq:9,texts:['done']}
  assert.equal(boundary([...rows,answer],sid,own).divider,answer)
  assert.equal(boundary([ask,reply],sid,own).divider,reply)
})
