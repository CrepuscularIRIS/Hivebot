import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {beforeSend, replyLimit, beforePrepend, afterPrepend} from '../../../integrations/rakazo/transcript.mjs'

const kit=await import(pathToFileURL(resolve(process.argv[2],'transcript-scroll.mjs')))
const midnight=new Date(2026,11,24).getTime()
assert.ok(kit.needsTimeSeparator(midnight,midnight-1))
assert.ok(kit.needsTimeSeparator(midnight+900000,midnight))
assert.equal(kit.needsTimeSeparator(midnight+899999,midnight),false)
assert.equal(kit.needsTimeSeparator(NaN,midnight),false)
console.log('PASS pinned local midnight, 15 minutes, just below threshold and invalid time')

globalThis.getComputedStyle=()=>({scrollPaddingTop:'80px'})
function row(id,role,y,height=60,turn=1,session='desk'){
  return {
    dataset:{btMessageId:id,btMessageRole:role,btMessageSession:session,btMessageTurn:String(turn)},
    getBoundingClientRect:()=>({top:y+10,height})
  }
}
const node={
  scrollHeight:900,scrollTop:100,clientHeight:600,
  getAttribute:()=> 'false',getBoundingClientRect:()=>({top:10}),
  querySelectorAll:()=>rows
}
let rows=[row('22','response',10)]
const sent={current:beforeSend(node)}
rows.unshift(row('11','response',-80))
assert.equal(replyLimit(node,sent,kit),null)
rows.push(row('23','prompt',72,50,2),row(undefined,'response',132,600,2))
assert.equal(replyLimit(node,sent,kit),152)
node.scrollHeight=752
assert.equal(replyLimit(node,sent,kit),null)
const next={current:beforeSend(node)}
rows[3].dataset.btMessageId='24'
assert.equal(replyLimit(node,next,kit),null)
rows.push(row('25','prompt',24,80,3),row('26','response',104,800,3))
node.scrollHeight=1000
assert.equal(replyLimit(node,next,kit),124)
console.log('PASS existing, prepended, live, committed and later responses with native top padding')

rows=[row('22','response',-60),row('23','prompt',54),row('24','response',128)]
function capture(){
  const keep={}
  keep.current=beforePrepend(node,keep,kit)
  return keep
}
const keep=capture()
// A 360px prepend plus 220px of simultaneous tail growth. Chromium has
// already compensated for 100px. Only 260px of correction remains.
node.scrollTop+=100
node.scrollHeight+=580
rows=[row('23','prompt',20,30,2,'other'),row('23','prompt',314),row('24','response',388)]
assert.equal(afterPrepend(node,keep),460)
assert.equal(afterPrepend(node,keep),680)
const virtual=capture()
rows=[]
node.scrollHeight+=125
assert.equal(afterPrepend(node,virtual),325)
console.log('PASS simultaneous prepend and append, partial native adjustment, identity scoped to session, consumed anchor and virtual fallback')
