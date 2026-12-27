// Included only inside the pinned upstream PostgreSQL test's describe() by bridge.py.
it("Hivebot round trip through the real spaces router and PostgreSQL",async()=>{
  const {EventEmitter}=await import("node:events")
  const {dispatchTeam}=await import(/* @vite-ignore */ process.env.HIVE_MODULE!)
  const trace:string[]=[]
  const mismatch:string[]=[]
  async function client(who:Person){
    const sender=new EventEmitter()
    const user={id:who.id,email:who.actor.email}
    let expectedRulesSpace:string|undefined
    const jar={
      clearStorageData:async()=>{},
      fetch:async(url:string,init:RequestInit)=>{
        const path=new URL(url).pathname
        if(path.startsWith('/api/auth/'))return Response.json({user,success:true})
        const hdr=new Headers(init.headers)
        const scope=hdr.get('x-rakazo-space-id')
        const unscoped=['/rpc/spaces/list','/rpc/spaces/invites/preview','/rpc/spaces/invites/accept'].includes(path)
        const expected=unscoped?null:path.startsWith('/rpc/spaces/')?JSON.parse(String(init.body)).json.spaceId:expectedRulesSpace
        if(scope!==expected || hdr.get('x-rakazo-expected-user-id')!==user.id)mismatch.push(path)
        trace.push(path)
        const actor={...who.actor,spaceId:scope??who.spaceId}
        const {response}=await handler.handle(new Request(url,init),{prefix:'/rpc',context:{actor}})
        return response!
      },
    }
    const {id}=await dispatchTeam(sender,{op:'prepare',origin:webOrigin},{fromPartition:()=>jar})
    const run=async(op:string,args:Record<string,unknown>={})=>{
      expectedRulesSpace=op==='spaces' && args.rules ? String(args.spaceId) : undefined
      return dispatchTeam(sender,{id,op,...args})
    }
    expect(await run('login',{email:user.email,password:'fixture'})).toEqual({email:user.email})
    return run
  }
  const alice=await person('creator'),bob=await person('invitee'),cara=await person('third')
  const spaceId=await sharedSpace(alice,'Orchard')
  const owner=await client(alice),guest=await client(bob),other=await client(cara)
  async function change(action:string,args={}){
    const initial=await owner('spaces',{spaceId})
    expect(initial.error).toBeUndefined()
    expect(initial.roster.manage).toBe(true)
    return owner('manageSpace',{action,ticket:initial.ticket,...args})
  }
  const info=await owner('spaces',{spaceId,rules:true})
  expect(info.rules).toEqual({model:null,membersCreateBots:true,toolCount:null,overrides:[]})
  const issued=await change('create')
  expect(issued.error).toBeUndefined()
  expect(issued.roster.open).toBe(1)
  const link=issued.created.url
  const preview=await guest('previewInvite',{link})
  expect(preview.preview).toMatchObject({alreadyMember:false,spaceId})
  expect(await system.spaceMember.count({where:{spaceId}})).toBe(1)
  const joined=await guest('joinSpace',{ticket:preview.ticket})
  expect(joined.error).toBeUndefined()
  expect(joined.roster.manage).toBe(false)
  expect(joined.roster.members.find(p=>p.userId===bob.id)?.guest).toBe(true)
  expect((await guest('manageSpace',{action:'create',ticket:joined.ticket})).error).toBe('spaceAccess')
  const guestRules=await guest('spaces',{spaceId,rules:true,poll:true})
  expect(guestRules.rules).toEqual(info.rules)
  // Seed through the service as a different user. Hivebot only reads these fields.
  const guestActor={...bob.actor,spaceId},ownerActor={...alice.actor,spaceId}
  const locked={model:null,membersCreateBots:false,allowedTools:[]}
  expect((await call(guestActor,'spacePolicy/save',locked)).status).toBe(403)
  expect((await call(ownerActor,'spacePolicy/save',locked)).status).toBe(200)
  expect((await call(guestActor,'spaceSettings/setOverride',{setting:'voice',enabled:true})).status).toBe(200)
  const restricted={model:null,membersCreateBots:false,toolCount:0,overrides:['voice']}
  expect((await guest('spaces',{spaceId,rules:true,poll:true})).rules).toEqual(restricted)
  expect((await owner('spaces',{spaceId,rules:true})).rules).toEqual({...restricted,overrides:[]})
  expect((await guest('spaces',{spaceId:bob.spaceId,rules:true})).rules).toEqual(info.rules)
  expect((await call(guestActor,'spaceSettings/setOverride',{setting:'voice',enabled:false})).status).toBe(200)
  expect((await guest('spaces',{spaceId,rules:true})).rules).toEqual({...restricted,overrides:[]})
  console.log('PASS guest policy edit denied, owner policy visible, voice override scoped by person and space, reset observed')
  const repeat=await guest('previewInvite',{link})
  expect(repeat.preview.alreadyMember).toBe(true)
  expect((await guest('joinSpace',{ticket:repeat.ticket})).roster.spaceId).toBe(spaceId)
  expect(trace.filter(p=>p.endsWith('/accept'))).toHaveLength(1)
  expect((await other('previewInvite',{link})).error).toBe('inviteGone')
  const before=await guest('spaces',{spaceId})
  expect((await change('remove',{userId:bob.id})).roster.members).toHaveLength(1)
  expect((await guest('manageSpace',{action:'leave',ticket:before.ticket})).error).toBe('spaceAccess')
  expect((await guest('spaces',{spaceId})).error).toBe('spaceAccess')
  expect((await guest('previewInvite',{link})).error).toBe('inviteGone')
  const another=await change('create')
  const consent=await other('previewInvite',{link:another.created.url})
  expect((await change('cancel')).roster.open).toBe(0)
  expect((await other('joinSpace',{ticket:consent.ticket})).error).toBe('inviteGone')
  const expired=await change('create')
  await system.spaceInvite.updateMany({where:{spaceId,acceptedAt:null},data:{expiresAt:new Date(0)}})
  expect((await other('previewInvite',{link:expired.created.url})).error).toBe('inviteGone')
  const last=await change('create')
  const invite=await other('previewInvite',{link:last.created.url})
  const member=await other('joinSpace',{ticket:invite.ticket})
  const left=await other('manageSpace',{ticket:member.ticket,action:'leave'})
  expect(left.roster.spaceId).toBe(cara.spaceId)
  expect((await change('enroll',{enabled:true})).roster.enroll).toBe(true)
  expect((await change('enroll',{enabled:false})).roster.enroll).toBe(false)
  const dan=await person('organization-member')
  await system.member.create({data:{id:randomUUID(),organizationId:alice.organizationId,
    userId:dan.id,role:'member',createdAt:new Date()}})
  const added=await change('add',{userId:dan.id})
  expect(added.roster.members.some(p=>p.userId===dan.id && !p.guest)).toBe(true)
  expect((await change('remove',{userId:dan.id})).roster.members).toHaveLength(1)
  expect(mismatch).toHaveLength(0)
  for(const run of [owner,guest,other])expect(await run('close')).toEqual({revoked:true})
  console.log('PASS Hivebot + upstream RPC + PostgreSQL',trace.length,'requests, 4 users, 0 header mismatches')
})
