import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const kit=pathToFileURL(resolve(process.argv[2],'tickets.mjs'))
const {board,statuses,priorities}=await import(kit.href)
assert.deepEqual(Object.keys(statuses),['todo','doing','review','blocked','done','closed'])
assert.deepEqual(Object.keys(priorities),['low','normal','high','urgent'])
const src=readFileSync(new URL('../../../integrations/rakazo/ticket-store.mjs',import.meta.url),'utf8')
  .replace('./upstream/page-kit/tickets.mjs',kit.href)
const {saveTicket}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'))
const room={id:'group',members:['a','b']}
let fail=false,race=false,count=0,expected,readonly
const rt={
  roomOf:id=>id===room.id?room:undefined,state:{bots:{a:{name:'A'},b:{name:'B'}}},
  readOnly:()=>readonly,checkAwake:id=>assert(!rt.state.bots[id]?.hiveArchive),
  async save(job){
    assert(job.required && job.syncRename)
    const old=JSON.stringify(room)
    const reset=job.stage()
    assert.notEqual(JSON.stringify(room),old)
    reset()
    assert.equal(JSON.stringify(room),old)
    if(fail)throw new Error('Disk error')
    if(race)room.tasks[expected.id].progress='native progress'
    job.beforeCommit()
    job.commit()
  },
  async sendUser(message){
    count++
    assert.equal(message.sessionId,room.id)
    assert.match(message.content[0].text,/^@A \[t_1234abcd\]/)
    assert(!message.content[0].text.includes('@B'))
    throw new Error('No acknowledgement')
  }
}
const create={roomId:room.id,nonce:'1234abcd',op:'tickets/create',dispatch:true,
  input:{title:'Review @B',description:'Notes',priority:'urgent',assigneeBotId:'a'}}
fail=true
await assert.rejects(saveTicket(rt,create),/Disk/)
assert(!room.tasks && !count)
fail=false
const saved=await saveTicket(rt,create)
assert(saved.uncertain && count===1)
expected=structuredClone(saved.task)
const id=expected.id
await assert.rejects(saveTicket(rt,create))
assert.equal(count,1)
const move=status=>saveTicket(rt,{roomId:room.id,op:'tickets/move',before:expected,input:{id,status}})
await assert.rejects(move('done'))
await assert.rejects(move(['review']))
await assert.rejects(saveTicket(rt,{...create,roomId:'other'}))
await assert.rejects(saveTicket(rt,{...create,nonce:'33333333',input:{...create.input,assigneeBotId:'outside'}}))
race=true
await assert.rejects(move('review'),/changed/)
race=false
await assert.rejects(move('closed'))
assert.equal(room.tasks[id].progress,'native progress')
readonly='locked'
expected=structuredClone(room.tasks[id])
await assert.rejects(move('closed'))
readonly=undefined
console.log('PASS staged save rollback, native change during commit, missing result, duplicate admission, read-only and group ownership')

const seen=new Set()
const source=board(async(_,op,input)=>{
  seen.add(op)
  if(op==='tickets/list')return {tickets:[{id,title:'Legacy',assigneeBotId:'a'}]}
  if(op==='tickets/get')return {id:input.id,title:'Title',archivedAt:null}
  if(op==='tickets/comments')return [{authorBotId:'b',body:'OK',createdAt:'2026-12-26T00:00:00Z'}]
  const result=await saveTicket(rt,{op,input,roomId:room.id,nonce:'4321abcd',before:expected})
  if(op!=='tickets/create')expected=structuredClone(result.task)
},id=>rt.state.bots[id].name,()=>false)
assert.equal((await source.boardTickets([0,{},false])).tickets[0].owner,'A')
assert.deepEqual((await source.boardTickets([0,{},true])).tickets,[])
assert.equal((await source.ticketShown([id])).comments[0].author,'B')
await assert.rejects(source.createTicket([' ','','a','low']))
await source.createTicket(['Separate task','','a','low'])
await source.changeTicket([id,'status','review'])
await source.changeTicket([id,'owner','b'])
await source.changeTicket([id,'priority','high'])
await source.saveTicketText([id,'  Proposal  ','Detailed'])
await source.commentTicket([id,'  Ready  '])
await source.archiveTicket([id,true])
assert(expected.boardArchivedAt && expected.notes[0].text==='Ready' && expected.goal==='Proposal' &&
  expected.botId==='b' && expected.priority==='high')
