  it('Hivebot desktop uses real email login, server review and paused creation',async()=>{
    const {createServer}=await import('node:http')
    const {spawn}=await import('node:child_process')
    const {once}=await import('node:events')
    const {writeFile,unlink}=await import('node:fs/promises')
    const {join}=await import('node:path')
    const {bot}=await seedTemplate('desktop')
    const owner=`orchard-desktop-${stamp}@rakazo.test`
    const reader=`orchard-reader-${stamp}@rakazo.test`
    const person=await ownerOf(await signup(app,reader))
    await adminCookie()
    const log:string[]=[]
    let origin=''
    const server=createServer(async(req,res)=>{
      try{
        const route=req.url!
        if(!origin || req.headers.origin!==origin || 'http://'+req.headers.host!==origin ||
           !(req.method==='POST' && /^\/(api\/auth\/sign-(in\/email|out)|rpc\/(me|spaces\/list|bots\/(get|list|listArchived|templates|templateShares|templateSharing|shareTemplate|reviewTemplateShare|createFromTemplate|unshareTemplate)|routines\/list|agentSkills\/(get|list)))$/.test(route)
             || req.method==='GET' && route==='/api/auth/get-session')){
          res.writeHead(403)
          return res.end()
        }
        const headers=new Headers({origin:'http://127.0.0.1:5173'})
        for(const key of ['cookie','content-type','x-rakazo-space-id','x-rakazo-expected-user-id']){
          const value=req.headers[key]
          if(typeof value==='string')headers.set(key,value)
        }
        const chunks=[]
        for await(const chunk of req)chunks.push(chunk)
        const response=await app.request(route,{method:req.method,headers,body:chunks.length?Buffer.concat(chunks):undefined})
        if(response.ok)log.push(route)
        else console.log('RPC status',route,response.status)
        res.setHeader('Set-Cookie',response.headers.getSetCookie())
        res.writeHead(response.status,{'content-type':'application/json','cache-control':'no-store'})
        res.end(Buffer.from(await response.arrayBuffer()))
      }catch{res.writeHead(500);res.end()}
    })
    server.listen(0,'127.0.0.1')
    await once(server,'listening')
    const address=server.address()
    if(!address || typeof address==='string')throw Error('loopback required')
    origin='http://127.0.0.1:'+address.port
    const config=join(process.env.HIVE_TMP!,'fixture.json')
    try{
      await writeFile(config,JSON.stringify({origin,owner,reader,admin:adminEmail,password:process.env.HIVE_PASSWORD}),{mode:0o600})
      const child=spawn('bash',[join(process.env.HIVE_CASE!,'../inbox/replay.sh'),process.env.HIVE_APP!,
        process.env.HIVE_OUT!,'template-share',config],{stdio:'inherit',timeout:155000})
      expect((await once(child,'exit'))[0]).toBe(0)
      for(const suffix of ['sign-in/email','get-session','sign-out'])
        expect(log.filter(p=>p==='/api/auth/'+suffix)).toHaveLength(6)
      for(const name of ['shareTemplate','reviewTemplateShare','createFromTemplate','unshareTemplate'])
        expect(log.filter(p=>p==='/rpc/bots/'+name)).toHaveLength(1)
      const copies=await db.bot.findMany({where:{...person,name:'Orchard copy'}})
      expect(copies).toHaveLength(1)
      expect((await db.routine.findMany({where:{botId:copies[0].id}})).map(r=>r.active)).toEqual([false])
      expect(await db.botTemplateShare.count({where:{botId:bot.id}})).toBe(0)
      console.log('PASS 6 email logins/session reads/sign-outs, 4 writes, one retained copy and one paused routine after withdrawal')
    }finally{
      server.close()
      server.closeAllConnections()
      await unlink(config).catch(()=>{})
    }
  })
