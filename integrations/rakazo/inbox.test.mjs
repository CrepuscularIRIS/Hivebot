import test from 'node:test'
import assert from 'node:assert/strict'
import { partition, listable } from './inbox-store.mjs'
import { chatState, createInbox, nextWake, update, validShelf, wakeDay, wakeTime } from './shelf.mjs'

test('absolute timers and local mornings cross year boundaries and skip the current Monday',()=>{
  const date = new Date(2026,11,28,8,15)
  assert.equal(date.getDay(),1)
  const now = +date
  assert.equal(wakeTime('nextWeek',now),+new Date(2027,0,4,9))
  assert.equal(wakeTime('tomorrow',now),+new Date(2026,11,29,9))
  assert.equal(wakeTime('threeHours',now)-now,10800000)
  assert.deepEqual(wakeDay(wakeTime('nextWeek',now),now),{month:'short',day:'numeric'})
  assert.deepEqual(wakeDay(wakeTime('tomorrow',now),now),{weekday:'short'})
  assert.equal(wakeDay(wakeTime('hour',now),now),null)
})

test('pending questions stay in the inbox, future snoozes out of both lists, Chief stays visible',()=>{
  const roster={mainBotIds:['lead'],inbox:{items:[{roomId:'r',botId:'w'},{botId:'a'}]}}
  const entries=['bot:lead','bot:w','room:r','bot:a','bot:b','bot:c'].map(key=>{
    const [kind,id]=key.split(':')
    return {kind,item:{id}}
  })
  const records={'bot:lead':400,'bot:w':700,'room:r':410,'bot:a':'archive','bot:b':'archive','bot:c':399}
  const snap={now:400,records}
  const {order,snoozed,archived}=partition(entries,roster,snap)
  assert.deepEqual(snoozed,[entries[2],entries[1]])
  assert.deepEqual(archived,[entries[4]])
  assert.equal(new Set([...order,...snoozed,...archived]).size,entries.length)
  assert.deepEqual(order,[entries[0],entries[3],entries[5]])
  assert.deepEqual(order,entries.filter(e=>listable(roster,e,snap)))
  assert.equal(nextWake(records,400),410)
  assert.equal(nextWake(records,700),null)
  assert.equal(chatState(roster,'room','r',records,410),'woke')
  assert.equal(chatState(roster,'bot','w',records,410),'snoozed')
  assert.equal(roster.inbox.items.length,2)
})

test('opening a woken chat only acknowledges that deadline, never an unrelated or newer choice',()=>{
  const one={'room:r':100,'bot:s':25}
  assert.deepEqual(update(one,'room:r','ack',101,100),{'bot:s':25})
  assert.deepEqual(update(one,'room:r','ack',99,100),one)
  for(const action of ['tomorrow','archive','nextWeek']){
    const changed=update(one,'room:r',action,103)
    assert.deepEqual(update(changed,'room:r','ack',105,100),changed)
  }
  for(const bad of [null, [],{'room:r':-1},{'bot:':1},{'agent:x':3},{'bot:s':'100'}]){
    assert.equal(validShelf(bad),false)
    assert.throws(()=>update(bad,'room:r','hour'))
  }
})

test('quick undo wins against a delayed response, failed write reloads last durable choice',async()=>{
  const replies=[], snapshots=[]
  const save=createInbox(req=>new Promise(resolve=>replies.push({resolve,req})),
    (records,error)=>snapshots.push({records,error}))
  const a=save('bot:x','hour')
  const b=save('bot:x','restore')
  assert.deepEqual(snapshots.at(-1).records,{})
  replies[1].resolve({records:{}})
  await b
  replies[0].resolve({records:{'bot:x':1000}})
  await a
  assert.deepEqual(snapshots.at(-1),{records:{},error:false})
  const c=save('room:r','archive')
  replies[2].resolve({error:'shelf'})
  await new Promise(resolve=>setImmediate(resolve))
  assert.equal(replies[3].req.op,'shelf')
  replies[3].resolve({records:{'bot:x':1001}})
  await c
  assert.deepEqual(snapshots.at(-1),{records:{'bot:x':1001},error:true})
})

test('failed save and recovery read preserve previously acknowledged records until retry',async()=>{
  let offline = false
  const saved = {'bot:a':'archive','room:b':200}
  let latest
  const send = async () => {
    if (offline) throw Error('disconnected')
    return {records:saved}
  }
  const change=createInbox(send,(records,error)=>{latest={records,error}})
  await change()
  offline=true
  await change('bot:a','restore')
  assert.deepEqual(latest,{records:saved,error:true})
  await change()
  assert.deepEqual(latest,{records:saved,error:true})
  offline=false
  await change()
  assert.deepEqual(latest,{records:saved,error:false})
})
