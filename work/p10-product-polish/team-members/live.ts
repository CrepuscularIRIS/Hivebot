// Optional Electron smoke, inserted into a disposable copy of the upstream suite.
// Login and external services use fixtures. Space and organization RPCs use the upstream router.
it('runs the desktop against the PostgreSQL router',async()=>{
  const {createServer}=await import('node:http')
  const {spawn}=await import('node:child_process')
  const {once}=await import('node:events')
  const {writeFile,unlink}=await import('node:fs/promises')
  const {join}=await import('node:path')
  const owner=await person('Kai'),guest=await person('Mira')
  const spaceId=await sharedSpace(owner,'Orchard')
  const sessions=new Map<string,Person>()
  const password=randomUUID()
  const log:string[]=[]
  let origin=''
  const server=createServer(async(req,res)=>{
    const reply=(code:number,payload:unknown)=>{
      res.writeHead(code,{'content-type':'application/json','cache-control':'no-store'})
      res.end(JSON.stringify(payload))
    }
    try{
      if(!origin || req.headers.origin!==origin || 'http://'+req.headers.host!==origin)return reply(403,{})
      const chunks=[]
      for await(const chunk of req)chunks.push(chunk)
      const body=Buffer.concat(chunks).toString()
      const route=req.url!
      if(route==='/api/auth/sign-in/email'){
        const auth=JSON.parse(body)
        const who=[owner,guest].find(p=>p.actor.email===auth.email)
        if(!who || auth.password!==password)return reply(401,{})
        const cookie='fixture='+randomUUID()
        sessions.set(cookie,who)
        res.setHeader('Set-Cookie',cookie+'; Path=/; HttpOnly; SameSite=Strict')
        return reply(200,{user:{id:who.id}})
      }
      const cookie=req.headers.cookie??''
      const who=sessions.get(cookie)
      if(!who)return reply(401,{})
      if(route==='/api/auth/get-session')return reply(200,{user:{id:who.id,email:who.actor.email}})
      if(route==='/api/auth/sign-out'){
        sessions.delete(cookie)
        return reply(200,{success:true})
      }
      if(req.method!=='POST'||!/^\/rpc\/(spaces|spacePolicy|spaceSettings|organizations)\/[a-zA-Z/]+$/.test(route) ||
         req.headers['x-rakazo-expected-user-id']!==who.id)return reply(403,{})
      const bound=req.headers['x-rakazo-space-id']
      const unbound=(route.startsWith('/rpc/organizations/') && route!=='/rpc/organizations/integrations') || ['/rpc/spaces/list','/rpc/spaces/invites/preview','/rpc/spaces/invites/accept'].includes(route)
      if(unbound?bound!==undefined:typeof bound!=='string')return reply(403,{})
      const scope=String(bound??who.spaceId)
      if(!await system.spaceMember.findFirst({where:{spaceId:scope,userId:who.id}}))return reply(403,{})
      if(route==='/rpc/organizations/integrations' &&
        !await system.space.findFirst({where:{id:scope,organizationId:organizations.at(-1)}}))return reply(403,{})
      const {response}=await handler.handle(new Request(origin+route,{
        method:'POST',body,headers:{'content-type':'application/json'},
      }),{prefix:'/rpc',context:{actor:{...who.actor,spaceId:scope}}})
      log.push(route+' '+response!.status)
      const result=await response!.json()
      if(route==='/rpc/organizations/create' && response!.ok)organizations.push(result.json.id)
      reply(response!.status,result)
    }catch{reply(500,{})}
  })
  const root=process.env.HIVE_CASE!
  const config=join(process.env.HIVE_TMP!,'fixture.json')
  try{
    server.listen(0,'127.0.0.1')
    await once(server,'listening')
    origin='http://127.0.0.1:'+server.address()!.port
    desktopEnv.webOrigin=origin
    await writeFile(config,JSON.stringify({origin,password,owner:owner.actor.email,guest:guest.actor.email}),{mode:0o600})
    const child=spawn('bash',[join(root,'../quiet-replay/run.sh'),'python','-uB',join(root,'live.py'),
      process.env.HIVE_APP!,process.env.HIVE_OUT!,config],{stdio:'inherit',timeout:105000})
    const [code]=await once(child,'exit')
    expect(code).toBe(0)
    expect(sessions.size).toBe(0)
    expect(log.filter(v=>v.startsWith('/rpc/spaces/invites/accept'))).toEqual(['/rpc/spaces/invites/accept 200'])
    expect(log).toContain('/rpc/spaces/members/remove 200')
    expect(log).toContain('/rpc/spaces/invites/preview 404')
    expect(await system.spaceMember.count({where:{spaceId}})).toBe(1)
    const orgLog=log.filter(v=>v.startsWith('/rpc/organizations/'))
    expect(orgLog.filter(v=>v.includes('/invitations/create'))).toEqual(['/rpc/organizations/invitations/create 200'])
    expect(orgLog.filter(v=>v.includes('/invitations/accept'))).toEqual(['/rpc/organizations/invitations/accept 200'])
    expect(orgLog).toContain('/rpc/organizations/members/remove 200')
    expect(orgLog).toContain('/rpc/organizations/integrations 200')
    expect(orgLog.filter(v=>v.includes('/setPolicy'))).toEqual(Array(2).fill('/rpc/organizations/setPolicy 200'))
    expect(orgLog).toContain('/rpc/organizations/invitations/preview 404')
    console.log('PASS Electron organizations + PostgreSQL',orgLog.length,'RPCs, one create and accept, no mail transport, zero sessions')
    console.log('PASS Electron + upstream RPC + PostgreSQL',log.length-orgLog.length,'RPCs, one accept, removed guest denied, 0 sessions')
  }finally{
    desktopEnv.webOrigin=webOrigin
    server.close()
    server.closeAllConnections()
    await unlink(config).catch(()=>{})
  }
},120000)
