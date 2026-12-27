import {test} from 'node:test'
import assert from 'node:assert/strict'
import {preparePair,discardPair,checkPair} from './image-markup.mjs'

// Unit tests exercise the DS-Bot staging boundary. The integration replay uses
// the pinned renderer + native sharp and independently checks the model payload.
function setup(group=false){
  const rt={
    teamWriteLease:()=>13,
    assertTeamWriteLease:n=>assert.equal(n,13),
    roomOf:()=>group?owner:null,
    botOf:()=>group?null:owner,
    sessionOfRoom:()=>owner.sessionId,
    chatOf:()=>owner.sessionId,
    mobileEndpoint:async(op,body)=>{
      assert.equal(op,'image')
      assert.deepEqual(body,{sessionId:'session',attachmentId:req.artifactId,preview:false})
      return {mime:'image/png',data:'YWJj'}
    }
  }
  const owner={id:'owner',sessionId:'session'}
  const req={id:owner.id,sessionId:'session',group,artifactId:'sha256:'+'1'.repeat(64),
    name:'图 1.png',marks:[{kind:'pin',at:[.5,.7]}]}
  const renderer={ImageMarksSchema:{safeParse:marks=>({success:marks.length>0})},withMarkupRenderSlot:cb=>cb(),
    renderImageMarkup:async bytes=>{
      assert.equal(bytes.toString(),'abc')
      return {bytes:Buffer.from('marked'),mimeType:'image/png'}
    }}
  const staged=new Map()
  let n=0
  const stage=async item=>{
    const id='upload-'+(++n)
    staged.set(id,item)
    return {ok:true,value:{id}}
  }
  const run=(input={},handler=stage,signal)=>preparePair(rt,{...req,...input},staged,handler,signal,renderer)
  return {rt,owner,stage,staged,run,renderer}
}

for(const group of [true,false])test((group?'room':'private')+' sends the pair together in order only to the original audience',async()=>{
  const {owner,run,staged}=setup(group)
  const {images,id}=await run()
  const pair=images.map(key=>staged.get(key))
  assert.deepEqual(pair.map(v=>v.name),['图 1.png','图 1-marked.png'])
  assert.equal(pair[0].data,'YWJj')
  assert.equal(pair[1].data,Buffer.from('marked').toString('base64'))
  checkPair(pair,'session',false)
  assert.throws(()=>checkPair(pair,'session',true))
  assert.throws(()=>checkPair(pair,'other',false))
  assert.throws(()=>checkPair(pair.slice(1),'session',false))
  assert.throws(()=>checkPair([...pair].reverse(),'session',false))
  assert.throws(()=>checkPair([...pair,{}],'session',false))
  checkPair([{}],'session',false)
  owner.sessionId='moved'
  assert.throws(()=>checkPair(pair,'session',false))
  discardPair(staged,id,()=>false)
  assert.equal(staged.size,2)
  discardPair(staged,id,()=>true)
  assert.equal(staged.size,0)
})

test('unknown, invalid, stale and animated sources never create a pair',async()=>{
  const {run,staged,rt}=setup()
  for(const patch of [{group:true},{id:'other'},{marks:[]},{marks:Array(21).fill({})},
      {sessionId:'other'},{artifactId:'unknown'}])await assert.rejects(run(patch))
  rt.mobileEndpoint=async()=>({mime:'image/gif',data:'YWJj'})
  await assert.rejects(run())
  assert.equal(staged.size,0)
})

test('failure staging the second image, session drift or cancellation releases the first',async()=>{
  const {owner,run,stage,staged}=setup()
  for(const mode of ['reject','cancel','drift']){
    const token=new AbortController()
    await assert.rejects(run({},async item=>{
      if(staged.size){
        if(mode==='reject')return {ok:false}
        if(mode==='cancel')token.abort()
        if(mode==='drift')owner.sessionId='other'
      }
      return stage(item)
    },token.signal))
    assert.equal(staged.size,0)
  }
})
