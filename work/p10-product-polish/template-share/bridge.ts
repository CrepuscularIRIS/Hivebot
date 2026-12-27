  async function seedTemplate(label: string) {
    const cookie=await signup(app,`orchard-${label}-${stamp}@rakazo.test`)
    const owner=await ownerOf(cookie)
    const skill=buildSkillMd({name:'Weekly digest',description:'Prepare an update',body:'Lead with decisions.'})
    await rpc(app,cookie,'agentSkills/create',{content:skill})
    await rpc(app,cookie,'agentSkills/create',{content:buildSkillMd({name:'Private notes',description:'Mine',body:'Excluded private skill.'})})
    const bot=await rpc<Bot>(app,cookie,'bots/create',{name:'Orchard editor',description:'Weekly updates',instructions:'Write calm digests.'})
    await db.routine.createMany({data:[
      {...owner,botId:bot.id,name:'Friday digest',prompt:'Use @Weekly digest.',crons:['0 16 * * 5']},
      {...owner,botId:bot.id,name:'Not recurring',prompt:'Excluded one shot.',crons:['@once']},
    ]})
    return {cookie,owner,bot}
  }

  it('Hivebot checks the server draft, revisions, decisions and copies across accounts',async()=>{
    const {EventEmitter}=await import('node:events')
    const {dispatchTeam}=await import(process.env.HIVE_MODULE!)
    const origin='http://127.0.0.1:5173'
    const {cookie,owner,bot}=await seedTemplate('bridge')
    const admin=await adminCookie()
    const reader=await signup(app,`reader-${stamp}@rakazo.test`)
    const writes:string[]=[]
    async function client(sessionCookie:string){
      const who=await ownerOf(sessionCookie)
      const sender=new EventEmitter()
      const transport={
        async clearStorageData(){},
        async fetch(url:string,options:RequestInit){
          const path=new URL(url).pathname
          if(path.startsWith('/api/auth/'))return Response.json({user:{id:who.userId,email:'fixture@example.test'}})
          const headers=new Headers(options.headers)
          expect(headers.get('x-rakazo-expected-user-id')).toBe(who.userId)
          expect(headers.get('x-rakazo-space-id')).toBe(path==='/rpc/spaces/list'?null:who.spaceId)
          headers.set('cookie',sessionCookie)
          if(/\/(shareTemplate|reviewTemplateShare|createFromTemplate|unshareTemplate)$/.test(path))writes.push(path)
          const res=await app.request(path,{method:'POST',body:options.body,headers})
          return res
        }
      }
      const {id}=await dispatchTeam(sender,{op:'prepare',origin},{fromPartition:()=>transport})
      await dispatchTeam(sender,{id,op:'login',email:'fixture@example.test',password:'unused'})
      let current:any
      const run=async(mode:string,fields={})=>{
        current=await dispatchTeam(sender,{id,op:'templates',mode,ticket:current?.ticket,...fields})
        if(current.error)throw Error('Template '+mode+' '+current.error)
        return current.library
      }
      return {run,open:async(tab:string)=>{
        const {items}=await run('open',{tab})
        const item=items.find((i:any)=>i.name==='Orchard editor')
        expect(item).toBeTruthy()
        return run('detail',{token:item.token})
      }}
    }
    const source=await client(cookie),reviewer=await client(admin),recipient=await client(reader)
    const detail=(await source.open('mine')).detail
    expect(detail.content?.skills.map((s:any)=>s.name)).toEqual(['Weekly digest'])
    expect(detail.content?.routines.map((r:any)=>r.name)).toEqual(['Friday digest'])
    expect(JSON.stringify(detail)).not.toContain('Excluded')
    await source.run('review',{action:'publish',summary:'Weekly summary'})
    await db.bot.update({where:{id:bot.id},data:{instructions:'New digest instructions.'}})
    await expect(source.run('apply')).rejects.toThrow('tplChanged')
    expect(writes).toHaveLength(0)
    await source.open('mine')
    await source.run('review',{action:'publish',summary:'Weekly summary'})
    await source.run('apply')
    expect((await recipient.run('open',{tab:'catalog'})).items.some((i:any)=>i.community)).toBe(false)
    await expect(recipient.run('open',{tab:'pending'})).rejects.toThrow('tplAccess')
    await reviewer.open('pending')
    await reviewer.run('review',{action:'reject',reason:'Please revise.'})
    await reviewer.run('apply')
    expect((await source.open('mine')).detail.reason).toBe('Please revise.')
    await source.run('review',{action:'publish',summary:'Updated weekly summary'})
    await source.run('apply')
    await reviewer.open('pending')
    await reviewer.run('review',{action:'approve'})
    await reviewer.run('apply')
    await recipient.open('catalog')
    await recipient.run('review',{action:'install',name:'Orchard copy'})
    await recipient.run('apply')
    expect((await recipient.open('catalog')).detail.used).toBe(true)
    await expect(recipient.run('review',{action:'install',name:'Duplicate'})).rejects.toThrow('tplAccess')
    await source.open('catalog')
    await source.run('review',{action:'install',name:'Stale copy'})
    const other=await client(cookie)
    await other.open('mine')
    await other.run('review',{action:'withdraw'})
    await other.run('apply')
    await expect(source.run('apply')).rejects.toThrow('tplChanged')
    const person=await ownerOf(reader)
    const copy=await db.bot.findFirstOrThrow({where:{...person,name:'Orchard copy'}})
    expect((await db.routine.findMany({where:{botId:copy.id}})).map(r=>r.active)).toEqual([false])
    expect(await db.botTemplateShare.count({where:{botId:bot.id}})).toBe(0)
    expect(writes).toHaveLength(6)
    await source.open('mine')
    await source.run('review',{action:'publish',summary:'Revised overview'})
    await source.run('apply')
    await reviewer.open('pending')
    await reviewer.run('review',{action:'approve'})
    await reviewer.run('apply')
    await reviewer.open('approved')
    await reviewer.run('review',{action:'reject',reason:'Remove listing.'})
    await reviewer.run('apply')
    expect((await source.open('mine')).detail.reason).toBe('Remove listing.')
    expect((await recipient.run('open',{tab:'catalog'})).items.some((i:any)=>i.community)).toBe(false)
    await rpc(app,cookie,'bots/archive',{botId:bot.id})
    const archived=(await source.open('archived')).detail
    expect(archived.canWithdraw).toBe(true)
    expect(archived.content).toBeUndefined()
    await source.run('review',{action:'withdraw'})
    await source.run('apply')
    expect(await db.botTemplateShare.count({where:{botId:bot.id}})).toBe(0)
    expect(writes).toHaveLength(10)
    console.log('PASS approved listing taken down with reason, archived owner can withdraw history')
    console.log('PASS draft binding, personal skill only, non-admin denied, reject, resubmit, approve, single paused copy, withdrawal blocks old preview')
  })
