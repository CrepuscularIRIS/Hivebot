import assert from 'node:assert/strict'
import {once} from 'node:events'
import {createServer} from 'node:net'
import {mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const app=process.argv[2]&&resolve(process.argv[2],'resources/app')
const integration=resolve('integrations/rakazo')
const shell=app?join(app,'src'):integration
const hostRoot=app?join(app,'node_modules/ds-bot/src/host'):integration
const {serverControls,probeServer}=await import(pathToFileURL(join(shell,'local-server.mjs')))
const {serverIdle}=await import(pathToFileURL(join(hostRoot,'server-idle.mjs')))
const noop=()=>({})
const runtime={state:{rooms:{room:{id:'room'}}},workView:noop,roomWorkView:noop,
  turnsView:noop,agentWorkView:noop,readOnly(){}}
assert.equal(serverIdle(runtime),'idle')
for(const key of ['workView','roomWorkView','agentWorkView','turnsView','waitingView'])
  assert.equal(serverIdle({...runtime,[key]:()=>({x:1})}),'busy')
assert.equal(serverIdle({...runtime,roomActive:()=>true}),'busy')
assert.equal(serverIdle({...runtime,workView:undefined}),'unknown')
assert.equal(serverIdle({...runtime,turnsView:()=>{throw Error()}}),'unknown')
assert.equal(serverIdle({...runtime,readOnly:()=>true}),'readonly')
let listener=null
const host={onMessage(fn){listener=fn;return ()=>{listener=null}},
  send({id,type}){
    assert.equal(type,'hive:server-check')
    listener({id,type,result:'busy'})
    listener({id:'other',type:'hive:server-result',result:'busy'})
    listener({id,type:'hive:server-result',result:'idle'})
  }}
assert.equal(await probeServer(host),'idle')
assert.equal(listener,null)
for(const send of [()=>{},()=>{throw Error()}]){
  assert.equal(await probeServer({...host,send},10),'unknown')
  assert.equal(listener,null)
}
console.log('PASS private IPC, wrong responses ignored, timeout cleanup, idle, work, approval, read-only and unknown')
let frame={},attempt=1,time=0,stops=0,probe=()=>probeServer(host)
const target={port:17890,host,previous:17888}
const current=()=>frame?{...target,frame,attempt}:undefined
const call=serverControls({current,probe:()=>probe(),now:()=>time,pause:()=>{stops++}})
const request=(op,confirmation)=>call(null,{op,confirmation})
const prepare=async()=>(await request('prepare')).confirmation
assert.deepEqual(await request('status'),{port:17890,previous:17888})
assert.equal((await request('stop')).error,'expired')
assert.equal((await request('bad')).error,'unknown')
let token=await prepare()
await request('cancel')
assert.equal((await request('stop',token)).error,'expired')
for(const change of [()=>{attempt++},()=>{frame={}},()=>{time+=30000},()=>{target.host={...host}}]){
  token=await prepare()
  change()
  assert.equal((await request('stop',token)).error,'expired')
}
token=await prepare()
probe=()=>Promise.resolve('busy')
assert.equal((await request('stop',token)).error,'busy')
probe=()=>Promise.resolve('idle')
assert.equal((await request('stop',token)).error,'expired')
const deferred=Promise.withResolvers()
token=await prepare()
probe=()=>deferred.promise
const first=request('stop',token)
assert.equal((await request('stop',token)).error,'busy')
frame={}
deferred.resolve('idle')
assert.equal((await first).error,'unavailable')
assert.equal(stops,0)
token=await prepare()
assert.equal((await request('stop',token)).stopping,true)
assert.equal((await request('stop',token)).error,'expired')
assert.equal(stops,1)
frame=null
assert.equal((await request('status')).error,'unavailable')
console.log('PASS no launch URL or token, cancel, TTL, host/frame/attempt changes, second check, duplicate stop and one-shot consent')

let taken
const transfer=serverControls({current:()=>({...target,frame,attempt}),probe,
  pause:(_,zh,rows)=>{taken={zh,rows}}})
async function handoff(drafts){
  const {confirmation}=await transfer(null,{op:'prepare'})
  return transfer(null,{op:'stop',zh:true,confirmation,drafts})
}
const row={chatId:'bot',part:'part',text:'unsent'}
for(const invalid of [{},[null],[{...row,part:0}],Array(2049).fill(row),[{...row,text:'大'.repeat(1400000)}]]){
  assert.equal((await handoff(invalid)).error,'draft')
  assert.equal(taken,undefined)
}
assert.deepEqual(await handoff([{...row,unknown:'discard'}]),{stopping:true})
assert.deepEqual(taken,{zh:true,rows:[row]})
console.log('PASS malformed and oversized transfers refused, plain text fields only')

if(app){
  const {hostPort}=await import(pathToFileURL(join(shell,'host-port.mjs')))
  const dir=mkdtempSync(join(tmpdir(),'hive-server-'))
  const file=join(dir,'host-port.json')
  const blocker=createServer()
  try{
    const port=await hostPort(file)
    assert.equal(await hostPort(file),port)
    blocker.listen(port,'127.0.0.1')
    await once(blocker,'listening')
    let conflict
    const replaced=await hostPort(file,old=>{conflict=old})
    assert.equal(conflict,port)
    assert.notEqual(replaced,port)
    assert.deepEqual(JSON.parse(readFileSync(file,'utf8')),{port:replaced})
    assert.equal(await hostPort(file,old=>{conflict=old}),replaced)
    assert.equal(conflict,undefined)
    assert.ok(blocker.listening)
    console.log('PASS native port selection, conflict notice, persisted replacement, no takeover')
  }finally{blocker.close();rmSync(dir,{recursive:true,force:true})}
}
