import assert from 'node:assert/strict'
import {mkdtempSync,writeFileSync,readFileSync,rmSync,renameSync,mkdirSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {tmpdir} from 'node:os'
import {pathToFileURL} from 'node:url'
import {execFileSync} from 'node:child_process'
import {stripTypeScriptTypes} from 'node:module'
import {setTimeout as delay} from 'node:timers/promises'

const base=process.argv[2]?resolve(process.argv[2],'resources/app/node_modules/ds-bot/src/host'):resolve('integrations/rakazo')
const load=name=>import(pathToFileURL(join(base,name)))
const {localAddresses,directSettings,directServer,httpsOrigin,sameDevices,loopback}=await load('phone-direct.mjs')
const ips=['10.0.0.2','192.168.0.2','172.16.0.20','172.31.2.5']
const invalid=['0.0.0.0','::','::1','127.0.0.2','localhost','172.32.0.1','172.15.0.1','192.168.0.999','169.254.1.2','203.0.113.10']
const records=[...ips,...invalid,...ips].map(address=>({address,internal:false}))
const addresses=localAddresses({wifi:records,ignored:[{address:'192.168.0.18',internal:true}]})
assert.deepEqual(addresses,[loopback,...ips.sort()])
for(const host of [...invalid,'10.0.0.3'])assert.equal(directSettings({host},addresses),null)
for(const host of ips){
  assert.equal(directSettings({host,origin:'a.example'},addresses),null)
  assert.equal(directServer(directSettings({host},addresses),8789,'/v1/link'),'ws://'+host+':8789/v1/link')
}
for(const value of ['',' ','http://desk.test','ws://example.test','user@desk.test','https://user:pwd@example.test',
  'https://example.test/page','https://desk.test#key','https://example.test?key=1','https://desk.test:0','https://desk.test/..']){
  assert.equal(httpsOrigin(value),null)
}
for(const value of ['Desk.test:8443','https://desk.test:8443/']){
  const config=directSettings({host:loopback,origin:value},addresses)
  assert.equal(directServer(config,8789,'/v1/link'),'wss://desk.test:8443/v1/link')
}
const rows=[{id:'a'},{id:'b'}]
assert.equal(sameDevices(rows,['b','a']),true)
for(const value of [null,{},[],['a'],['a','a'],['a','b','c']])assert.equal(sameDevices(rows,value),false)
console.log('PASS only assigned private IPv4 or loopback, HTTPS origin and link, stale device list rejected')

if(process.argv[2]){
  const {install}=await load('phone.js')
  const {generateKeyPair,deviceIdFor,randomToken}=await load('../../link.js')
  const home=mkdtempSync(join(tmpdir(),'hive-phone-'))
  const file=join(home,'phone.json')
  let cleanup
  const start=()=>{
    const rt={home,ctx:{effect(fn){cleanup=fn()}},state:{revision:0},load:async()=>{},
      readOnly:()=>undefined,feedTap:()=>()=>{}}
    install(rt)
    rt.phoneServe(async()=>({ok:true,value:{bots:[{id:"lead"}],phone:rt.phoneView()}}))
    return rt
  }
  try{
    // First launch without an identity. A failed initial write must never start a listener.
    mkdirSync(file)
    const fresh=start()
    await assert.rejects(fresh.phoneEndpoint('phone-set',{mode:'direct',on:true,direct:{host:loopback}}))
    assert.equal(fresh.phoneView().on,false)
    assert.equal(fresh.phoneView().listening,undefined)
    await cleanup()
    rmSync(file,{recursive:true})
    console.log('PASS fresh identity write failure leaves no listener')
    const devices=['phone','browser'].map(kind=>{
      const identityKey=generateKeyPair().publicKey
      return {name:kind,deviceId:deviceIdFor(identityKey),identityKey,kind,pairedAt:Date.now()}
    })
    const keys=generateKeyPair()
    const identity={...keys,deviceId:deviceIdFor(keys.publicKey)}
    writeFileSync(file,JSON.stringify({mode:'direct',on:true,devices,identity,accessToken:randomToken(),extra:'retain'}))
    const rt=start()
    assert.equal(rt.phoneView().on,false)
    const set=body=>rt.phoneEndpoint('phone-set',body)
    await assert.rejects(set({on:true,direct:{host:'0.0.0.0'}}))
    await assert.rejects(set({on:true,direct:{host:loopback,origin:'http://example.test'}}))
    assert.equal(rt.phoneView().on,false)
    await set({mode:'direct',on:true,direct:{host:loopback}})
    for(let i=0;i<100&&rt.phoneView().status!=='online';i++)await delay(40)
    assert.equal(rt.phoneView().listening.host,loopback)
    assert.equal(JSON.parse(readFileSync(file)).on,false)
    await assert.rejects(set({mode:'official'}))
    if(process.argv[3]){
      const source=execFileSync('git',['-C',process.argv[3],'show',
          'e818174f1d48b06150989ee21239c2ed5bf05e66:mobile/src/team/pair-input.ts'],{encoding:'utf8'})
      const test=join(home,'pair-input.mjs')
      const installed=pathToFileURL(resolve(base,'../../link.js')).href
      writeFileSync(test,stripTypeScriptTypes(source.replace('../../../link/src/index.ts',installed)))
      const {parsePhonePairingInput}=await import(pathToFileURL(test))
      const code=await rt.phoneEndpoint('phone-pair')
      const parsed=parsePhonePairingInput(code.pairing.uri)
      assert.ok(parsed.code&&parsed.server===code.server)
      assert.throws(()=>parsePhonePairingInput(code.pairing.uri+'&device=browser'))
      console.log('PASS pinned DS-Bot mobile pair-input.ts accepts desktop offer and rejects browser pairing')
    }
    const ids=devices.map(d=>d.deviceId)
    await assert.rejects(set({on:false,forgetDevices:ids.slice(1)}))
    assert.equal(rt.phoneView().phones.length,2)
    const code=await rt.phoneEndpoint('phone-pair')
    assert.ok(code.pairing.uri.startsWith('dsbot://pair?'))
    assert.equal(code.pairing.browserUri,undefined)
    renameSync(file,file+'.saved')
    mkdirSync(file)
    await assert.rejects(set({on:false,forgetDevices:ids}))
    const off=rt.phoneView()
    assert.equal(off.on,false)
    assert.equal(off.pairing,null)
    assert.equal(off.listening,undefined)
    assert.equal(off.phones.filter(p=>p.revoking).length,2)
    rmSync(file,{recursive:true})
    renameSync(file+'.saved',file)
    await rt.phoneEndpoint('phone-remove',{id:ids[0]})
    assert.equal(rt.phoneView().phones.length,0)
    assert.equal(JSON.parse(readFileSync(file)).extra,'retain')
    await cleanup()
    const freshTeam=start()
    const next=freshTeam.phoneView()
    assert.equal(next.on,false)
    assert.equal(next.phones.length,0)
    assert.equal(next.pairing,null)
    await freshTeam.phoneEndpoint('phone-set',{mode:'direct',on:true,direct:{host:loopback}})
    for(let i=0;i<100&&freshTeam.phoneView().status!=='online';i++)await delay(40)
    const {RelayTransport,SecureTransport,RpcClient,parsePairingUri}=await load('../../link.js')
    const invite=await freshTeam.phoneEndpoint('phone-pair')
    const offer=parsePairingUri(invite.pairing.uri)
    const open=keypair=>{
      const self={...keypair,deviceId:deviceIdFor(keypair.publicKey)}
      const link=new RelayTransport(offer.server,{deviceId:self.deviceId,identityKey:self.publicKey,
        accessToken:randomToken(),targetDeviceId:offer.hostDeviceId})
      return new RpcClient(new SecureTransport(link,self,{deviceId:offer.hostDeviceId,identityKey:offer.hostKey},
        {hello:{pairingCode:offer.code,name:'Test phone'},handshakeTimeoutMs:3000}),5000)
    }
    const first=open(generateKeyPair()),second=open(generateKeyPair())
    try{
      await first.connect()
      const result=await first.rpc('bot',{endpoint:'state',payload:{}})
      assert.ok(result.ok&&!('direct' in result.value.phone)&&!('pairing' in result.value.phone))
      const denied=await first.rpc('bot',{endpoint:'phone-pair',payload:{}})
      assert.equal(denied.error.code,'bot/refused')
      await assert.rejects(second.connect(),{code:'NOT_PAIRED'})
      const confirmed=freshTeam.phoneView().phones.map(entry=>entry.id)
      assert.equal(confirmed.length,1)
      await freshTeam.phoneEndpoint('phone-set',{on:false,forgetDevices:confirmed})
      assert.equal(JSON.parse(readFileSync(file)).devices.length,0)
      assert.equal(freshTeam.phoneView().listening,undefined)
      console.log('PASS real DS-Bot direct link, redacted state, refusal, one use, confirmed disconnect')
    }finally{first.close();second.close()}
    console.log('PASS installed Host loopback, no auto-on, no relay fallback, batch off, failed durable write, retry, unrelated settings and restart')
  }finally{await cleanup?.();rmSync(home,{recursive:true,force:true})}
}
