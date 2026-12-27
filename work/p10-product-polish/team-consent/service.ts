// Copied into an isolated upstream testkit checkout for the duration of one run.
import {createServer} from 'node:http'
import {once} from 'node:events'
import {spawn} from 'node:child_process'
import {writeFile,unlink,mkdtemp,rm} from 'node:fs/promises'
import {randomBytes} from 'node:crypto'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {expect,it} from 'vitest'
import {asSystem} from '../system-db.js'
import {runAsTenant} from '@rakazo/db'

const fresh=()=>randomBytes(24).toString('hex')
const fixture=process.env.HIVE_CASE!
if(!fixture || !/^postgresql:\/\/fixture@localhost:55440\/consent20\?host=\/tmp\/hive-consent\.\w+$/.test(process.env.DATABASE_URL??""))throw Error("Disposable entry service required")
const password=fresh()
it('Hivebot checks space-specific AI decisions and upstream voice permission',async()=>{
  const {createApp}=await import('@rakazo/api/app')
  const address='orchard@account.test',other='pear@account.test'
  const log:string[]=[]
  let app:Awaited<ReturnType<typeof createApp>>['app']
  const {withSpeechCost}=await import('../../../../apps/api/src/voice/operator-cost.js')
  const dispatches:string[]=[],gates:string[]=[]
  const {hasDeploymentVoiceConsent}=await import('../../../../apps/api/src/voice/deployment-consent.js')
  const price={model:'speech-model',unit:'characters' as const,microsPerUnit:15,maxRequestMicros:100000,source:'https://pricing.example/speech',version:'test-v1'}
  const voice={provider:'google',connection:{plaintext:fresh()},voiceId:'test-voice',allowUnmeteredUsage:true,
    pricing:{synthesize:price,transcribe:{...price,unit:'seconds' as const}},liveFallbacks:[{provider:'openai',
      connection:{plaintext:fresh()},voiceId:'marin',pricing:{...price,unit:'seconds' as const,model:'live-model'}}]}
  process.env.DEPLOYMENT_VOICE=JSON.stringify(voice)
  let origin='',userId=''
  const permissions:boolean[]=[]
  const unexpected:string[]=[]
  const denied=async()=>{unexpected.push('fetch');throw Error('External fetch disabled')}
  const previous=globalThis.fetch
  globalThis.fetch=denied
  const op={synthesize:true,transcribe:true}
  const server=createServer(async(req,res)=>{
    try{
      const url=new URL(req.url!,origin)
      const path=url.pathname
      if(!app || url.origin!==origin || 'http://'+req.headers.host!==origin || req.headers.origin!==origin || url.search ||
        !(req.method==='GET' && ['/api/auth/get-session','/api/auth/account-security','/api/auth/capabilities'].includes(path)
        || req.method==='POST' && ['/api/auth/sign-in/email','/api/auth/sign-out','/rpc/me','/rpc/spaces/list',
          '/rpc/aiConsent/status','/rpc/aiConsent/allow','/rpc/aiConsent/decline','/rpc/aiConsent/revoke'].includes(path))){
        unexpected.push('route')
        res.writeHead(403)
        return res.end()
      }
      const headers=new Headers()
      for(const key of ['origin','content-type','cookie','x-rakazo-expected-user-id','x-rakazo-space-id']){
        const value=req.headers[key]
        if(typeof value==='string')headers.set(key,value)
      }
      const chunks=[]
      for await(const chunk of req)chunks.push(chunk)
      const response=await app.request(url.href,{method:req.method,headers,body:chunks.length?Buffer.concat(chunks):undefined})
      if(path.startsWith('/rpc/aiConsent/')){
        const spaceId=headers.get('x-rakazo-space-id')
        if(!spaceId || headers.get('x-rakazo-expected-user-id')!==userId)throw Error('wrong session')
        const allowed=await hasDeploymentVoiceConsent(db,{spaceId,userId},voice,op)
        if(!permissions.length || path!=='/rpc/aiConsent/status'){
          permissions.push(allowed)
          const phrase='Orchard fixture '+permissions.length
          try{
            await runAsTenant({spaceId,userId},()=>withSpeechCost({prisma:handles.prisma,env:{deploymentVoice:voice}},{spaceId,userId},
              {deployment:true,cred:{provider:voice.provider}},{operation:'synthesize',text:phrase},async()=>{
                dispatches.push(phrase)
                return {providerRequestId:fresh()}
              }))
            gates.push('delivered')
          }catch(e){
            if(!(e instanceof Error) || !e.message.includes('Review voice data sharing'))throw e
            gates.push('denied')
          }
        }
      }
      log.push(path+' '+response.status)
      if(!response.ok)console.log('HTTP status',path,response.status)
      res.setHeader('Set-Cookie',response.headers.getSetCookie())
      res.writeHead(response.status,{'content-type':response.headers.get('content-type')!,'cache-control':'no-store'})
      res.end(Buffer.from(await response.arrayBuffer()))
    }catch{res.writeHead(500);res.end()}
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  const bound=server.address()
  if(!bound || typeof bound==='string')throw Error('loopback required')
  origin='http://127.0.0.1:'+bound.port
  const dataDir=await mkdtemp(join(tmpdir(),'hive-consent-'))
  const handles=await createApp({databaseUrl:process.env.DATABASE_URL!,dataDir,
    sandboxProvider:'fake',agentRuntime:'scripted',wakeupDriver:'memory',
    authSecret:fresh(),authUrl:origin,webOrigin:origin,breachedPasswordCheck:false})
  app=handles.app
  const db=asSystem(handles.prisma)
  const post=(op:string,data:unknown)=>app.request(origin+'/api/auth/'+op,{method:'POST',
    body:JSON.stringify(data),headers:{origin,'content-type':'application/json'}})
  const desktop=async(stage:string)=>{
    const config=join(dataDir,'fixture.json')
    await writeFile(config,JSON.stringify({origin,email:address,password,stage}),{mode:0o600,flag:'wx'})
    try{
      const child=spawn('bash',[join(fixture,'../inbox/replay.sh'),process.env.HIVE_APP!,
        join(process.env.HIVE_OUT!,stage),'team-consent',config],{stdio:'inherit',timeout:145000})
      expect((await once(child,'exit'))[0]).toBe(0)
    }finally{await unlink(config)}
  }
  try{
    expect((await post('sign-up/email',{email:other,name:'Other account',password:fresh()})).status).toBe(200)
    const first=await post('sign-up/email',{email:address,name:'Orchard',password})
    expect(first.status).toBe(200)
    userId=(await db.user.findUniqueOrThrow({where:{email:address}})).id
    const otherId=(await db.user.findUniqueOrThrow({where:{email:other}})).id
    await desktop('sharing')
    expect(log.filter(s=>s==='/rpc/aiConsent/allow 200')).toHaveLength(1)
    expect(log.filter(s=>s==='/rpc/aiConsent/decline 200')).toHaveLength(1)
    expect(log.filter(s=>s==='/rpc/aiConsent/revoke 200')).toHaveLength(2)
    expect(permissions).toEqual([false,false,true,false,false])
    expect(await db.aiDataDecision.count({where:{userId,decision:'UNANSWERED'}})).toBe(2)
    expect(await db.aiDataDecision.count({where:{userId:otherId}})).toBe(0)
    expect(gates).toEqual(['denied','denied','delivered','denied','denied'])
    expect(await db.speechCost.count({where:{userId}})).toBe(1)
    expect(dispatches).toEqual(['Orchard fixture 3'])
    expect(unexpected).toEqual([])
    console.log('PASS withSpeechCost called the in-memory speech adapter once in five attempts, after explicit approval only')
    console.log('PASS cancel: no POST mutation, decline fallback, allow primary, revoke primary, reset all')
    console.log('PASS upstream voice permission: denied, denied, allowed, denied, denied. No provider calls or other account writes.')
  }finally{
    server.close()
    server.closeAllConnections()
    await handles.stop()
    globalThis.fetch=previous
    await rm(dataDir,{recursive:true,force:true})
  }
})
