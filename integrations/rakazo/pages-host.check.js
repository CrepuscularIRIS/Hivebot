test('Hivebot snapshots only visible replies through the desktop channel',async t=>{
  const {rt,send,call}=await rosterFixture(t)
  const src={owner:'writer',sessionId:'writer',messageId:'event:3',op:'create'}
  rt.readSessionEvidence=async()=>({status:'ok',events:[
    {type:'turn/start',seq:1,data:{turn:1}},
    {type:'user/message',seq:2,data:{source:{kind:'user'},content:'private prompt'}},
    {type:'assistant/message',seq:3,data:{turn:1,message:{content:[
      {type:'text',text:'Public text'},{type:'file',path:'private file'},{type:'thinking',text:'private thought'}
    ]}}},
    {type:'turn/end',seq:4,data:{turn:1}},
  ]})
  const page=await send('reply-pages',{...src,text:'not the source'})
  assert.equal(page.text,'Public text')
  assert.equal(page.shareUrl,null)
  assert.equal(page.version,1)
  for(const req of [{op:'diagram-viewer'},{op:'list'},{op:'get',pageId:page.id},{op:'share',pageId:page.id,expected:1},src]){
    const denied=await rt.channelCall('reply-pages',req,undefined,{remote:true})
    assert.equal(denied.error?.code,'bot/refused')
  }
  for(const patch of [{owner:'editor'},{messageId:'event:2'},{messageId:'line:1'},{messageId:'event:91'}])
    assert.equal((await call('reply-pages',{...src,...patch})).ok,false)
  rt.state.exchangeTurns.writer=[1]
  assert.equal((await call('reply-pages',src)).ok,false)
  assert.equal((await send('reply-pages',{op:'list'})).length,1)
  const other=start(baseTeam())
  t.after(other.stop)
  assert.equal((await other.call('reply-pages',{op:'list'})).ok,false)
})

test('Hivebot save_page resolves the DSH agent, never a model-supplied owner',async t=>{
  const {rt,tool,send}=await rosterFixture(t)
  const invoke=async(id,args)=>JSON.parse(await tool('save_page').execute(args,{agent:{id}}))
  const doc={title:'Sprint',source:'Local notes'}
  const a=await invoke('writer',doc)
  assert.equal(a.version,1,JSON.stringify(a))
  assert.equal((await send('reply-pages',{op:'get',pageId:a.pageId})).botId,'writer')
  assert.equal((await invoke('writer',{pageId:a.pageId})).source,doc.source)
  assert.ok((await invoke('editor',{pageId:a.pageId})).error)
  assert.ok((await invoke('missing',doc)).error)
  const privatePage=await send('reply-pages',{op:'new',...doc,text:'Private'})
  assert.ok((await invoke('writer',{pageId:privatePage.id})).error)
  rt.groupOwners.set('member',{botId:'editor',roomId:'r1'})
  const b=await invoke('member',doc)
  assert.equal(b.version,1,JSON.stringify(b))
  assert.equal((await send('reply-pages',{op:'list',groupId:'r1'}))[0].id,b.pageId)
  rt.state.rooms.r1.members=['chief']
  assert.ok((await invoke('member',{pageId:b.pageId})).error)
})

test('Hivebot requires current interactive page, local consent and the same bot recipient',async t=>{
  const {rt,tool,send,call}=await rosterFixture(t)
  const source='const App = () => <Page title="Plan"><Button label="Ask" onClick={() => askBot("Next?")} /></Page>;\nexport default App;\n'
  const create=async(id,source)=>JSON.parse(await tool('save_page').execute({title:'Plan',source},{agent:{id}}))
  const {pageId}=await create('writer',source)
  const preview={op:'ask-preview',pageId,expected:1,index:0,text:'Next?'}
  const ask=req=>call('reply-pages',req)
  const privatePage=await send('reply-pages',{op:'new',title:'Standalone',text:source})
  for(const args of [{pageId:privatePage.id},{pageId:(await create('writer','ordinary text')).pageId},
    {expected:2},{index:1},{text:'instead'}])assert.equal((await ask({...preview,...args})).ok,false)
  const info=await send('reply-pages',preview)
  assert.equal(info.bot,rt.botOf('writer').name)
  const confirm={op:'ask-send',clientNonce:info.clientNonce,pageId}
  assert.equal((await ask(confirm)).ok,false)
  for(const op of ['ask-preview','ask-send','ask-status','ask-dismiss']){
    const remote=await rt.channelCall('reply-pages',{...preview,...confirm,op,consent:true},undefined,{remote:true})
    assert.equal(remote.error?.code,'bot/refused')
  }
  await send('reply-pages',{op:'rename',pageId,expected:1,title:'Changed'})
  assert.equal((await ask({...confirm,consent:true})).ok,false)
  rt.groupOwners.set('member',{botId:'editor',roomId:'r1'})
  const other=rt.botOf('chief').name
  const injected='Next? @'+other
  const group=await create('member',source.replace('Next?',injected))
  assert.ok(group.pageId)
  assert.equal((await ask({...preview,pageId:group.pageId,text:injected})).ok,false)
})

