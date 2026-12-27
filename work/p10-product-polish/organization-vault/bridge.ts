// Runs inside the pinned upstream space-members test suite with a temporary database.
it('isolates organization bot access and protected browser state',async()=>{
  const {EventEmitter}=await import('node:events')
  const {dispatchTeam}=await import(/* @vite-ignore */ process.env.HIVE_MODULE!)
  const who=await person('vault-owner')
  const foreign=await person('foreign')
  const trace:string[]=[]
  let deletes=0
  const mismatches:string[]=[]
  const user={id:who.id,email:who.actor.email}
  const sender=new EventEmitter()
  let scope=who.spaceId
  const jar={clearStorageData:async()=>{},fetch:async(url:string,init:RequestInit)=>{
    const path=new URL(url).pathname
    if(path.startsWith('/api/auth/'))return Response.json({user,success:true})
    const headers=new Headers(init.headers)
    const isVault=path.startsWith('/rpc/organizations/vault/')
    const space=headers.get('x-rakazo-space-id')
    if(space!==(isVault?scope:null)||headers.get('x-rakazo-expected-user-id')!==user.id)mismatches.push(path)
    if(path==='/rpc/organizations/remove')deletes++
    if(isVault)trace.push(path.split('/').pop()!)
    const {response}=await handler.handle(new Request(url,init),{prefix:'/rpc',
      context:{actor:{...who.actor,spaceId:space??who.spaceId}}})
    return response!
  }}
  const session={fromPartition:()=>jar}
  const {id}=await dispatchTeam(sender,{op:'prepare',origin:webOrigin},session)
  const run=(op:string,args={})=>dispatchTeam(sender,{id,op,...args},session)
  expect(await run('login',{email:user.email,password:'fixture'})).toEqual({email:user.email})
  const start=await run('organizations',{organizationId:who.organizationId})
  expect((await run('reviewOrg',{ticket:start.ticket,action:'deleteOrganization'})).error).toBe('orgAccess')
  const newPage=await run('organizations',{organizationId:who.organizationId})
  const disposable=await run('reviewOrg',{ticket:newPage.ticket,action:'create',name:'Temporary lab'})
  const temporary=await run('applyOrg',{ticket:disposable.ticket})
  const organizationId=temporary.org.organizationId
  organizations.push(organizationId)
  const reviewDelete=async()=>{
    const orgPage=await run('organizations',{organizationId})
    return run('reviewOrg',{ticket:orgPage.ticket,action:'deleteOrganization'})
  }
  const erase=(step,confirm,id=organizationId)=>run('applyOrg',{ticket:step.ticket,confirm,organizationId:id})
  expect((await erase(await reviewDelete(),'temporary lab')).error).toBe('orgChanged')
  expect((await erase(await reviewDelete(),'Temporary lab',who.organizationId)).error).toBe('orgChanged')
  const stale=await reviewDelete()
  await system.organization.update({where:{id:organizationId},data:{name:'Renamed'}})
  expect((await erase(stale,'Temporary lab')).error).toBe('orgChanged')
  expect(deletes).toBe(0)
  const ready=await reviewDelete()
  const done=await erase(ready,'Renamed')
  expect(done.error).toBeUndefined()
  expect(done.notice.deleted).toBe(true)
  expect(done.org.organizationId).toBe(who.organizationId)
  expect(await system.organization.findUnique({where:{id:organizationId}})).toBeNull()
  expect(await system.space.count({where:{organizationId}})).toBe(0)
  expect((await erase(ready,'Renamed')).error).toBe('orgChanged')
  expect(deletes).toBe(1)
  console.log('PASS one temporary empty organization deleted, last owned, wrong name, wrong target, concurrent rename and replay denied')
  const created=await run('reviewOrg',{action:'create',name:'Isolated',ticket:(await run('organizations',{organizationId:who.organizationId})).ticket})
  const page=await run('applyOrg',{ticket:created.ticket})
  const org=page.org.organizationId
  organizations.push(org)
  scope=(await system.space.findFirstOrThrow({where:{organizationId:org}})).id
  expect(scope).not.toBe(who.spaceId)
  const bot=(userId:string,spaceId:string)=>system.bot.create({data:{name:'Atlas',color:'blue',spaceId,userId}})
  const [local,outside]=await Promise.all([bot(who.id,scope),bot(foreign.id,foreign.spaceId)])
  const open=async()=>{
    const {ticket}=await run('organizations',{organizationId:org})
    return run('openVault',{ticket,space:foreign.spaceId})
  }
  const stage=async(action:string,args={})=>run('reviewVault',{ticket:(await open()).ticket,action,...args})
  const apply=async(action:string,args={},input={})=>{
    const review=await stage(action,args)
    expect(review.error).toBeUndefined()
    const saved=await run('applyVault',{ticket:review.ticket,...input})
    expect(saved.error).toBeUndefined()
    expect(saved.vault.saved).toBe(true)
    return saved.vault.logins
  }
  const options={name:'Shared calendar',site:'https://example.test/login'}
  const initial=await open()
  expect(initial.vault.agents.map(a=>a.id)).toEqual([local.id])
  expect((await stage('create',{...options,botIds:[outside.id]})).error).toBe('vaultChanged')
  const [item]=await apply('create',{...options,botIds:[]},{botIds:[outside.id]})
  expect(item.botIds).toEqual([])
  const target={loginId:item.id}
  const [granted]=await apply('setAgents',{...target,botIds:[local.id]})
  expect(granted.botIds).toEqual([local.id])
  const pending=await stage('setAgents',{...target,botIds:[]})
  await system.organizationLoginGrant.deleteMany({where:target})
  expect((await run('applyVault',{ticket:pending.ticket})).error).toBe('vaultChanged')
  expect(trace.filter(x=>x==='setAgents')).toHaveLength(1)
  const input={url:'https://example.test/start',usernameLabel:'Username',passwordLabel:'Password',
    username:randomUUID(),password:' '+randomUUID()+' ',submitLabel:'Continue',successHeading:'Welcome'}
  const [signed]=await apply('signIn',target,input)
  expect(signed.hasSession).toBe(true)
  expect(vaultLaunch).toHaveBeenCalledTimes(1)
  const steps=(vaultLaunch.mock.calls[0][0] as {steps:{text?:string}[]}).steps
  expect(steps.length===4 && steps[0].text===input.username && steps[1].text===input.password).toBe(true)
  const stored=()=>system.organizationLogin.findUniqueOrThrow({where:{id:item.id}})
  const cipher=(await stored()).sessionCipher
  expect(cipher?.startsWith('v2:')).toBe(true)
  const decrypted=JSON.parse(await vaultEncryption.load(cipher!,item.id))
  expect(decrypted.origins.map(o=>o.origin)).toEqual(['https://example.test'])
  expect([cipher,input.password,input.username,decrypted.origins[0].localStorage[0].value].every(
    value=>!JSON.stringify(signed).includes(value!))).toBe(true)
  const [revoked]=await apply('revokeSession',target)
  expect(revoked.hasSession).toBe(false)
  expect((await stored()).sessionCipher).toBeNull()
  expect(await apply('remove',target)).toEqual([])
  expect(await system.organizationLogin.count({where:{organizationId:org}})).toBe(0)
  expect(mismatches).toEqual([])
  expect(new Set(trace).size).toBe(7)
  expect(await run('close')).toEqual({revoked:true})
  vaultLaunch.mockClear()
  console.log('PASS seven organization vault routes, scoped headers, no default grant, concurrent edit rejected, encrypted same-site state, revoke and delete',trace.length,'vault requests')
})
