// Offline regression. No provider request or read of any real credentials.
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
const lib = pathToFileURL(resolve(process.argv[2],'resources/app/node_modules/@deepseek-ai/dsh-llm-pi-ai/lib')+'/')
const {PiAiAdapter} = await import(new URL('index.js',lib))
const {directRoute} = await import(new URL('direct-keys.mjs',lib))
const ds = {id:'deepseek-v4.1-flash',baseUrl:'https://opencode.ai/zen/go/v1'}
const hy = {...ds,id:'hy4-flash'}
const first = 'TEAM_DS_API_KEY', second = first+'_2'
const pool = directRoute('opencode-go',hy,first)
assert.equal(pool.length,2)
assert.equal(pool,directRoute('team-ds',ds,first))
assert.equal(pool[1],directRoute('team-ds-scout',ds,second)[0])
assert.equal(directRoute('opencode-go',{...hy,baseUrl:'https://example.invalid'},first),undefined)
assert.equal(directRoute('opencode-go',ds,first),undefined)
assert.equal(directRoute('opencode-go',hy,second),undefined)
const attempts = []
const stub = {
  profileOf:()=>({apiKeyEnv:first}),
  modelOf:(_,provider)=>provider==='team-ds'?ds:hy,
  async *teamAttempt(opts,_,ref) {
    attempts.push(ref)
    if (opts.partial) yield {type:'text'}
    if (ref===first) throw Object.assign(new Error('busy'),{code:'RATE_LIMIT'})
    yield {type:'finish'}
  }
}
const run = (provider,partial=false)=>Array.fromAsync(PiAiAdapter.prototype.streamWithSnapshot.call(stub,{provider,partial},{}))
assert.deepEqual(await run('opencode-go'),[{type:'finish'}])
assert.deepEqual(await run('team-ds'),[{type:'finish'}])
assert.deepEqual(attempts,[first,second,second])
pool[0].until=0
await assert.rejects(run('opencode-go',true),/busy/)
assert.deepEqual(attempts,[first,second,second,first])
console.log('PASS adapter HY and DS share cooldown, Scout reversed, exact endpoint/model/ref, no replay after output')

// Exercise the installed teamAttempt all the way to the transport boundary.
const adapter = Object.create(PiAiAdapter.prototype)
adapter.config = {resolveApiKey:async (_,profile)=>'mock-'+profile.apiKeyEnv}
const {routes} = await import(new URL('direct-keys.mjs',lib))
for (const [provider,[baseUrl,id],key] of [
  ['team-ds',routes['team-ds'],first],
  ['team-ds-scout',routes['team-ds-scout'],second],
  ['opencode-go',[hy.baseUrl,hy.id],first],
  ['team-glm',routes['team-glm'],'TEAM_GLM_API_KEY'],
  ['team-kimi',routes['team-kimi'],'TEAM_KIMI_API_KEY'],
  ['team-m4',routes['team-m4'],'TEAM_M4_API_KEY']
]) {
  const mock={id,baseUrl,provider,input:['text'],contextWindow:128000,
    api:baseUrl===ds.baseUrl?'openai-completions':'anthropic-messages'}
  const snapshot={profiles:new Map([[provider,{modelErrors:new Map(),apiKeyEnv:key,streamIdleTimeoutMs:5000}]]),
    models:{getModel:()=>mock,streamSimple(model,context,options){
      assert.equal(options.apiKey,'mock-'+key)
      if(provider==='team-kimi') assert.equal(options.onPayload({}).thinking.type,'enabled')
      else assert.equal(options.onPayload,undefined)
      throw new Error('mock transport reached')
    }}}
  await assert.rejects(Array.fromAsync(adapter.streamWithSnapshot({provider,model:id,messages:[]},snapshot)),/mock transport reached/)
}
console.log('PASS 6 provider routes reached mock transport with expected credential references and Kimi-only thinking')
