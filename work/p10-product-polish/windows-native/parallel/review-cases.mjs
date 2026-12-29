for (const direct of [false,true])test('Pstack review '+(direct?'private':'group'),async t=>{
  const home=mkdtempSync(join(tmpdir(),'ps-review-'))
  const team=structuredClone(TEAM)
  const bot=team.bots.m1
  Object.assign(bot,{name:'Lead',instructions:'[DS Bot Dev]\nTest',capabilities:['pstack-dev']})
  Object.assign(team.rooms.r1,{members:['m1','b2'],mode:'admin',admin:'m1',notice:'[DS Bot Dev]\nPstack Flow v1 · fixture',sessions:{m1:'g3'}})
  const text='Keep everything you send me under one page'
  team.rooms.r1.log.push({who:'User',text:'Please continue.',seq:4})
  team.rooms.r1.seq=4
  writeFileSync(join(home,'state.json'),JSON.stringify(team))
  const changes=direct?[{op:'add',group:'Launch',text:'Private memo never meant for this project'}]:
    [{op:'add',text},{op:'add',text:'invented rule with no evidence'}]
  const {ctx,call,read,stop,requests}=start({home,replies:[JSON.stringify({changes})],config:{memoryReviewDelayMs:0}})
  t.after(()=>stop())
  await call('state',{})
  ctx.emit('agent/status',{agent:{id:direct?'m1':'g3'},status:'idle'})
  await reviewed(call)
  assert.equal(requests.length,1)
  if(direct) assert.equal(existsSync(join(home,'memory/groups/r1/MEMORY.md')),false)
  else{
   const raw=read('groups','r1','MEMORY.md')
   assert.match(raw,/#1/)
   assert.ok(raw.includes(text))
   assert.doesNotMatch(raw,/invented rule/)
  }
})
for (const op of ['edit','remove'])test('Pstack review rejects destructive automatic '+op,async t=>{
  const home=mkdtempSync(join(tmpdir(),'ps-review-'))
  const team=structuredClone(TEAM)
  const bot=team.bots.m1
  Object.assign(bot,{name:'Lead',instructions:'[DS Bot Dev]\nTest',capabilities:['pstack-dev']})
  Object.assign(team.rooms.r1,{members:['m1','b2'],mode:'admin',admin:'m1',notice:'[DS Bot Dev]\nPstack Flow v1 · fixture',sessions:{m1:'g3'}})
  const original='Keep all weekly reports in French.'
  team.rooms.r1.log.push({who:'User',text:'Please preserve this preference. '+original,seq:4})
  team.rooms.r1.seq=4
  writeFileSync(join(home,'state.json'),JSON.stringify(team))
  const replacement='Keep everything you send me under one page'
  const changes=op==='edit'?[{op,entry:1,text:replacement}]:[{op,entry:1}]
  const {ctx,call,read,stop,requests}=start({home,replies:[JSON.stringify({changes})],config:{memoryReviewDelayMs:0}})
  t.after(()=>stop())
  await call('state',{})
  await call('memory-add',{roomId:'r1',scope:'group',text:original})
  ctx.emit('agent/status',{agent:{id:'g3'},status:'idle'})
  await reviewed(call)
  assert.equal(requests.length,1)
  assert.ok(JSON.stringify(requests).includes(original))
  const raw=read('groups','r1','MEMORY.md')
  assert.ok(raw.includes(original))
  assert.ok(!raw.includes(replacement))
})
