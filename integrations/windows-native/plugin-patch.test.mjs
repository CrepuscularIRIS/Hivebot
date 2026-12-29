import {test} from 'node:test'
import assert from 'node:assert/strict'
import {applyPatch,eligible,patchFor,registryBundle,stagePatch} from './plugin-patch.mjs'
const plugin={kind:'dsh',installed:true,updatable:true,version:'1.2.2',packageName:'fixture'}
const bundle={name:'fixture',update:'registry',installed:true,availability:'profile',version:plugin.version,enabled:false}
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

test('only writable registry installs can be updated, even when a legacy flag says yes', async()=>{
  assert.equal(registryBundle(bundle),true)
  for(const diff of [{update:'git'},{update:undefined},{update:'file'},{availability:'bundled'},
    {optional:true},{official:true},{readOnlyReason:'managed'},{installed:false},{error:'broken'}]){
    const row={...bundle,updatable:true,...diff}
    assert.equal(registryBundle(row),false)
    let checked=false,updated=false
    const pm={listVersions(){checked=true},listBundles(){return [row]},updateBundle(){updated=true}}
    await assert.rejects(stagePatch(plugin,plugin,pm,row),/state changed/)
    await assert.rejects(applyPatch(pm,plugin,'1.2.3'),/state changed/)
    assert.deepEqual([checked,updated],[false,false])
  }
  for(const diff of [{official:true},{killed:true},{consentRequired:true},{error:'broken'},{restartReason:'pending'}])
    assert.equal(eligible({...plugin,...diff}),false)
})

test('a reported success or rollback requires a single matching disabled bundle on disk', async()=>{
  for(const application of ['applied','failed','cancelled']){
    for(const diff of [{enabled:true},{update:'git'},{error:'broken'},{version:'1.3.0'}]){
      const target=application==='applied'?'1.2.3':plugin.version
      let rows=[bundle]
      const pm={listBundles(){return rows},updateBundle(){
        rows=[{...bundle,version:target,...diff}]
        return {result:{application},restore:{application:'applied'}}
      }}
      await assert.rejects(applyPatch(pm,plugin,'1.2.3'),/Cannot verify/)
    }
  }
  await assert.rejects(applyPatch({listBundles:()=>[bundle,bundle]},plugin,'1.2.3'),/state changed/)
})

test('a throwing manager must read back the old disabled version before reporting recovery',async()=>{
  for(const [delta,expect] of [[{},/Previous version verified/],[{enabled:true},/Cannot verify/],
    [{version:'1.2.3'},/Cannot verify/],[{installed:false},/Cannot verify/]]){
    let row=bundle
    await assert.rejects(applyPatch({
      listBundles:()=>[row],
      updateBundle(){row={...bundle,...delta};throw Error('manager error')}
    },plugin,'1.2.3'),expect)
  }
  await assert.rejects(applyPatch({
    listBundles:()=>[bundle],
    updateBundle:()=>({result:{application:'failed'},restore:{application:'failed'}})
  },plugin,'1.2.3'),/Cannot verify/)
})

test('no-patch checks also re-read the plugin after a registry delay',async()=>{
  const pm={listVersions:()=>({status:'listed',installed:plugin.version,versions:[]}),listBundles:()=>[bundle]}
  assert.equal(await stagePatch(plugin,plugin,pm,bundle),null)
  for(const changed of [{enabled:true},{version:'1.2.10'},{installed:false}])
    await assert.rejects(stagePatch(plugin,plugin,{...pm,listBundles:()=>[{...bundle,...changed}]},bundle),/state changed/)
})