await source.archiveTicket([id,false])
assert(!expected.boardArchivedAt)
assert.equal(seen.size,7)
console.log('PASS pinned Exact boardSources with local transport, legacy archive, labels, comments, seven client operations',Array.from(seen))
room.tasks[id].flowTask='flow/t1/0'
expected=structuredClone(room.tasks[id])
await assert.rejects(move('closed'))
await assert.rejects(source.changeTicket([id,'owner','a']))
await assert.rejects(source.saveTicketText([id,'Fake','']))
room.goal={flow:1,status:'active'}
await assert.rejects(saveTicket(rt,{...create,nonce:'abcd5555'}),/Pstack/)
assert.equal(count,1)
console.log('PASS Pstack assignment, title and status guards, no second wakeup')

if(process.argv[3]){
  const {install}=await import(pathToFileURL(resolve(process.argv[3],'channel.js')))
  const fixture=desktop=>{
    process.env.DS_BOT_APP=desktop?'1':'0'
    let phone
    const group={id:'group',members:['a','b']}
    const host={
      ctx:{on(){},effect(){}}, state:{bots:rt.state.bots,rooms:{group},agents:{}},
      roomOf:id=>id===group.id?group:undefined,
      chatOf:id=>id, checkAwake(){}, async load(){},async refresh(){},readOnly:()=>readonly,
      phoneServe(fn){phone=fn},save:rt.save,
    }
    install(host)
    return {host,phone,group}
  }
  const {host,phone,group}=fixture(true)
  const endpoint='ticket-edit'
  const body={...create,dispatch:false}
  assert.equal((await phone(endpoint,body)).error.code,'bot/refused')
  assert.equal((await host.channelCall(endpoint,body,null,{validatePageAsk(){}})).error.code,'bot/refused')
  readonly='readonly'
  assert.equal((await host.channelCall(endpoint,body)).error.code,'bot/read-only')
  readonly=undefined
  assert.equal(group.tasks,undefined)
  host.save=async job=>{job.stage()();job.beforeCommit();job.commit()}
  const answer=await host.channelCall(endpoint,body)
  assert.equal(answer.ok,true,JSON.stringify(answer))
  assert.equal(group.tasks[id].goal,create.input.title)
  assert.equal((await fixture(false).host.channelCall(endpoint,body)).error.code,'bot/refused')
  console.log('PASS installed DS-Bot channel rejects phone, page, read-only and non-desktop requests')
}

if(process.argv[3]){
  const {install}=await import(pathToFileURL(resolve(process.argv[3],'tasks.js')))
  const group={id:'group',name:'Launch',members:['a','b']}
  let persisted,starts=0
  const host={
    teamTools:[],groupOwners:new Map([['a',{roomId:group.id}],['b',{roomId:group.id}]]),
    isMain:()=>false,isAdminOf:()=>false,state:{bots:rt.state.bots},selfOf:id=>id,botOf:id=>rt.state.bots[id],
    readOnly:()=>undefined,checkAwake(){},load:async()=>{},roomOf:id=>id===group.id?group:undefined,
    async save(job){
      if(job){
        const undo=job.stage()
        const staged=JSON.stringify(group)
        undo()
        job.beforeCommit()
        job.commit()
        assert.equal(staged,JSON.stringify(group))
      }
      persisted=JSON.stringify(group)
    },
    async sendUser(){starts++},
  }
  install(host)
  const tool=host.teamTools.find(t=>t.name==='group_task')
  const act=(id,action,member)=>tool.execute({id,action,status:'review',progress:'Ready',result:'Reviewed '+id},{agent:{id:member}})
  for(let i=1;i<=20;i++){
    const member=i%2?'a':'b'
    const req={...create,nonce:i.toString(16).padStart(8,'0'),input:{...create.input,assigneeBotId:member}}
    const {task}=await saveTicket(host,req)
    const snapshot=structuredClone(task)
    await assert.rejects(saveTicket(host,req))
    assert.match(await act(task.id,'complete',member==='a'?'b':'a'),/another member/)
    await act(task.id,'update',member)
    assert.equal(group.tasks[task.id].status,'review')
    await assert.rejects(saveTicket(host,{op:'tickets/move',roomId:group.id,input:{id:task.id,status:'closed'},before:snapshot}))
    await act(task.id,'complete',member)
    Object.assign(group,JSON.parse(persisted))
    assert.equal(group.tasks[task.id].result,'Reviewed '+task.id)
    assert.equal(Object.keys(group.tasks).length,i)
  }
  assert.equal(starts,20)
  console.log('PASS 20 adapter rounds with installed group_task and in-memory JSON reload, alternating owner, stale edits and duplicate delivery refused')
}
