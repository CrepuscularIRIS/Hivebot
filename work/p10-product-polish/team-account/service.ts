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
if(!fixture || !/^postgresql:\/\/fixture@localhost:55439\/profile19\?host=\/tmp\/hive-profile\.\w+$/.test(process.env.DATABASE_URL??""))throw Error("Disposable entry service required")
const password=fresh(), replacement=fresh()
it('Hivebot account changes and export operate on only the signed-in user',async()=>{
  const {createApp}=await import('@rakazo/api/app')
  const address='orchard@account.test',other='pear@account.test'
  const log:string[]=[]
  let app:Awaited<ReturnType<typeof createApp>>['app']
  let origin='',issued=false
  const server=createServer(async(req,res)=>{
    try{
      const url=new URL(req.url!,origin)
      const path=url.pathname
      const archive=path==='/api/account/export'
      const auth=path.slice('/api/auth/'.length)
      if(!app || url.origin!==origin || 'http://'+req.headers.host!==origin ||
        (archive?(req.headers.cookie || !issued || req.method!=='GET'||!url.searchParams.get('token')):
          req.headers.origin!==origin || url.search || !(
            (path.startsWith('/api/auth/') && (req.method==='POST'?
              ['sign-in/email','sign-out','update-user','change-password','revoke-other-sessions','confirm-identity',
                'delete-user','passkey/update-passkey','passkey/delete-passkey'].includes(auth):
              req.method==='GET' && ['get-session','account-security','list-sessions','capabilities','passkey/list-user-passkeys'].includes(auth)))
            || req.method==='POST' && ['/rpc/me','/rpc/export/accountToken','/rpc/billing/accountDeletion'].includes(path)
          ))){
        res.writeHead(403)
        return res.end()
      }
      const headers=new Headers()
      for(const key of ['origin','content-type','cookie','x-rakazo-expected-user-id']){
        const value=req.headers[key]
        if(typeof value==='string')headers.set(key,value)
      }
      const chunks=[]
      for await(const chunk of req)chunks.push(chunk)
      const response=await app.request(url.href,{method:req.method,headers,body:chunks.length?Buffer.concat(chunks):undefined})
      if(path==='/rpc/export/accountToken' && response.ok)issued=true
      log.push(path+' '+response.status)
      if(!response.ok)console.log('HTTP status',path,response.status)
      res.setHeader('Set-Cookie',response.headers.getSetCookie())
      res.writeHead(response.status,{'content-type':response.headers.get('content-type')!,'cache-control':'no-store'})
      res.end(Buffer.from(await response.arrayBuffer()))
      if(archive){
        issued=false
        log.push('spent '+(await app.request(url.href)).status)
      }
    }catch{res.writeHead(500);res.end()}
  })
  server.listen(0,'127.0.0.1')
  await once(server,'listening')
  const bound=server.address()
  if(!bound || typeof bound==='string')throw Error('loopback required')
  origin='http://127.0.0.1:'+bound.port
  const dataDir=await mkdtemp(join(tmpdir(),'hive-profile-'))
  const handles=await createApp({databaseUrl:process.env.DATABASE_URL!,dataDir,
    sandboxProvider:'fake',agentRuntime:'scripted',wakeupDriver:'memory',
    authSecret:fresh(),authUrl:origin,webOrigin:origin,breachedPasswordCheck:false})
  app=handles.app
  const db=asSystem(handles.prisma)
  const post=(op:string,data:unknown)=>app.request(origin+'/api/auth/'+op,{method:'POST',
    body:JSON.stringify(data),headers:{origin,'content-type':'application/json'}})
  const desktop=async(stage:string)=>{
    const config=join(dataDir,'fixture.json')
    await writeFile(config,JSON.stringify({origin,email:address,password,replacement,stage}),{mode:0o600,flag:'wx'})
    try{
      const child=spawn('bash',[join(fixture,'../inbox/replay.sh'),process.env.HIVE_APP!,
        join(process.env.HIVE_OUT!,stage),'team-account',config],{stdio:'inherit',timeout:145000})
      expect((await once(child,'exit'))[0]).toBe(0)
    }finally{await unlink(config)}
  }
  try{
    expect((await post('sign-up/email',{email:other,name:'Other account',password:fresh()})).status).toBe(200)
    const first=await post('sign-up/email',{email:address,name:'Orchard',password})
    expect(first.status).toBe(200)
    const cookie=first.headers.getSetCookie().map(x=>x.split(';')[0]).join('; ')
    const user=await db.user.findUniqueOrThrow({where:{email:address}})
    await db.passkey.create({data:{id:fresh(),name:'Sample key',publicKey:fresh(),credentialID:fresh(),userId:user.id,
      counter:0,deviceType:'singleDevice',backedUp:false}})
    await desktop('profile')
    expect((await db.user.findUniqueOrThrow({where:{email:address}})).name).toBe('Orchard editor')
    expect(await db.passkey.count({where:{userId:user.id}})).toBe(0)
    expect(!!(await (await app.request(origin+'/api/auth/get-session',{headers:{origin,cookie}})).json())?.user).toBe(false)
    expect((await post('sign-in/email',{email:address,password})).ok).toBe(false)
    for(const path of ['update-user','change-password','revoke-other-sessions','passkey/update-passkey','passkey/delete-passkey'])
      expect(log.filter(s=>s==='/api/auth/'+path+' 200')).toHaveLength(1)
    expect(log.filter(s=>s==='/rpc/export/accountToken 200')).toHaveLength(1)
    expect(log.filter(s=>s==='/api/account/export 200')).toHaveLength(1)
    expect(log.filter(s=>s==='spent 410')).toHaveLength(1)
    expect(log.some(s=>s.includes('delete-user'))).toBe(false)
    console.log('PASS session invalidated, one rename, password change, test passkey renamed and removed, one export, reuse 410, cancellation retained user')
    await desktop('delete')
    expect(log.filter(s=>s==='/api/auth/delete-user 200')).toHaveLength(1)
    expect(await db.user.count({where:{email:address}})).toBe(0)
    expect(await db.user.count({where:{email:other}})).toBe(1)
    console.log('PASS new password works, confirmed test account removed, unrelated account preserved')
  }finally{
    server.close()
    server.closeAllConnections()
    await handles.stop()
    await rm(dataDir,{recursive:true,force:true})
  }
})
