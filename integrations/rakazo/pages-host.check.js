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
