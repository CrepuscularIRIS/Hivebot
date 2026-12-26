test('Hivebot skip requires a local sender, owned session and durable image before commit',async t=>{
  const {rt,send,call}=await rosterFixture(t)
  const attachmentId='sha256:'+'a'.repeat(64)
  const req={id:'writer',sessionId:'writer',group:false,seq:2,attachmentId}
  const rpcId='41d486a7-6347-4191-8d81-64d9661f8011'
  const event={seq:2,type:'user/message',data:{source:{kind:'user',rpcId},content:[
    {type:'image',attachment:{attachmentId,name:'sensitive.jpg'}},
  ]}}
  rt.readSessionEvidence=async()=>({status:'ok',events:[event]})
  const remote=await rt.channelCall('skip-image',req,undefined,{remote:true})
  assert.equal(remote.error?.code,'bot/refused')
  for(const patch of [{id:'editor'},{group:true},{seq:9},{attachmentId:'sha256:'+'b'.repeat(64)}])
    assert.equal((await call('skip-image',{...req,...patch})).ok,false)
  event.data.source.rpcId='im:telegram:external'
  assert.equal((await call('skip-image',req)).ok,false)
  event.data.source.rpcId=rpcId
  const save=rt.save
  rt.save=async({stage})=>{stage()();throw Error('disk error')}
  assert.equal((await call('skip-image',req)).ok,false)
  assert.equal(rt.botOf('writer').hiveSkipped,undefined)
  rt.save=save
  await send('skip-image',req)
  await send('skip-image',req)
  assert.deepEqual(rt.botOf('writer').hiveSkipped,[{seq:2,sessionId:'writer',attachmentId,rpcId}])
  assert.equal(event.data.content[0].type,'image')
})
