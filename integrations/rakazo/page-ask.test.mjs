import {test} from 'node:test'
import assert from 'node:assert/strict'
import {answer,pageAsks,settled} from './page-ask.mjs'
import {buttonPage,question} from './page-buttons.mjs'

const source='const App = () => <Page title="Plan"><Button label="Ask" onClick={() => askBot("Next?")} /></Page>;\nexport default App;\n'
const doc=()=>({id:'abc',title:'Plan [draft]',version:1,botId:'nova',blocks:[{kind:'text',text:source}]})
const preview={op:'ask-preview',pageId:'abc',expected:1,index:0,text:'Next?'}
const start={type:'turn/start',seq:1,data:{turn:2}}
const user={type:'user/message',seq:2,data:{source:{kind:'user',rpcId:'id'}}}
const end={type:'turn/end',seq:4,data:{turn:2}}
const match={kind:'settled',seq:2,turn:2}
const reply={kind:'bot',botId:'nova',sessionId:'team',turn:2,seq:3,messageId:'line:4',text:'Next week.'}

test('only literal Page Kit questions on bound pages are active',()=>{
  assert.deepEqual(buttonPage(doc()),[{label:'Ask',text:'Next?',index:0}])
  assert.equal(buttonPage({...doc(),botId:null}),null)
  for(const text of [source+'other()',source.replace('Next?',' '),source.replace('"Next?"','fn()'),
    source.replace('askBot','other'),source.replace('<Button','<Text>{fn()}</Text><Button')]){
    assert.equal(buttonPage({...doc(),blocks:[{kind:'text',text}]}),null)
  }
  for(const value of [null,0,'  ','🙂'.repeat(1001)])assert.throws(()=>question(value))
  assert.equal(question(' '+'🙂'.repeat(1000)+' ').length,2000)
})
test('exact request, terminal turn and visible answer only',()=>{
  assert.deepEqual(settled([start,user,end],'id'),match)
  assert.equal(settled([start,user,end],'wrong').kind,'working')
  assert.equal(settled([start,user],'id').kind,'working')
  assert.equal(settled([start,user,{...end,data:{reason:{kind:'cancelled'}}}],'id').kind,'failed')
  assert.equal(settled([start,user,user,end],'id').reason,'ambiguous')
  const junk=[{...reply,seq:1},{...reply,turn:3},{...reply,live:true},{...reply,kind:'tool'}]
  assert.equal(answer(junk,match,{},x=>x).reason,'empty')
  assert.equal(answer([...junk,reply],match,{},x=>x.replace('week','month')).text,'Next month.')
  assert.equal(answer([{...reply,text:'x'.repeat(21111)}],match,{},x=>x).text.length,20000)
  const group={botId:'nova',groupId:'g',sessionId:'team',requestId:'id'}
  const sender={kind:'user',turn:2,requestId:'id',sessionId:'team'}
  assert.equal(answer([reply],match,group,x=>x).reason,'ambiguous')
  const rows=[reply,sender,{...reply,botId:'lead'},{...reply,sessionId:'old'},{...reply,live:true},reply]
  assert.deepEqual(answer(rows,match,group,x=>x),{kind:'answer',text:reply.text})
})

