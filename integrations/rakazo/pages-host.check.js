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
  for(const req of [{op:'list'},{op:'get',pageId:page.id},{op:'share',pageId:page.id,expected:1},src]){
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
