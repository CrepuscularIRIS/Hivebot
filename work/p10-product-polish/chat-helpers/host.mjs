// Exercise the installed DS-Bot stop implementation, with inert in-memory service doubles.
import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const {install}=await import(pathToFileURL(resolve(process.argv[2],'turns.js')))
const calls=[]
const root={session:{header:{id:'parent'}},cancel(){calls.push('parent')}}
const child=parentSession=>({
  session:{header:{origin:'subagent',parentSession}},
  cancel(reason){calls.push(['cancel',reason])}
})
const agents=new Map([['parent',root],['child',child('parent')],['orphan',child('unknown')]])
const ctx={on(){},agents,subagents:{interrupt(id,reason){calls.push(['interrupt',id,reason]);return true}}}
const rt={ctx,state:{},load:async()=>{},botOf:id=>id==='parent'?{}:undefined}
install(rt)
for(const [id,parent] of [['parent','parent'],['child','wrong'],['missing','parent'],['orphan','unknown']]){
  assert.equal(await rt.stopSubagent(id,parent),false)
}
assert.deepEqual(calls,[])
assert.equal(await rt.stopSubagent('child','parent'),true)
assert.deepEqual(calls,[['interrupt','child',{kind:'user',parentSessionId:'parent'}],['cancel',{kind:'user'}]])
console.log('PASS installed DS stopSubagent with service doubles: child only; parent, wrong claim, missing and orphan refused')
