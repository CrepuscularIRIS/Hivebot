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
if(!fixture || !/^postgresql:\/\/fixture@localhost:55441\/feedback24\?host=\/tmp\/hive-feedback\.\w+$/.test(process.env.DATABASE_URL??""))throw Error("Disposable entry service required")
const password=fresh()
it('Hivebot reviews, edits and posts a single report',async()=>{
  const {createApp}=await import('@rakazo/api/app')
  const address='orchard@account.test'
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
          '/rpc/feedback/submit'].includes(path))){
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
      if(path==='/rpc/feedback/submit' && response.ok && !log.includes(path+' 200')){
        const stored=await db.feedbackReport.findFirstOrThrow()
        // Prime the hourly quota with four fixture rows, without making extra submissions.
        const seed={userId:stored.userId,spaceId:stored.spaceId,kind:'feedback',description:'quota fixture'}
        for(let i=0;i<4;i++)await db.feedbackReport.create({data:seed})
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
  const dataDir=await mkdtemp(join(tmpdir(),'hive-feedback-'))
  const handles=await createApp({databaseUrl:process.env.DATABASE_URL!,dataDir,
    billing:provider,sandboxProvider:'fake',agentRuntime:'scripted',wakeupDriver:'memory',
    authSecret:fresh(),authUrl:origin,webOrigin:origin,breachedPasswordCheck:false})
  app=handles.app
  const db=asSystem(handles.prisma)
  const post=(op:string,data:unknown)=>app.request(origin+'/api/auth/'+op,{method:'POST',
    body:JSON.stringify(data),headers:{origin,'content-type':'application/json'}})
  const desktop=async(stage:string,email:string)=>{
    const config=join(dataDir,'fixture.json')
    await writeFile(config,JSON.stringify({origin,email,password,stage}),{mode:0o600,flag:'wx'})
    try{
      const child=spawn('bash',[join(fixture,'../inbox/replay.sh'),process.env.HIVE_APP!,
        join(process.env.HIVE_OUT!,stage),'team-feedback',config],{stdio:'inherit',timeout:145000})
      expect((await once(child,'exit'))[0]).toBe(0)
    }finally{await unlink(config)}
  }
  try{
    expect((await post('sign-up/email',{email:address,name:'Orchard',password})).status).toBe(200)
    const user=await db.user.findUniqueOrThrow({where:{email:address}})
    await desktop('owner',address)
    expect(log.filter(s=>s.startsWith('/rpc/feedback/submit'))).toEqual(['/rpc/feedback/submit 200','/rpc/feedback/submit 429'])
    expect(await db.feedbackReport.count()).toBe(5)
    const reports=await db.feedbackReport.findMany({where:{description:{not:'quota fixture'}}})
    expect(reports).toHaveLength(1)
    expect(reports[0].userId===user.id && Boolean(reports[0].spaceId)).toBe(true)
    expect(reports[0].kind).toBe('bug')
    expect(reports[0].description).toBe('Folder picker\n切换空间后保留目录')
    expect(unexpected).toEqual([])
    expect(provider.byokCheckouts.size).toBe(0)
    console.log('PASS one confirmed bug stored with user, space and edited text. Four fixture rows, 429 on next attempt, no checkout or unexpected requests')
  }finally{
    server.close()
    server.closeAllConnections()
    await handles.stop()
    globalThis.fetch=previous
    await rm(dataDir,{recursive:true,force:true})
  }
})
