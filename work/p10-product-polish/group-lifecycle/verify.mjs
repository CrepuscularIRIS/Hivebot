import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {mkdtemp, rmdir} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {duplicatePlan,removalPlan} from '../../../integrations/rakazo/group-rules.mjs'

const rules=createRequire(import.meta.url)(resolve(process.argv[2],'compiler.cjs'))
const bots={target:{name:'Nova'},a:{name:'A'},b:{name:'B'},c:{name:'C'}}
const room={id:'room',name:'Launch',members:['target','a','b','c']}
const state={bots,rooms:{room}}
for (let count=0;count<=3;count++){
  for (let mask=0;mask<2**count;mask++){
    const others=['a','b','c'].slice(0,count)
    room.members=['target',...others]
    others.forEach((id,i)=>{bots[id].hiveArchive=(mask & (1<<i))?'archived':undefined})
    const left=others.filter(id=>!bots[id].hiveArchive).length
    assert.equal(removalPlan(state,'target',rules).dissolved.has(room.id),left<2)
  }
}
delete bots.a.hiveArchive
room.members=['target','a']
assert.deepEqual(duplicatePlan(state,room,rules),{name:'Launch copy',members:['target','a']})
assert.equal(rules.duplicateBotName('__private_id__'),'')
room.name='星'.repeat(54)+'🪶'
const long=duplicatePlan(state,room,rules).name
assert.ok(long.length<=60 && long.isWellFormed() && long.endsWith(' copy'))
bots.a.private=true
assert.throws(()=>duplicatePlan(state,room,rules))
console.log('PASS pinned Rakazo group rule, 15 active/archive combinations, private member, duplicate names and DS-Bot length')

if(process.argv[3]){
  const host = process.argv[3]
  const {install}=await import(pathToFileURL(resolve(host,'browser-plugins.js')))
  const home=await mkdtemp(resolve(tmpdir(),'hive-browser-cleanup-'))
  try{
    const permit=Symbol('test')
    const calls=[]
    const rt={config:{},home,
      plugins:{getActiveMount:()=>({handle:{drop:async id=>{calls.push('drop '+id)}}})},
      async deleteBot(id,received){assert.equal(received,permit);calls.push('delete '+id)}
    }
    install(rt)
    await assert.rejects(rt.deleteBot('target'))
    assert.deepEqual(calls,[])
    await rt.deleteBot('target',permit)
    assert.deepEqual(calls,['delete target','drop target'])
    console.log('PASS installed browser wrapper preserves private permit and cleans up only after successful deletion')
  } finally {await rmdir(home)}
}