test('Hivebot interactive pages keep reader state private and draft in the current part',async t=>{
  const {rt,tool,send,call}=await rosterFixture(t)
  const source='export default function App(){const [q,set]=usePageState("q","");return <Page title="Report"><Input value={q} onChange={set}/><ReplyButton label="Draft"/><Button label="Ask" onClick={()=>askBot(q)}/></Page>}'
  const invoke=async(id,args)=>JSON.parse(await tool('save_page').execute(args,{agent:{id}}))
  const {pageId}=await invoke('writer',{title:'Report',source})
  assert.ok(pageId)
  const base={pageId,expected:1}
  const action=(op,args)=>send('reply-pages',{...base,op,...args})
  const chat=await action('frame-reply',{sessionId:'chief',botId:'chief'})
  assert.deepEqual(chat,{id:'writer',sessionId:rt.chatOf('writer')})
  await action('frame-state',{values:{q:'reader-only'}})
  assert.ok(!(await invoke('writer',{pageId})).source.includes('reader-only'))
  assert.ok((await invoke('writer',{pageId,op:'frame-state'})).error)
  const info=await action('ask-preview',{text:'What day?',frameQuestion:'ask-one'})
  assert.equal(info.bot,rt.botOf('writer').name)
  for(const op of ['frame','frame-state','frame-reply']){
    const remote=await rt.channelCall('reply-pages',{...base,op},undefined,{remote:true})
    assert.equal(remote.error?.code,'bot/refused')
  }
  const got=await action('frame')
  assert.match(got.document,/reader-only/)
  assert.equal(got.ask,true)
  await action('rename',{title:'Version 2'})
  for(const op of ['frame','frame-state','frame-reply']){
    assert.equal((await call('reply-pages',{...base,op})).ok,false)
  }
  assert.equal((await call('reply-pages',{op:'ask-send',pageId,clientNonce:info.clientNonce,consent:true})).ok,false)
})

test('Hivebot list access ends on disconnect, and neither remote nor bot accepts a desktop ticket',async t=>{
  const {rt,tool,send,call}=await rosterFixture(t)
  const run=body=>send('reply-pages',body)
  const {id}=await run({op:'collections',action:'create',name:'Local'})
  const base={pageId:id,expected:1,version:1}
  const view=await run({...base,op:'collection-view'})
  const token={...base,ticket:view.ticket,source:'items'}
  for(const op of ['collections','collection-view','lists-connect','lists-follow','lists-read','lists-write','lists-close']){
    const rejected=await rt.channelCall('reply-pages',{...token,op},undefined,{remote:true})
    assert.equal(rejected.error?.code,'bot/refused')
  }
  const result=JSON.parse(await tool('save_page').execute({...token,op:'lists-read'},{agent:{id:'writer'}}))
  assert.ok(result.error)
  const {record}=await run({...token,op:'lists-write',change:{kind:'create',clientNonce:'trial-001',values:{title:'Ship'}}})
  assert.equal(record.values.title,'Ship')
  await run({...token,op:'lists-close'})
  assert.equal((await call('reply-pages',{...token,op:'lists-read'})).ok,false)
})

test('Hivebot activity stays inside desktop details, isolated from page frames, remote clients and bots',async t=>{
  const {rt,send,tool}=await rosterFixture(t)
  const run=body=>send('reply-pages',body)
  const {id}=await run({op:'collections',action:'create',name:'Queue'})
  const page={pageId:id,expected:1,version:1}
  const {ticket}=await run({...page,op:'collection-view'})
  const {record}=await run({...page,ticket,source:'items',op:'lists-write',
    change:{kind:'create',clientNonce:'local-only',values:{title:'Prepare'}}})
  const request={op:'collections',action:'record',id,recordId:record.id}
  const {activities}=await run(request)
  assert.equal(activities.length,1)
  assert.equal(activities[0].kind,'create')
  const denied=await rt.channelCall('reply-pages',request,undefined,{remote:true})
  assert.equal(denied.error?.code,'bot/refused')
  const result=JSON.parse(await tool('save_page').execute(request,{agent:{id:'writer'}}))
  assert.ok(result.error)
  const read=await run({...page,ticket,source:'items',op:'lists-read'})
  assert.ok(!JSON.stringify(read).includes(activities[0].sourceId))
})

