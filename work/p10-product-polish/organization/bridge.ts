// Injected by team-members/bridge.py into the isolated upstream PostgreSQL suite.
it('Hivebot organization invitations, domains, roles, budgets and revocation',async()=>{
  const {EventEmitter}=await import('node:events')
  const {dispatchTeam}=await import(/* @vite-ignore */ process.env.HIVE_MODULE!)
  const requests:string[]=[]
  const invalid:string[]=[]
  let inventorySpace:string|null=null
  async function client(who:Person){
    const sender=new EventEmitter()
    const user={id:who.id,email:who.actor.email}
    const jar={
      clearStorageData:async()=>{},
      fetch:async(url:string,init:RequestInit)=>{
        const path=new URL(url).pathname
        if(path.startsWith('/api/auth/'))return Response.json({user,success:true})
        const hdr=new Headers(init.headers)
        const audit=path==='/rpc/audit/events'
        const scope=audit?hdr.get('x-rakazo-space-id'):path.endsWith('/integrations')?inventorySpace:null
        if(audit && !await system.spaceMember.findFirst({where:{userId:who.id,spaceId:scope!,organizationId}}))invalid.push(path)
        if(hdr.get('x-rakazo-space-id')!==scope || hdr.get('x-rakazo-expected-user-id')!==user.id ||
           (!audit && !path.startsWith('/rpc/organizations/')))invalid.push(path)
        requests.push(path)
        const {response}=await handler.handle(new Request(url,init),{prefix:'/rpc',context:{actor:{...who.actor,spaceId:scope??who.spaceId}}})
        return response!
      },
    }
    const {id}=await dispatchTeam(sender,{op:'prepare',origin:webOrigin},{fromPartition:()=>jar})
    const run=(op:string,args={})=>dispatchTeam(sender,{id,op,...args},session)
    const session={fromPartition:()=>jar}
    expect(await run('login',{email:user.email,password:'fixture'})).toEqual({email:user.email})
    return run
  }
  const alice=await person('harbor'),bob=await person('guest'),cara=await person('other')
  const owner=await client(alice),invitee=await client(bob),other=await client(cara)
  let organizationId=alice.organizationId
  async function stage(actor:typeof owner,action:string,input={}){
    const page=await actor('organizations',{organizationId})
    expect(page.error).toBeUndefined()
    return actor('reviewOrg',{ticket:page.ticket,action,...input})
  }
  async function act(actor:typeof owner,action:string,input={}){
    const review=await stage(actor,action,input)
    expect(review.error).toBeUndefined()
    const result=await actor('applyOrg',{ticket:review.ticket})
    expect(result.error).toBeUndefined()
    return result
  }
  async function linkFor(address:string){
    const page=await owner('organizations',{organizationId})
    expect(JSON.stringify(page)).not.toContain('/join/')
    const row=page.org.invitations.find(i=>i.email===address)
    expect(row).toBeDefined()
    return (await owner('orgLink',{ticket:page.ticket,index:row.index})).link.url
  }
  const made=await act(owner,'create',{name:'Harbor Review'})
  organizationId=made.org.organizationId
  organizations.push(organizationId)
  inventorySpace=(await system.space.findFirstOrThrow({where:{organizationId}})).id
  expect(inventorySpace).not.toBe(alice.spaceId)
  const inventory=await owner('organizations',{organizationId,ticket:made.ticket,inventory:true,space:alice.spaceId})
  expect(inventory.inventory).toEqual([])
  // Alice's personal space must never contribute rows to the selected organization.
  const connection=(spaceId:string,provider:string)=>system.connection.create({
    data:{spaceId,userId:alice.id,provider,status:'connected',connectorId:randomUUID(),displayName:'Private fixture'},
  })
  const own=await connection(inventorySpace,'G-Cal')
  const outside=await connection(alice.spaceId,'unknown-fixture')
  const summary=await owner('organizations',{organizationId,ticket:inventory.ticket,inventory:true})
  expect(summary.inventory).toEqual([{kind:'app',name:'Google Calendar',connectedMembers:1,shared:0}])
  await system.connection.update({where:{id:own.id},data:{status:'revoked'}})
  const revoked=await owner('organizations',{organizationId,ticket:summary.ticket,inventory:true})
  expect(revoked.inventory).toEqual([])
  await system.connection.deleteMany({where:{id:{in:[own.id,outside.id]}}})
  const key='allowGuests'
  const allowed=made.org.policy[key]
  expect((await act(owner,'policy',{key})).org.policy[key]).toBe(!allowed)
  expect((await act(owner,'policy',{key})).org.policy[key]).toBe(allowed)
  for(const flag of Object.keys(made.org.policy).filter(item=>item!==key)){
    const was=made.org.policy[flag]
    expect((await act(owner,'policy',{key:flag})).org.policy[flag]).toBe(!was)
    expect((await act(owner,'policy',{key:flag})).org.policy[flag]).toBe(was)
  }
  expect((await stage(owner,'policy',{key:'toString'})).error).toBe('orgAccess')
  expect((await act(owner,'rename',{name:'Orchard Review'})).org.name).toBe('Orchard Review')
  expect((await act(owner,'allow',{domain:'@EXAMPLE.TEST'})).org.domains).toEqual(['example.test'])
  expect((await stage(owner,'invite',{addresses:'no@sub.example.test'})).error).toBe('orgDomain')
  expect((await act(owner,'invite',{addresses:bob.actor.email})).notice.manual).toEqual([bob.actor.email])
  const first=await linkFor(bob.actor.email)
  expect((await other('previewOrg',{link:first})).error).toBe('orgEmail')
  const review=await invitee('previewOrg',{link:first})
  expect(review.invite.organizationName).toBe('Orchard Review')
  expect(JSON.stringify(review)).not.toContain(first.split('/').pop())
  await act(owner,'cancel',{index:0})
  expect((await invitee('joinOrg',{ticket:review.ticket})).error).toBe('orgGone')
  const many=await act(owner,'invite',{addresses:[bob.actor.email,bob.actor.email.toUpperCase(),
    cara.actor.email,alice.actor.email].join(',')})
  expect(many.notice.manual.sort()).toEqual([bob.actor.email,cara.actor.email].sort())
  expect(many.notice.failed).toEqual([alice.actor.email])
  const expired=await linkFor(cara.actor.email)
  await system.invitation.updateMany({where:{organizationId,email:cara.actor.email},data:{expiresAt:new Date(0)}})
  expect((await other('previewOrg',{link:expired})).error).toBe('orgGone')
  const link=await linkFor(bob.actor.email)
  const consent=await invitee('previewOrg',{link})
  const joined=await invitee('joinOrg',{ticket:consent.ticket})
  expect(joined.error).toBeUndefined()
  expect(joined.org.organizationId).toBe(organizationId)
  expect(joined.org.manage).toBe(false)
  expect(joined.org.members.every(m=>m.usage===undefined)).toBe(true)
  expect(joined.org.policy).toBeUndefined()
  const marker=randomUUID()
  const sample=(actorId:string)=>({organizationId,actorType:'user',actorId,action:marker,outcome:'success',metadata:{private:'redact-me'}})
  await system.auditEvent.createMany({data:[...Array.from({length:51},()=>sample(alice.id)),sample(bob.id)]})
  const activity=async actor=>{
    const page=await actor('organizations',{organizationId})
    const head=await actor('openAudit',{ticket:page.ticket})
    return actor('filterAudit',{ticket:head.ticket,filter:{action:marker}})
  }
  const individual=await activity(invitee)
  expect(individual.audit.events.map(e=>e.actor)).toEqual([bob.id])
  const all=await activity(owner)
  expect(all.audit.events.length).toBe(50)
  expect(all.audit.more).toBe(true)
  expect(JSON.stringify(all).includes('redact-me')).toBe(false)
  const more=await owner('moreAudit',{ticket:all.ticket,cursor:'ignored'})
  expect(new Set(more.audit.events.map(e=>e.id)).size).toBe(52)
  expect(more.audit.more).toBe(false)
  console.log('PASS audit organization scope: owner 50 + 2 distinct, member 1 own, metadata projection')
  expect((await stage(invitee,'policy',{key})).error).toBe('orgAccess')
  expect(requests.filter(p=>p.endsWith('/setPolicy'))).toHaveLength(14)
  expect(requests.filter(p=>p.endsWith('/integrations'))).toHaveLength(3)
  expect((await invitee('previewOrg',{link})).error).toBe('orgGone')
  expect((await stage(invitee,'invite',{addresses:cara.actor.email})).error).toBe('orgAccess')
  expect((await stage(owner,'deleteOrganization')).error).toBe('orgAccess')
  const target={userId:bob.id}
  const quota=await act(owner,'budget',{...target,amount:'5,25'})
  expect(quota.org.members.find(m=>m.userId===bob.id).usage.calls).toBe(0)
  expect(quota.org.members.find(m=>m.userId===bob.id).budget).toBe(525)
  expect((await stage(owner,'budget',{...target,amount:'-5'})).error).toBe('orgInput')
  expect((await act(owner,'role',target)).org.members.find(m=>m.userId===bob.id).role).toBe('admin')
  const pending=await stage(invitee,'invite',{addresses:cara.actor.email})
  expect(pending.review.emails).toEqual([cara.actor.email])
  expect((await act(owner,'role',target)).org.members.find(m=>m.userId===bob.id).role).toBe('member')
  expect((await invitee('applyOrg',{ticket:pending.ticket})).error).toBe('orgChanged')
  const removed=await act(owner,'remove',target)
  expect(removed.org.members.map(m=>m.userId)).toEqual([alice.id])
  expect((await invitee('organizations',{organizationId})).error).toBe('orgAccess')
  expect((await act(owner,'disallow',{domain:'example.test'})).org.domains).toEqual([])
  expect(requests.filter(p=>p.endsWith('/accept'))).toHaveLength(1)
  expect(requests.filter(p=>p.endsWith('/invitations/create'))).toHaveLength(1)
  expect(invalid).toHaveLength(0)
  for(const run of [owner,invitee,other])expect(await run('close')).toEqual({revoked:true})
  console.log('PASS organization',requests.length,'RPCs, inventory isolation and revocation, seven policy toggles and restore, create, rename, exact domain, preview, wrong user, cancel, batch, expiry, join once, budget, demotion and removal')
})
