// Isolated DS-Bot phone peer. All pairing material travels over private pipes.
import {createInterface} from 'node:readline'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'

const {parsePairingUri,generateKeyPair,randomToken,deviceIdFor,RelayTransport,SecureTransport,RpcClient}=
  await import(pathToFileURL(resolve(process.argv[2],'resources/app/node_modules/ds-bot/link.js')))
const peers=new Map()

function phone(uri,name,prior){
  const offer=parsePairingUri(uri)
  const url=new URL(offer.server)
  const target=process.argv[3]
  assert.ok(url.pathname==='/v1/link'&&!offer.device&&url.port)
  if(target==='lan')assert.ok(url.origin==='ws://192.168.77.1:8789')
  else if(target==='https')assert.ok(url.origin==='wss://127.0.0.1:'+process.argv[4])
  else assert.ok(url.hostname==='127.0.0.1'&&url.protocol==='ws:')
  const keys=prior?.keys??generateKeyPair()
  const token=prior?.token??randomToken()
  const self={deviceId:deviceIdFor(keys.publicKey),...keys}
  const transport=new RelayTransport(offer.server,{deviceId:self.deviceId,identityKey:self.publicKey,
    accessToken:token,targetDeviceId:offer.hostDeviceId})
  const hello=prior?{}:{pairingCode:offer.code,name}
  const secure=new SecureTransport(transport,self,{deviceId:offer.hostDeviceId,identityKey:offer.hostKey},
    {hello,handshakeTimeoutMs:3000})
  return {keys,token,client:new RpcClient(secure,5000)}
}

async function state(peer){
  const next=await peer.client.rpc('bot',{endpoint:'state',payload:{}})
  assert.equal(next.ok,true)
  assert.ok(next.value.bots.length>0)
  for(const key of ['pairing','direct','server','listening'])assert.ok(!(key in next.value.phone))
  for(const endpoint of ['phone-pair','phone-set','phone-remove','api-set']){
    const attempt=await peer.client.rpc('bot',{endpoint,payload:{}})
    assert.equal(attempt.error.code,'bot/refused')
  }
}
async function run({op,uri,name}){
  const old=peers.get(name)
  if(op==='check'){await state(old);return}
  if(op==='disconnect'){
    let lost=false
    try{await old.client.rpc('bot',{endpoint:'state',payload:{}})}catch{lost=true}
    assert.ok(lost);return
  }
  if(op==='rejoin'||op==='revoked'){assert.ok(old);old.client.close()}
  const next=phone(uri,name,old)
  if(op==='reject'||op==='revoked'){
    try{await assert.rejects(next.client.connect(),{code:'NOT_PAIRED'})}
    finally{next.client.close()}
    return
  }
  await next.client.connect()
  peers.set(name,next)
  await state(next)
}

for await(const line of createInterface({input:process.stdin})){
  try{
    await run(JSON.parse(line))
    console.log('pass')
  }catch(error){
    console.log('failed '+String(error.code??error.name)+' '+error.stack?.split('\n').find(s=>s.includes('peer.mjs:'))?.split('peer.mjs:').pop())
    process.exit(1)
  }
}
for(const peer of peers.values())peer.client.close()
process.exit(0)
