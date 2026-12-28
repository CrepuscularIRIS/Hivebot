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

const fresh=()=>randomBytes(24).toString('hex')
const fixture=process.env.HIVE_CASE!
if(!fixture || !/^postgresql:\/\/fixture@localhost:55438\/entry18\?host=\/tmp\/hive-entry\.\w+$/.test(process.env.DATABASE_URL??""))throw Error("Disposable entry service required")
const password=fresh(), replacement=fresh()
const accounts=['open','verified']
for(const mode of accounts){
  it('Hivebot registration and recovery · '+mode,async()=>{
    const {createApp}=await import('@rakazo/api/app')
    const address=mode+'@orchard.test'
    const log:string[]=[],mail:string[]=[]
    let app:Awaited<ReturnType<typeof createApp>>['app']
    let origin=''
    const server=createServer(async(req,res)=>{
      try{
        const route=req.url!
        if(!app || !origin || req.headers.origin!==origin || 'http://'+req.headers.host!==origin ||
          !(req.method==='POST' && /^\/api\/auth\/(sign-in\/email|sign-up\/email|sign-out|request-password-reset)$/.test(route)
            || req.method==='GET' && /^\/api\/auth\/(get-session|capabilities)$/.test(route))){
          res.writeHead(403)
          return res.end()
        }
        const headers=new Headers({origin,'content-type':'application/json',cookie:req.headers.cookie??''})
        const chunks=[]
        for await(const chunk of req)chunks.push(chunk)
        const response=await app.request(origin+route,{method:req.method,headers,body:chunks.length?Buffer.concat(chunks):undefined})
        log.push(route+' '+response.status)
        res.setHeader('Set-Cookie',response.headers.getSetCookie())
        res.writeHead(response.status,{'content-type':'application/json','cache-control':'no-store'})
        res.end(Buffer.from(await response.arrayBuffer()))
      }catch{res.writeHead(500);res.end()}
    })
    server.listen(0,'127.0.0.1')
    await once(server,'listening')
    const bound=server.address()
    if(!bound || typeof bound==='string')throw Error('loopback required')
    origin='http://127.0.0.1:'+bound.port
    const dataDir=await mkdtemp(join(tmpdir(),'hive-signup-'))
    const handles=await createApp({
      databaseUrl:process.env.DATABASE_URL!,dataDir,
      sandboxProvider:'fake',agentRuntime:'scripted',wakeupDriver:'memory',
      authSecret:fresh(),authUrl:origin,webOrigin:origin,breachedPasswordCheck:false,
      signupAllowlist:mode==='verified'?'@orchard.test':undefined,
      email:{describe:()=>({id:'offline-email',contractVersion:'1',adapterVersion:'1',capabilities:{transactional:true}}),
        send:async(message)=>{mail.push(message.text)}},
    })
    app=handles.app
    const db=asSystem(handles.prisma)
    const post=(op:string,data:unknown)=>app.request(origin+'/api/auth/'+op,{method:'POST',
      body:JSON.stringify(data),headers:{origin,'content-type':'application/json'}})
    const signIn=()=>post('sign-in/email',{email:address,password})
    const signup=()=>post('sign-up/email',{email:address,name:'Orchard reader',password})
    const desktop=async(stage:string)=>{
      const config=join(dataDir,'fixture.json')
      await writeFile(config,JSON.stringify({origin,email:address,password,stage}),{mode:0o600,flag:'wx'})
      try{
        const child=spawn('bash',[join(fixture,'../inbox/replay.sh'),process.env.HIVE_APP!,
          join(process.env.HIVE_OUT!,stage),'team-auth',config],{stdio:'inherit',timeout:120000})
        expect((await once(child,'exit'))[0]).toBe(0)
      }finally{await unlink(config)}
    }
    const ui=!!process.env.HIVE_APP
    try{
      if(ui)await desktop(mode)
      else expect((await signup()).status).toBe(200)
      expect(await db.user.count({where:{email:address}})).toBe(1)
      if(mode==='verified'){
        expect((await signIn()).status).toBe(403)
        const link=mail[0]?.match(/https?:\/\/[^\s<>]+\/api\/auth\/verify-email\?[^\s<>]+/)?.[0]
        expect(!!link && new URL(link).origin===origin).toBe(true)
        const verify=await app.request(link!,{headers:{origin}})
        expect([200,302]).toContain(verify.status)
        expect((await db.user.findUniqueOrThrow({where:{email:address}})).emailVerified).toBe(true)
        if(ui)await desktop('return')
        else expect((await signIn()).status).toBe(200)
        console.log('PASS allowlist signup, sign-in denied until verification, test mailbox link, sign-in after verification')
      }else{
        if(!ui)expect((await signup()).ok).toBe(false)
        expect(await db.user.count({where:{email:address}})).toBe(1)
        const session=await signIn()
        expect(session.status).toBe(200)
        const cookie=session.headers.getSetCookie().map(x=>x.split(';')[0]).join('; ')
        const active=async()=>!!(await (await app.request(origin+'/api/auth/get-session',{headers:{origin,cookie}})).json())?.user
        expect(await active()).toBe(true)
        const recover=()=>post('request-password-reset',{email:address,redirectTo:origin+'/reset-password'})
        const delivery=async()=>{
          await expect.poll(()=>mail.some(m=>m.includes('/reset-password/'))).toBe(true)
          const token=mail.find(m=>m.includes('/reset-password/'))?.match(/reset-password\/([^?\s]+)/)?.[1]
          mail.length=0
          expect(!!token).toBe(true)
          return ()=>post('reset-password',{newPassword:replacement,token})
        }
        if(!ui)expect((await recover()).status).toBe(200)
        const expired=await delivery()
        // Only this disposable service and one account exist in this database.
        const stored=await db.verification.findFirstOrThrow({orderBy:{createdAt:'desc'},select:{id:true}})
        await db.verification.update({where:{id:stored.id},data:{expiresAt:new Date(Date.now()-60000)}})
        expect((await expired()).ok).toBe(false)
        expect(await active()).toBe(true)
        expect((await recover()).status).toBe(200)
        const reset=await delivery()
        expect((await reset()).status).toBe(200)
        expect(await active()).toBe(false)
        expect((await reset()).ok).toBe(false)
        expect((await signIn()).ok).toBe(false)
        expect((await post('sign-in/email',{email:address,password:replacement})).status).toBe(200)
        console.log('PASS single user, expired link refused, active session preserved until reset, old session and password revoked, link not reusable')
      }
      if(ui){
        expect(log.filter(s=>s.startsWith('/api/auth/sign-up/email '))).toHaveLength(mode==='open'?2:1)
        expect(log.filter(s=>s==='/api/auth/request-password-reset 200')).toHaveLength(mode==='open'?1:0)
        expect(log.filter(s=>s==='/api/auth/get-session 200')).toHaveLength(1)
        console.log('PASS desktop HTTP status',log.join(' | '))
      }
    }finally{
      server.close()
      server.closeAllConnections()
      await handles.stop()
      await rm(dataDir,{recursive:true,force:true})
    }
  })
}