test('Hivebot private calendar denies remote and bot calls and keeps time metadata out of Page Kit',async t=>{
  const {rt,send,tool}=await rosterFixture(t)
  const run=body=>send('reply-pages',{op:'collections',...body})
  const start='2026-12-26T04:00:00.000Z'
  const {collectionId,recordId}=await run({action:'calendar.createEntry',title:'Calendar test',startsAt:start})
  const req={op:'collections',action:'calendar.range',from:start,to:'2026-12-27T04:00:00.000Z'}
  assert.equal((await run(req)).entries[0].recordId,recordId)
  for(const request of [req,{...req,action:'calendar.createEntry',title:'Denied',startsAt:start}]){
    const denied=await rt.channelCall('reply-pages',request,undefined,{remote:true})
    assert.equal(denied.error?.code,'bot/refused')
    const result=JSON.parse(await tool('save_page').execute(request,{agent:{id:'writer'}}))
    assert.ok(result.error)
  }
  assert.equal((await run(req)).entries.length,1)
  const page={pageId:collectionId,expected:1,version:1}
  const {ticket}=await run({...page,op:'collection-view'})
  const read=await run({...page,ticket,source:'items',op:'lists-read'})
  assert.equal(read.records[0].values.title,'Calendar test')
  assert.ok(!Object.hasOwn(read.records[0],'startsAt')&&!Object.hasOwn(read.records[0].values,'startsAt'))
})

test('Hivebot routine management is desktop only, remote calls cannot read dates, edit, dispatch or retrieve delivery receipts', async t=>{
  const {rt}=await rosterFixture(t)
  let calls=0
  rt.hiveRoutine=async()=>{calls++;return {}}
  for(const action of ['range','edit','run','history','mention-list','mention-preview','mention-run','mention-status','mention-dismiss','event-servers','event-types','event-enable','event-check','event-remove','event-state','event-browse','event-files','event-web-review','event-web','event-output-servers','event-output-list','event-output-review','event-output']){
    for(const meta of [{remote:true},{validatePageAsk(){}}]){
      const result=await rt.channelCall('hive-routine',{action},undefined,meta)
      assert.equal(result.error?.code,'bot/refused')
    }
  }
  assert.equal(calls,0)
})

test('Hivebot page tasks are never available to remote callers or through save_page arguments',async t=>{
  const {rt,tool}=await rosterFixture(t)
  let calls=0
  rt.hivePageRoutine=async()=>{calls++;return {}}
  for(const op of ['routine-preview','routine-run','routine-dismiss']){
    const body={op,routineId:'schedule-demo',confirm:true,clientNonce:'sample'}
    const remote=await rt.channelCall('reply-pages',body,undefined,{remote:true})
    assert.equal(remote.error?.code,'bot/refused')
    const result=JSON.parse(await tool('save_page').execute(body,{agent:{id:'writer'}}))
    assert.ok(result.error)
  }
  assert.equal(calls,0)
})

test('Hivebot exports only local Markdown from the selected chat, never a supplied path or remote request',async t=>{
  const {rt,send}=await rosterFixture(t)
  const req={id:'writer',sessionId:'writer',group:false,text:'foreign',cursor:{part:2}}
  let reads=0
  rt.chatPage=async(id,cursor)=>{
    reads++
    assert.equal(cursor,undefined)
    assert.equal(id,'writer')
    return {sessionId:id,cursor:null,items:[
      {kind:'bot',text:'visible text',seq:1,time:1717776000000},
      {kind:'step',text:'private',seq:2,time:1717776000000}
    ]}
  }
  const denied=await rt.channelCall('chat-markdown',req,undefined,{remote:true})
  assert.equal(denied.error?.code,'bot/refused')
  assert.equal((await send('chat-markdown',{...req,sessionId:'editor'})).error,'changed')
  assert.equal(reads,0)
  const file=await send('chat-markdown',req)
  assert.equal(reads,1)
  assert.match(file.markdown,/visible text/)
  assert.doesNotMatch(file.markdown,/private|foreign/)
  assert.match(file.fileName,/-chat\.md$/)
})
