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
import {BillingEmulator} from '@rakazo/adapters'

const fresh=()=>randomBytes(24).toString('hex')
const fixture=process.env.HIVE_CASE!
if(!fixture || !/^postgresql:\/\/fixture@localhost:55441\/referral21\?host=\/tmp\/hive-referral\.\w+$/.test(process.env.DATABASE_URL??""))throw Error("Disposable entry service required")
const password=fresh()
it('Hivebot copies a referral and claims from a second organization',async()=>{
  const {createApp}=await import('@rakazo/api/app')
  const address='orchard@account.test',other='pear@account.test'
  const log:string[]=[]
  let app:Awaited<ReturnType<typeof createApp>>['app']
  const provider=new BillingEmulator({modelCredits:true,namespace:fresh()})
  const unexpected:string[]=[]
  let origin=''
  const denied=async()=>{unexpected.push('fetch');throw Error('External fetch disabled')}
  const previous=globalThis.fetch
  globalThis.fetch=denied
  const server=createServer(async(req,res)=>{
    try{
      const url=new URL(req.url!,origin)
      const path=url.pathname
      if(!app || url.origin!==origin || 'http://'+req.headers.host!==origin || req.headers.origin!==origin || url.search ||
        !(req.method==='GET' && ['/api/auth/get-session','/api/auth/account-security','/api/auth/capabilities'].includes(path)
        || req.method==='POST' && ['/api/auth/sign-in/email','/api/auth/sign-out','/rpc/me','/rpc/spaces/list',
          '/rpc/organizations/list','/rpc/billing/status','/rpc/billing/claimReferral'].includes(path))){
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
      if(path==='/rpc/billing/status' && Buffer.concat(chunks).toString().includes('referralCode'))unexpected.push('implicit')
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
  const dataDir=await mkdtemp(join(tmpdir(),'hive-referral-'))
  const handles=await createApp({databaseUrl:process.env.DATABASE_URL!,dataDir,
    billing:provider,sandboxProvider:'fake',agentRuntime:'scripted',wakeupDriver:'memory',
    authSecret:fresh(),authUrl:origin,webOrigin:origin,breachedPasswordCheck:false})
  app=handles.app
  const db=asSystem(handles.prisma)
  const post=(op:string,data:unknown)=>app.request(origin+'/api/auth/'+op,{method:'POST',
    body:JSON.stringify(data),headers:{origin,'content-type':'application/json'}})
  const desktop=async(stage:string,email:string,link?:string)=>{
    const config=join(dataDir,'fixture.json')
    await writeFile(config,JSON.stringify({origin,email,password,stage,link}),{mode:0o600,flag:'wx'})
    try{
      const child=spawn('bash',[join(fixture,'../inbox/replay.sh'),process.env.HIVE_APP!,
        join(process.env.HIVE_OUT!,stage),'team-referral',config],{stdio:'inherit',timeout:145000})
      expect((await once(child,'exit'))[0]).toBe(0)
    }finally{await unlink(config)}
  }
  try{
    expect((await post('sign-up/email',{email:other,name:'Pear',password})).status).toBe(200)
    const first=await post('sign-up/email',{email:address,name:'Orchard',password})
    expect(first.status).toBe(200)
    const owner=async(email:string)=>{
      const user=await db.user.findUniqueOrThrow({where:{email}})
      return (await db.member.findFirstOrThrow({where:{userId:user.id,role:'owner'}})).organizationId
    }
    const from=await owner(address), to=await owner(other)
    expect(from!==to).toBe(true)
    await desktop('owner',address)
    expect(await db.referral.count()).toBe(0)
    const {code}=await db.referralCode.findUniqueOrThrow({where:{organizationId:from}})
    await desktop('claim',other,origin+'/sign-up?ref='+code)
    expect(log.filter(s=>s==='/rpc/billing/claimReferral 200')).toHaveLength(1)
    expect(await db.referral.count()).toBe(1)
    const record=await db.referral.findUniqueOrThrow({where:{organizationId:to}})
    expect(record.referrerOrganizationId===from && record.rewardedAt===null).toBe(true)
    expect(unexpected).toEqual([])
    expect(provider.byokCheckouts.size).toBe(0)
    console.log('PASS cross-account attribution, one claim, no automatic subscription, no reward for claim alone')
  }finally{
    server.close()
    server.closeAllConnections()
    await handles.stop()
    globalThis.fetch=previous
    await rm(dataDir,{recursive:true,force:true})
  }
})
