// Run against the installation, with the upstream fake context, no profile, npm or provider.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {pathToFileURL} from 'node:url'

const app=process.env.HIVE_TEST_APP
test('DS Bot host auto-update: desktop only, failure recovery, race check and disabled retry',
  {skip:!app},async t=>{
    const {createRuntime}=await import(pathToFileURL(join(app,'node_modules/ds-bot/index.js')))
    const {fakeContext}=await import(pathToFileURL(join(app,'../ds-bot/test/fake-ctx.js')))
    const home=mkdtempSync(join(tmpdir(),'hive-patch-'))
    const bundle={name:'example-test-plugin',availability:'profile',version:'1.0.0',installed:true,enabled:false,
      update:'registry',removable:true,official:false,optional:false,rows:[],overrides:[]}
    const calls=[]
    let mode='restore'
    const pluginManager={
      async listBundles(){return [{...bundle}]},
      async listVersions(){
        if(mode==='offline')return {status:'refused'}
        if(mode==='race')bundle.enabled=true
        return {status:'listed',installed:'1.0.0',versions:['1.1.0','1.0.2','1.0.1'].map(version=>({version,bundle:true}))}
      },
      async setBundleEnabled(){calls.push('unexpected enable change')},
      async updateBundle(name,version){
        calls.push([name,version])
        if(mode==='restore'||mode==='missing'){
          bundle.installed=mode!=='missing'
          return {result:{application:'failed'},restore:{application:mode==='restore'?'applied':'failed'}}
        }
        bundle.version=version
        return {result:{application:'applied'}}
      }
    }
    const ctx=fakeContext({services:{pluginManager}})
    let route
    const register=ctx.connection.fetch.register
    ctx.connection.fetch.register=handler=>{route=handler;return register(handler)}
    t.after(async()=>{await ctx.dispose();rmSync(home,{recursive:true,force:true,maxRetries:4})})
    const rt=createRuntime(ctx,{home,pluginFetch:async()=>{throw Error('offline')}})
    await rt.load()
    const payload={id:'dsh:'+bundle.name,patch:{version:bundle.version,packageName:bundle.name}}
    const run=async()=> (await route.fetch(new Request('http://localhost/api/bot',{
      method:'POST',body:JSON.stringify({endpoint:'plugins-update',payload})}))).json()
    delete process.env.DS_BOT_APP
    assert.equal((await run()).ok,false)
    process.env.DS_BOT_APP='1'
    assert.match(JSON.stringify(await run()),/Previous version verified/)
    assert.deepEqual(calls,[[bundle.name,'1.0.2']])
    mode='offline'
    assert.match(JSON.stringify(await run()),/Cannot check plugin versions/)
    mode='race'
    assert.match(JSON.stringify(await run()),/state changed/)
    assert.equal(calls.length,1)
    bundle.enabled=false
    mode='missing'
    assert.match(JSON.stringify(await run()),/Cannot verify plugin state/)
    bundle.installed=true
    mode='ok'
    const updated=await run()
    assert.equal(updated.ok,true,JSON.stringify(updated.error))
    assert.equal(bundle.enabled,false)
    assert.equal(bundle.version,'1.0.2')
    assert.equal((await run()).ok,false)
    assert.deepEqual(calls,Array(3).fill([bundle.name,'1.0.2']))
    assert.equal(rt.state.plugins?.consent?.[payload.id],undefined)
  })
