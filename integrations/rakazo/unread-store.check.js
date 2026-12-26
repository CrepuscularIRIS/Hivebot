test('Hivebot keeps a manual boundary through focus, remount and stale acknowledgements', t=>{
  const old=globalThis.dsBotApp
  globalThis.dsBotApp={localDesk:true}
  t.after(()=>{globalThis.dsBotApp=old})
  const storage=makeStorage()
  function open(){
    const store=createTeamStore({storage})
    store.roster.set(indexRoster({revision:2,bots:[{id:'a',sessionId:'a2',parts:['a','a2']}],
      rooms:[{id:'g',sessionId:'g2',ownParts:['g','g2']}]}))
    return store
  }
  const first=open()
  const anchor={sessionId:'a2',messageId:'event:15',role:'response'}
  first.beginVisit('a2')
  first.writeUnread('a',true,anchor)
  first.writeUnread('g',true,anchor)
  assert.equal(first.ui.getSnapshot().unread.g,undefined)
  first.writeUnread('g',true,{sessionId:'g2',role:'response',messageId:'line:4'})
  first.endVisit('a2')
  const second=open()
  second.beginVisit('a2')
  const visit=second.ui.getSnapshot().visits.a2
  assert.equal(visit.from.messageId,'event:15')
  second.writeUnread('a',true,anchor)
  second.readVisit('a2',visit,visit.from.token)
  assert.equal(second.ui.getSnapshot().unread.a,true)
  second.endVisit('a2')
  second.beginVisit('a2')
  const next=second.ui.getSnapshot().visits.a2
  assert.notEqual(visit.from.token,next.from.token)
  second.readVisit('a2',visit,visit.from.token)
  assert.equal(second.ui.getSnapshot().unread.a,true)
  second.readVisit('a2',next,next.from.token)
  assert.equal(second.ui.getSnapshot().unread.a,undefined)
  assert.equal(second.ui.getSnapshot().unread.g,true)
  assert.equal(second.ui.getSnapshot().visits.a2,next)
  second.writeUnread('g',false)
  assert.deepEqual(open().ui.getSnapshot().unread,{})
})

test('Hivebot explicit read advances only one completion cursor and newer turns still alert',async()=>{
  const {watchBotCompletions}=await import('../src/client/bot-completions.js')
  const {createSource}=await import('../src/client/sources.js')
  const roster=createSource({bots:[{id:'a'},{id:'b'}]})
  const list=turn=>({byId:Object.fromEntries(['a','b'].map(id=>[id,{
    projectionValues:{turnOutline:[{turn,response:'ok'}]}
  }]))})
  const sessions=createSource(list(1)),unread=createSource({})
  let read
  const stop=watchBotCompletions({roster,sessions,unread,registerRead:fn=>{read=fn}})
  sessions.set(list(2))
  assert.deepEqual(unread.getSnapshot(),{a:true,b:true})
  read('a')
  sessions.set(list(2))
  assert.deepEqual(unread.getSnapshot(),{b:true})
  sessions.set(list(3))
  assert.deepEqual(unread.getSnapshot(),{a:true,b:true})
  stop()
  assert.equal(read,null)
})
