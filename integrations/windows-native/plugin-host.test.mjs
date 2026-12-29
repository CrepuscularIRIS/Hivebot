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

test('marketplace installs never reactivate dangling member and pack grants, even after failed writes',
  {skip:!app},async()=>{
    const {marketHost}=await import(pathToFileURL(join(app,'node_modules/ds-bot/src/host/plugin-market.mjs')))
    // A recovered team can still contain grants for missing library entries.
    const items={research:{kind:'pack',name:'research',items:['keep','search-docs']}}
    const bots={first:{capabilities:['keep','search-docs'],packs:['research']},second:{packs:['search-docs']}}
    const before=structuredClone({items,bots})
    let reject=true
    const run=marketHost({teamWriteLease:()=>1,assertTeamWriteLease(){},readOnly(){},state:{bots}},{
      library:()=>items,build:def=>({...def}),serialize:fn=>fn(),reconcile(){},
      async commit({apply,rollback}){apply();if(reject){rollback();throw Error('save failed')}}
    })
    const source='example:mcp-server'
    const {preview,token,revision}=await run({op:'preview',source})
    const request={op:'apply',source,token,revision,digest:preview.digest,parts:['skills']}
    assert.equal((await run(request)).ok,false)
    assert.deepEqual({items,bots},before)
    reject=false
    assert.equal((await run(request)).ok,true)
    assert.deepEqual(bots,{first:{capabilities:['keep'],packs:['research']},second:{packs:[]}})
    assert.deepEqual(items.research.items,['keep'])
    // A later install of the optional connector must not strip the user's new assignment.
    bots.first.capabilities.push('search-docs')
    const next=await run({op:'preview',source})
    assert.equal((await run({...request,token:next.token,revision:next.revision,parts:['skills','connector']})).ok,true)
    assert.deepEqual(bots.first.capabilities,['keep','search-docs'])
  })

test('staged removal of a non-final library item leaves disk and live grants in sync, including retries',
  {skip:!app},async()=>{
    const {marketHost}=await import(pathToFileURL(join(app,'node_modules/ds-bot/src/host/plugin-market.mjs')))
    const source='example:mcp-server'
    const items={
      'search-docs':{kind:'skill',name:'search-docs',hivePackage:{source,part:'skills'}},
      research:{kind:'pack',name:'research',items:['search-docs','keep']},
      keep:{kind:'skill',name:'keep',content:'unchanged'}
    }
    const bots={lead:{capabilities:['search-docs','keep'],packs:['research']}}
    const before=structuredClone({items,bots})
    let disk,reject=false
    const run=marketHost({teamWriteLease:()=>1,assertTeamWriteLease(){},readOnly(){},state:{bots}},{
      library:()=>items,serialize:fn=>fn(),reconcile(){},
      // DS Bot store stages, snapshots and reverts before I/O, then applies
      // again after successful publication. The second apply must still match.
      async commit({apply,rollback}){
        apply()
        const staged=structuredClone({items,bots})
        rollback()
        if(reject)throw Error('save failed')
        disk=staged
        apply()
      }
    })
    const request={op:'remove',source,revision:(await run({op:'list'})).revision}
    items.keep.content='changed'
    assert.equal((await run(request)).reason,'stale')
    items.keep.content='unchanged'
    reject=true
    assert.equal((await run(request)).ok,false)
    assert.equal(disk,undefined)
    assert.deepEqual({items,bots},before)
    assert.equal((await run({op:'list'})).revision,request.revision)
    reject=false
    assert.equal((await run(request)).ok,true)
    assert.deepEqual({items,bots},disk)
    assert.equal(Object.hasOwn(items,'search-docs'),false)
    assert.deepEqual(items.research.items,['keep'])
    assert.deepEqual(bots.lead.capabilities,['keep'])
  })

test('installation cannot mutate a library when member grants are unavailable',
  {skip:!app},async()=>{
    const {marketHost}=await import(pathToFileURL(join(app,'node_modules/ds-bot/src/host/plugin-market.mjs')))
    for(const state of [undefined,{}]){
      const items={}
      const run=marketHost({teamWriteLease:()=>1,assertTeamWriteLease(){},readOnly(){},state},{
        library:()=>items,build:def=>({...def}),serialize:fn=>fn(),commit:async({apply})=>apply(),reconcile(){}
      })
      const source='example:mcp-server'
      const {preview,token,revision}=await run({op:'preview',source})
      const result=await run({op:'apply',source,token,revision,digest:preview.digest,parts:['skills']})
      assert.equal(result.ok,false)
      assert.deepEqual(items,{})
    }
  })