function fixture(){
  const page=doc(),sent=[],bot={id:'nova',name:'Nova',model:'model'}
  let clock=0
  const rt={botOf:()=>bot,chatOf:()=>bot.id,teamWriteLease:()=>1,
    hivePageStore:()=>({request:async()=>page}),
    channelCall:async(op,req,signal,meta)=>{
      assert.equal(op,'send')
      await meta.validatePageAsk()
      sent.push(req)
      return {ok:true}
    },state:{},readSessionEvidence:async()=>({status:'ok',events:[start,
      {...user,data:{source:{kind:'user',rpcId:sent[0].requestId}}},end]}),displayItems:()=>[reply]}
  const ask=pageAsks(rt,()=>({found:[bot]}),x=>x,()=>clock)
  return {page,rt,bot,ask,sent,tick:ms=>clock+=ms}
}
const send=clientNonce=>({op:'ask-send',consent:true,clientNonce,pageId:'abc'})
test('one approval, one queue admission even on retry, no supplied destination',async()=>{
  const {ask,sent}=fixture()
  for(const data of [{index:9},{text:'other'},{expected:2}])await assert.rejects(ask({...preview,...data}))
  const {clientNonce}=await ask(preview)
  const req=send(clientNonce)
  await assert.rejects(ask({...req,consent:false}))
  await assert.rejects(ask({...req,pageId:'def'}))
  assert.equal(sent.length,0)
  await Promise.all([ask({...req,sessionId:'admin',text:'other'}),ask(req)])
  assert.deepEqual(sent,[{sessionId:'nova',text:'> [Plan \\[draft\\]](page:abc)\n\nNext?',
    requestId:'page-ask:'+clientNonce,mode:'queue',fresh:true}])
  assert.equal((await ask({...req,op:'ask-status'})).text,reply.text)
  await ask({...req,op:'ask-dismiss'})
  await assert.rejects(ask(req))
})
test('recheck version, scope, session, model and timeout before disclosure',async()=>{
  for(const mutate of [f=>f.page.version++,f=>f.page.botId=null,f=>f.rt.chatOf=()=>'new',f=>f.bot.model='changed']){
    const f=fixture()
    const req=send((await f.ask(preview)).clientNonce)
    mutate(f)
    await assert.rejects(f.ask(req))
    assert.equal(f.sent.length,0)
  }
  const f=fixture()
  const req=send((await f.ask(preview)).clientNonce)
  await f.ask(req)
  f.tick(600000)
  assert.equal((await f.ask({...req,op:'ask-status'})).reason,'timeout')
  f.tick(61000)
  await assert.rejects(f.ask(req))
})
test('group question can go only to a current member, no external bridge',async()=>{
  const {page,rt,ask,sent}=fixture()
  page.groupId='group'
  const room={id:'group',members:['nova'],name:'Launch'}
  rt.roomOf=()=>room
  rt.sessionOfRoom=()=>'team'
  rt.roomHasImOrigin=()=>true
  await assert.rejects(ask(preview))
  rt.roomHasImOrigin=()=>false
  const p=await ask(preview)
  assert.equal(p.group,'Launch')
  await ask(send(p.clientNonce))
  assert.match(sent[0].text,/\n\n@Nova Next\?$/)
  const req=send((await ask(preview)).clientNonce)
  room.members=[]
  await assert.rejects(ask(req))
  assert.equal(sent.length,1)
})
test('room relay can settle before its member, while ledger publication lags',async()=>{
  const {page,rt,ask,sent,tick}=fixture()
  page.groupId='group'
  const room={id:'group',members:['nova'],name:'Launch'}
  rt.roomOf=()=>room
  rt.sessionOfRoom=()=>'team'
  const req=send((await ask(preview)).clientNonce)
  await ask(req)
  const poll=()=>ask({...req,op:'ask-status'})
  rt.roomActive=()=>true
  assert.equal((await poll()).kind,'working')
  rt.roomActive=()=>false
  rt.isRoomMemberActive=(id,member)=>id==='group'&&member==='nova'
  tick(30000)
  assert.equal((await poll()).kind,'working')
  rt.isRoomMemberActive=()=>false
  const items=[{kind:'user',requestId:sent[0].requestId,turn:2,sessionId:'team'}]
  rt.mobileEndpoint=async()=>({items})
  assert.equal((await poll()).kind,'working')
  tick(1600)
  items.push({...reply,botId:'other'})
  assert.equal((await poll()).kind,'working')
  items.push(reply)
  assert.equal((await poll()).text,'Next week.')
  room.members=[]
  await assert.rejects(poll())
})

test('local share is inert and excludes question text and page source',async t=>{
  const {localLinks}=await import('./page-links.mjs')
  const links=localLinks()
  t.after(()=>links.dispose())
  const page=doc()
  await links.publish(page,1)
  const res=await fetch(links.url(page.id))
  const body=await res.text()
  assert.match(body,/>Ask</)
  assert.doesNotMatch(body,/askBot|Next\?|onClick|<button/i)
  assert.match(res.headers.get('content-security-policy'),/default-src 'none'/)
})

test('do not disclose a prior prompt, hidden exchange or unconfirmed delivery',async()=>{
  const other={type:'user/message',seq:1,data:{source:{kind:'user',rpcId:'other'}}}
  assert.equal(settled([start,other,user,end],'id').reason,'ambiguous')
  const f=fixture()
  const req=send((await f.ask(preview)).clientNonce)
  await f.ask(req)
  f.rt.state.exchangeTurns={nova:[2]}
  assert.equal((await f.ask({...req,op:'ask-status'})).reason,'ambiguous')
  const g=fixture()
  g.rt.channelCall=async()=>({ok:false})
  const retry=send((await g.ask(preview)).clientNonce)
  assert.equal((await g.ask(retry)).reason,'delivery')
  assert.equal((await g.ask({...retry,op:'ask-status'})).reason,'delivery')
})

test('recheck after DS refresh, before native dispatch, and after waiting for evidence',async()=>{
  const f=fixture()
  const req=send((await f.ask(preview)).clientNonce)
  f.rt.channelCall=async(op,body,signal,meta)=>{
    f.bot.model='switched'
    await meta.validatePageAsk()
    assert.fail('stale approval reached dispatch')
  }
  await assert.rejects(f.ask(req),/changed/)
  const g=fixture()
  const req2=send((await g.ask(preview)).clientNonce)
  await g.ask(req2)
  const read=g.rt.readSessionEvidence
  g.rt.readSessionEvidence=()=>{g.page.version++;return read()}
  await assert.rejects(g.ask({...req2,op:'ask-status'}),/changed/)
})
