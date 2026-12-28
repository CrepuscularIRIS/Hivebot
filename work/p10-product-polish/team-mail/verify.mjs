// Test only the packaged team bridge and an in-memory mail service.
import assert from 'node:assert/strict'
import {EventEmitter} from 'node:events'
import {randomUUID} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const {dispatchTeam}=await import(pathToFileURL(resolve(process.argv[2],'resources/app/src/team-session.mjs')))
const origin='https://example.test'
const user={id:randomUUID(),email:'reader@example.test'}
const sender=new EventEmitter()
const spaces=[{id:'a',name:'Apple'},{id:'b',name:'Pear'}]
let billing=true,swap=false,fail=0
const writes=[],violations=[]
const jar={clearStorageData:async()=>{},async fetch(url,init){
  if(!url.startsWith(origin+'/') || init.redirect!=='error' || init.headers.get('origin')!==origin)
    violations.push('origin')
  const reply=Response.json
  const rpc=json=>reply({json})
  const path=new URL(url).pathname
  if(path==='/api/auth/sign-in/email'||path==='/api/auth/get-session')return reply({user})
  if(path==='/api/auth/sign-out')return reply({success:true})
  if(init.headers.get('x-rakazo-expected-user-id')!==user.id)violations.push('identity')
  if(path==='/rpc/spaces/list')return rpc({current:spaces[0],spaces})
  const space=init.headers.get('x-rakazo-space-id')
  if(!['a','b'].includes(space))violations.push('space')
  if(path==='/rpc/me')return rpc({userId:swap?'other':user.id,spaceId:space,billingEnabled:billing})
  const value=JSON.parse(init.body).json
  if(path.startsWith('/rpc/mail/') && space!=='b')violations.push('scope')
  if(path==='/rpc/mail/mailboxes')return fail===403?new Response('DO_NOT_SHOW',{status:403}):
    rpc([{id:box,address:'bot@example.test',displayName:'Lead',unreadCount:1,other:'DO_NOT_SHOW'}])
  if(path.startsWith('/rpc/mail/')&&value?.mailboxId!==box)violations.push('mailbox')
  if(path==='/rpc/mail/labels/list')return rpc([{id:'label',name:'Work',mailboxId:box}])
  if(path==='/rpc/mail/threads')return rpc({threads:[{id:'thread',mailboxId:box,subject:'Notes',
      lastMessageId:'m1',unread:true,archived:false,other:'DO_NOT_SHOW'}]})
  if(path==='/rpc/mail/thread')return rpc({id:'thread',mailboxId:box,subject:'Notes',labels:[],
    messages:[...(replyAfter?[{id:'earlier',mailboxId:box,threadId:'thread',to:[],cc:[],attachments:[],
      sent:false,fromAddress:'other@example.test',text:'Initial'}]:[]),{id:last,sent:replyAfter,mailboxId:other?'other':box,threadId:'thread',to:[],cc:[],attachments:[{name:'hello.txt',artifactId:'DO_NOT_SHOW'}],
      fromAddress:'other@example.test',text:'<img src=x>',extra:'DO_NOT_SHOW'}]})
  if(path.startsWith('/rpc/mail/')){
    writes.push([path,value])
    if(fail==='lost')throw Error('DO_NOT_SHOW')
    if(fail)return new Response('DO_NOT_SHOW',{status:fail})
    if(path==='/rpc/mail/send')return rpc({id:'DO_NOT_SHOW',threadId:'thread'})
    if(path==='/rpc/mail/setThreadState')return rpc({threadId:'thread',updated:1})
    if(path==='/rpc/mail/labels/setOnThread')return rpc([{id:'label',mailboxId:box}])
    if(path==='/rpc/mail/labels/delete')return rpc({ok:true})
    if(path==='/rpc/mail/labels/create')return rpc({id:'label',name:value.name,mailboxId:box})
  }
  violations.push(path)
  throw Error('unexpected')
}}
const {id}=await dispatchTeam(sender,{op:'prepare',origin},{fromPartition:()=>jar})
await dispatchTeam(sender,{id,op:'login',email:user.email,password:randomUUID()})
let ticket
let box='box',last='m1',other=false,replyAfter=false
async function run(mode,extra={},expected){
  const result=await dispatchTeam(sender,{op:'mail',id,ticket,mode,...extra})
  if(result.ticket)ticket=result.ticket
  assert.equal(result.error,expected,mode+' returned '+result.error)
  for(const value of ['DO_NOT_SHOW',user.id,user.email])
    assert.ok(!JSON.stringify(result).includes(value))
  return result.mail
}
const open=()=>run('open',{spaceId:'b'})
async function thread(){
  await open()
  return run('thread',{rowId:'thread'})
}
const input={action:'send',to:'to@example.test',cc:'cc@example.test',subject:'Notes',text:'hello'}
fail=403
await run('open',{spaceId:'b'},'mailDenied')
fail=0
assert.equal((await thread()).thread.messages[0].text,'<img src=x>')
assert.deepEqual(writes,[])
last='m2'
await run('state',{action:'archive',throughMessageId:last})
assert.deepEqual(writes.pop(),['/rpc/mail/setThreadState',{mailboxId:'box',threadId:'thread',throughMessageId:'m1',archived:true}])
await thread()
await run('review',{action:'label',rowId:'label'})
last='m3'
await run('apply',{},'mailChanged')
await thread()
await run('review',{action:'label',rowId:'label'})
await run('apply')
assert.deepEqual(writes.pop()[1].labelIds,['label'])
await open()
await run('review',{action:'create',name:'Work'})
await run('apply')
assert.equal(writes.pop()[0],'/rpc/mail/labels/create')
await open()
await run('review',{action:'delete',rowId:'label'})
await run('apply')
assert.equal(writes.pop()[0],'/rpc/mail/labels/delete')
console.log('PASS mailbox scope, read without receipt, archive through last seen message, stale and confirmed labels')
await open()
const checked=await run('review',{...input,to:'Peer <Peer@EXAMPLE.test>, "Team, Day" <day@example.test>',cc:'a@one.test b@two.test'})
assert.deepEqual(checked.review.value.to,['Peer@example.test','day@example.test'])
assert.deepEqual(checked.review.value.cc,['a@one.test','b@two.test'])
assert.equal(checked.review.value.inReplyToMessageId,undefined)
await run('edit')
await thread()
const noSubject=await run('review',{...input,subject:''})
assert.equal(noSubject.review.value.inReplyToMessageId,last)
await run('edit')
console.log('PASS named recipients and spaced copies, blank subject allowed on replies only')
for(const invalid of [{subject:''},{subject:'    '},{to:'user@example.test <other@example.test>'},{to:''},{to:'a@b.test\nCc: a@example.test'},{cc:input.to},{text:'x'.repeat(20001)},{subject:'\u202efake'}]){
  await open()
  await run('review',{...input,...invalid},'mailInput')
}
await open()
other=true
await run('thread',{rowId:'thread'},'mailChanged')
other=false
await thread()
await run('review',input)
swap=true
await run('apply',{},'mailChanged')
swap=false
await thread()
await run('review',input)
box='new'
await run('apply',{},'mailChanged')
box='box'
await thread()
await run('review',input)
await run('edit')
await run('apply',{},'mailChanged')
assert.deepEqual(writes,[])
await thread()
await run('review',input)
const used=ticket
await run('apply',{to:'attacker@example.test',text:'replacement'})
await run('apply',{ticket:used},'mailChanged')
assert.deepEqual(writes.pop(),['/rpc/mail/send',{mailboxId:box,to:[input.to],cc:[input.cc],subject:'Notes',text:'hello',inReplyToMessageId:'m3'}])
replyAfter=true
await thread()
await run('review',input)
await run('apply')
assert.equal(writes.pop()[1].inReplyToMessageId,'earlier')
console.log('PASS continued reply references the latest incoming message after an outgoing follow-up')
for(const [fault,error] of [[409,'mailUnknown'],[429,'mailLimit'],[500,'network'],['lost','network']]){
  await open()
  await run('review',input)
  fail=fault
  await run('apply',{},error)
  fail=0
  await run('apply',{},'mailChanged')
  assert.equal(writes.pop()[0],'/rpc/mail/send')
}
assert.deepEqual(writes,[])
assert.deepEqual(violations,[])
await dispatchTeam(sender,{id,op:'close'})
console.log('PASS stale target, changed actor, malformed addresses, one reviewed send, no replay after lost response')
