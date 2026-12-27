import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {childSummary,directHelpers} from '../../../integrations/rakazo/helper-state.mjs'

const kit=await import(pathToFileURL(resolve(process.argv[2],'helper.mjs')))
const item=(childSessionId,mode='continuable')=>({childSessionId,mode})
assert.deepEqual(directHelpers('dm',[item('dm'),item('other','external'),item('old','unknown'),
  item('A'),item('B','one-shot'),item('A')]),[item('A'),item('B','one-shot')])
const header={id:'A',parentSession:'dm',origin:'subagent'}
const events=[]
const current=(h=header)=>childSummary({header:h,events},'dm','A',kit)
for(const h of [{id:'B'},{parentSession:'elsewhere'},{origin:'side'}])assert.equal(current({...header,...h}),null)
assert.equal(current().state,'unknown')
let turn=0
const add=(type,data={})=>events.push({type,data:{turn,...data}})
const end=kind=>add('turn/end',{reason:{kind}})
const text=text=>({type:'text',text})
const say=(...content)=>add('assistant/message',{message:{content}})
add('turn/start')
say({type:'reasoning',text:'hidden'},text('progress'),{type:'tool-call',name:'try'})
add('tool/call',{name:'read_file',arguments:'private'})
add('tool/call',{name:'read_file'})
add('tool/result',{message:{content:[text('hidden')]}})
assert.deepEqual(current(),{state:'running',turn:0,body:'progress',tools:[['read_file',2]]})
end('aborted')
assert.deepEqual([current().state,current().body],['stopped',''])
for(const reason of ['error','max-tokens','refusal']){
  turn++
  add('turn/start')
  say(text('stopped'))
  end(reason)
  assert.deepEqual(current(),{turn,state:'failed',tools:[],body:''})
}
turn++
add('turn/start')
assert.equal(current().body,'')
say(text('**Report**'))
end('completed')
assert.deepEqual(current(),{turn,state:'completed',tools:[],body:'**Report**'})
turn++
add('turn/start')
say(text('partial'),{type:'tool-call'})
end('completed')
assert.equal(current().body,'')
assert.equal(kit.helperCardState({status:'failed',result:'stopped',progress:'...'}).stopped,true)
console.log('PASS upstream helper card, direct scope, latest turn, activity, output, stop vs failure, no private blocks')
