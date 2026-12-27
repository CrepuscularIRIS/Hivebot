import assert from 'node:assert/strict'
import {mkdtempSync,rmSync,statSync,symlinkSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {tmpdir} from 'node:os'
import {pathToFileURL} from 'node:url'
import {artifacts} from '../../../integrations/rakazo/artifact-store.mjs'

if(process.argv[2]!=='--store'){
  const kit=await import(pathToFileURL(resolve(process.argv[2],'attachments.mjs')))
  assert.ok(kit.matchesArtifactQuery({name:'Résumé.md'},'RÉSUMÉ'))
  assert.ok(kit.matchesArtifactQuery({name:'file.txt',description:'MY notes'},'NOTES'))
  assert.equal(kit.artifactTypeLabel('text/markdown'),'MD')
  const day=date=>kit.localCalendarDay(new Date(2026,11,date))
  assert.ok(kit.matchesArtifactDateFilter(day(21),day(26),'week',kit.firstDayOfWeek('zh-CN')))
  assert.ok(!kit.matchesArtifactDateFilter(day(20),day(26),'week',1))
  assert.ok(!kit.matchesArtifactDateFilter(day(22),day(26),'today',0))
  console.log('PASS pinned Rakazo Unicode search, descriptions, calendar week, today and type')
}

async function test(run){
  const home=mkdtempSync(join(tmpdir(),'hive-artifacts-'))
  try{
    let epoch=1,locked=false,archived=false,roomArchived=false,mode='',data='one'
    const rt={home,readOnly:()=>locked?'locked':undefined,
      teamWriteLease:()=>epoch,assertTeamWriteLease:n=>assert.equal(n,epoch),
      selfOf:key=>({desk:'lead',chat:'lead',other:'writer'})[key],
      botOf:id=>['lead','writer'].includes(id)?{id,hiveArchive:archived}:undefined,
      roomOf:room=>({id:room,members:['lead'],hiveArchive:roomArchived}),
      pastOwners:new Map(),groupOwners:new Map([['chat',{roomId:'g',botId:'lead'}]]),
      async mobileEndpoint(endpoint,req){
        assert.equal(endpoint,'file-download')
        assert.ok(!('path' in req))
        if(mode==='lost')epoch++
        if(mode==='private')throw Error('Private')
        const bytes=Buffer.from(data)
        const next=Math.min(req.offset+2,bytes.length)
        return {bytes:bytes.subarray(req.offset,next).toString('base64'),size:mode==='big'?3e6:bytes.length,
          nextOffset:next,done:next===bytes.length,name:'file.txt',mime:'text/plain',
          version:mode==='race'&&req.offset?'2':'1'}
      }}
    const save=(sessionId='desk')=>run(rt,{op:'save',target:{sessionId,seq:3,index:0,path:'/untrusted'}})
    const list=async()=> (await run(rt,{op:'list'})).rows
    const get=async id=>Buffer.from((await run(rt,{op:'get',id})).bytes,'base64').toString()
    const v1=(await save()).selected
    if(process.platform!=='win32')assert.equal(statSync(join(home,'hive-artifacts.sqlite')).mode&0o777,0o600)
    assert.equal((await save()).selected,v1)
    data='second'
    const v2=(await save()).selected
    assert.equal(await get(v1),'one')
    const restore={op:'restore',head:v2,id:v1}
    const v3=(await run(rt,restore)).selected
    await assert.rejects(run(rt,restore))
    assert.equal(await get(v3),'one')
    assert.equal(await get(v2),'second')
    assert.equal((await list())[0].restored,1)
    const g=(await save('chat')).selected
    const other=(await save('other')).selected
    assert.equal(new Set((await list()).map(r=>r.family)).size,3)
    roomArchived=true
    await assert.rejects(get(g))
    assert.equal((await list()).length,4)
    roomArchived=false
    archived=true
    await assert.rejects(get(v2))
    await assert.rejects(save())
    archived=false
    locked=true
    await assert.rejects(save())
    locked=false
    for(mode of ['lost','private','race','big'])await assert.rejects(save())
    await assert.rejects(save('unknown'))
    await assert.rejects(run(rt,{op:'delete',heads:[g,v2]}))
    assert.equal((await list()).length,5)
    await run(rt,{op:'delete',heads:[v3,g]})
    await assert.rejects(get(v1))
    assert.deepEqual((await list()).map(r=>r.id),[other])
    if(process.platform!=='win32'){
      const file=join(home,'hive-artifacts.sqlite')
      rmSync(file)
      symlinkSync(join(home,'elsewhere'),file)
      await assert.rejects(list())
    }
    console.log('PASS scoped snapshots, dedup, restore, stale writes, archived bots/groups, read-only, lease loss, private, file race, size, atomic delete'+(process.platform==='win32'?'':', symlink'))
  }finally{rmSync(home,{recursive:true,force:true})}
}
await test(artifacts)
if(process.argv[3])await test((await import(pathToFileURL(resolve(process.argv[3],'artifact-store.mjs')))).artifacts)

if(process.argv[3]){
  const {install,INLINE_CHANNEL_ROUTES}=await import(pathToFileURL(resolve(process.argv[3],'channel.js')))
  const endpoint='artifact-library'
  assert.ok(INLINE_CHANNEL_ROUTES.includes(endpoint))
  function fixture(desktop){
    process.env.DS_BOT_APP=desktop?'1':'0'
    let phone
    const rt={ctx:{on(){},effect(){}},state:{bots:{},rooms:{},agents:{}},refresh:async()=>{},load:async()=>{},
      phoneServe(fn){phone=fn},readOnly:()=>undefined}
    install(rt)
    return {rt,phone}
  }
  const {rt,phone}=fixture(true)
  const other=fixture(false).rt
  for(const op of ['list','save','get','restore','delete']){
    assert.equal((await phone(endpoint,{op})).error.code,'bot/refused')
    assert.equal((await rt.channelCall(endpoint,{op},null,{validatePageAsk(){}})).error.code,'bot/refused')
    assert.equal((await other.channelCall(endpoint,{op})).error.code,'bot/refused')
  }
  rt.readOnly=()=>'Read only'
  assert.equal((await rt.channelCall(endpoint,{op:'save'})).error.code,'bot/read-only')
  console.log('PASS installed artifact dispatcher: phone, page, non-desktop and read-only refused')
}
