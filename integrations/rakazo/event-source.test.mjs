import {test} from 'node:test'
import assert from 'node:assert/strict'
import {eventSource} from './event-source.mjs'

const url='https://example.invalid/mcp'
function fake(config,options={}){
  const fixture={
    EventProtocol:class{
      constructor(request){this.request=request}
      async send(){
        await this.request({'mcp-name':'build'},'{}')
        return {events:[{eventId:'a',name:options.name??'build',data:options.data??{}}],hasMore:false}
      }
    },
    mcpArgumentHeaders:()=>({}),mcpHeaderParams:()=>[],
    pollTypes:async()=>[{name:'build',inputSchema:{required:['project']}}],
    argumentFields:()=>[],acceptsArguments:()=>true,
    McpRoutineEventTypeSchema:{array:()=>({safeParse:data=>({success:true,data})})},
    eventPoll:{safeParse:data=>({success:true,data})}
  }
  return eventSource(config,x=>x,new AbortController().signal,options.check??(()=>{}),fixture,options.request??(async()=>{}))
}
const event={name:'build',arguments:{project:'hive'}}
test('MCP endpoints require HTTPS or a loopback literal, never URL credentials, fragments or routing overrides',()=>{
  for(const bad of ['http://example.invalid/','http://localhost/','file:///tmp/a','https://name@example.invalid','https://example.invalid/#abc']){
    assert.throws(()=>fake({url:bad}),{eventCode:'permission'})
  }
  for(const key of ['Host','Cookie','pROXy-Authorization','MCP-name','content-length','Transfer-Encoding']){
    assert.throws(()=>fake({url,headers:{[key]:'test'}}),{eventCode:'permission'})
  }
  for(const good of [url,'http://127.0.0.1:5000/','http://[::1]:5000/mcp'])assert.ok(fake({url:good}))
})
test('MCP requests cannot follow redirects, configured credentials never reach the task',async()=>{
  const auth='TestOnly12345'
  const request=async(endpoint,init)=>{
    assert.equal(endpoint.origin,'https://example.invalid')
    assert.equal(init.headers.get('authorization'),'Bearer '+auth)
    assert.equal(init.headers.get('mcp-name'),'build')
    assert.equal(init.redirect,'error')
    assert.equal(init.method,'POST')
  }
  const source=fake({url,headers:{Authorization:'Bearer '+auth},secrets:['fixture-value']},
    {request,data:{list:[{log:'Error '+auth,credential:'dummy',user:'fixture-value'}]}})
  const result=await source.poll(event,null,'v1')
  assert.doesNotMatch(result.events[0].data,/TestOnly12345|dummy|fixture-value/)
})
test('MCP probes reject missing arguments, mismatched event names and revocation before transmission',async()=>{
  let sent=false
  const source=fake({url},{request:async()=>{sent=true},name:'other'})
  await assert.rejects(source.poll({...event,arguments:{}},null,'v1'),{eventCode:'arguments'})
  assert.equal(sent,false)
  await assert.rejects(source.poll(event,null,'v1'),{eventCode:'invalid'})
  let calls=0
  const revoked=fake({url},{check:()=>{if(++calls===2)throw Error('revoked')},request:async()=>assert.fail('sent')})
  await assert.rejects(revoked.poll(event,null,'v1'),/revoked/)
})
