import {test} from 'node:test'
import assert from 'node:assert/strict'
import {eligible,patchFor,stagePatch} from './plugin-patch.mjs'
const plugin={kind:'dsh',installed:true,updatable:true,version:'1.2.2',packageName:'fixture'}
const bundle={name:'fixture',version:plugin.version,enabled:false}
const versions=['1.3.0','2.0.0','1.2.11-rc.1','1.2.10','1.2.9','1.2.1'].map(version=>({version,bundle:true}))

test('automatic checks include only compatible stable patches, numerically ordered',async()=>{
  assert.equal(patchFor('1.2.2',{versions:[...versions,{version:'1.2.15',incompatible:true},{version:'1.2.16',bundle:false}]}),'1.2.10')
  assert.equal(patchFor('1.2.10',{versions}),null)
  assert.equal(patchFor('1.2.2',{status:'refused',versions}),null)
  assert.equal(await stagePatch(plugin,plugin,{listVersions:async name=>{
    assert.equal(name,'fixture')
    return {status:'listed',installed:plugin.version,versions}
  }},bundle),'1.2.10')
})
test('active, pinned, custom, uninstalled, declined or changed targets cannot auto-update',async()=>{
  for(const diff of [{installed:false},{updatable:false},{slot:'browser'},{desired:true},{enabled:true},{active:true},{builtin:true},{custom:true},
    {packageName:'@trycua/cua-driver'},{packageName:'@deepseek-ai/dsh'},{version:'1.2.0-beta'},{status:'restart-required'}])
    assert.equal(eligible({...plugin,...diff}),false)
  for(const diff of [{name:'other'},{version:'1.2.1'},{enabled:true},{enabled:undefined}])
    await assert.rejects(stagePatch(plugin,plugin,{listVersions:async()=>({versions})},{...bundle,...diff}))
  const changed={...bundle}
  await assert.rejects(stagePatch(plugin,plugin,{listVersions:async()=>{changed.enabled=true;return {status:'listed',installed:plugin.version,versions}}},changed))
  await assert.rejects(stagePatch(plugin,plugin,{listVersions:async()=>{throw Error('offline')}},bundle),/offline/)
})

test('an unavailable registry or a stale version cannot masquerade as no patch available',async()=>{
  for(const result of [{status:'refused'},{status:'listed',installed:plugin.version},
    {status:'listed',installed:'1.2.3',versions}]){
    await assert.rejects(stagePatch(plugin,plugin,{listVersions:async()=>result},bundle))
  }
})
