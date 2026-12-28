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
if(!fixture || !/^postgresql:\/\/rakazo_app@localhost:55441\/mail26\?host=\/tmp\/hive-mail\.\w+$/.test(process.env.DATABASE_URL??""))throw Error("Disposable entry service required")
const password=fresh()
it('Hivebot reads and labels Bot mail and replies into the local emulator',async()=>{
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
          '/rpc/mail/mailboxes','/rpc/mail/threads','/rpc/mail/thread','/rpc/mail/send',
          '/rpc/mail/setThreadState','/rpc/mail/labels/list','/rpc/mail/labels/create',
          '/rpc/mail/labels/delete','/rpc/mail/labels/setOnThread'].includes(path))){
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
  const dataDir=await mkdtemp(join(tmpdir(),'hive-mail-'))
  const handles=await createApp({databaseUrl:process.env.DATABASE_URL!,dataDir,
    emailEmulator:true,apiHost:'127.0.0.1',deploymentLabs:['mail'],
    inboundEmail:{domain:'bots.rakazo.test',secret:fresh()},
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
        join(process.env.HIVE_OUT!,stage),'team-mail',config],{stdio:'inherit',timeout:145000})
      expect((await once(child,'exit'))[0]).toBe(0)
    }finally{await unlink(config)}
  }
  try{
    expect((await post('sign-up/email',{email:address,name:'Orchard',password})).status).toBe(200)
    const user=await db.user.update({where:{email:address},data:{emailVerified:true}})
    const owner=await db.member.findFirstOrThrow({where:{userId:user.id,role:'owner'}})
    const space=await db.space.findFirstOrThrow({where:{organizationId:owner.organizationId}})
    const bot=await db.bot.create({data:{spaceId:space.id,userId:user.id,name:'Orchard',color:'blue'}})
    await db.thread.create({data:{botId:bot.id,spaceId:space.id,userId:user.id}})
    await db.botEmailAddress.create({data:{botId:bot.id,name:'orchard'}})
    const message=await db.botEmailMessage.create({data:{spaceId:space.id,botId:bot.id,key:fresh(),
      messageId:'<delivery@orchard.test>',fromAddress:'peer@orchard.test',fromName:'Peer',verified:true,
      to:['orchard@bots.rakazo.test'],cc:[],subject:'Delivery checklist',text:'Confirm folder selection'}})
    if(process.env.HIVE_API_ONLY==='1'){
      const session=await post('sign-in/email',{email:address,password})
      expect(session.status).toBe(200)
      const cookie=session.headers.getSetCookie().map(h=>h.split(';')[0]).join('; ')
      for(const inbox of [false,true]){
        const nav=await app.request(origin+'/rpc/spaces/list',{method:'POST',headers:{origin,cookie,
          'content-type':'application/json','x-rakazo-expected-user-id':user.id},
          body:JSON.stringify({json:{inbox}})})
        expect(nav.status).toBe(200)
      }
      const rpc=async(path:string,json?:unknown,status=200)=>{
        const response=await app.request(origin+'/rpc/mail/'+path,{method:'POST',headers:{origin,cookie,
          'content-type':'application/json','x-rakazo-expected-user-id':user.id,'x-rakazo-space-id':space.id},
          body:JSON.stringify({json})})
        console.log('Internal test transport',path,response.status)
        expect(response.status).toBe(status)
        return (await response.json() as {json:any}).json
      }
      const [box]=await rpc('mailboxes')
      expect(box.id===bot.id).toBe(true)
      const data={mailboxId:box.id}
      const {threads}=await rpc('threads',{...data,folder:'inbox'})
      expect(threads.length).toBe(1)
      const thread={...data,threadId:threads[0].id}
      expect((await rpc('thread',thread)).messages[0].threadId===message.id).toBe(true)
      await rpc('setThreadState',{...thread,read:true,throughMessageId:message.id})
      const item=await rpc('labels/create',{...data,name:'Review'})
      await rpc('labels/list',data)
      await rpc('labels/setOnThread',{...thread,labelIds:[item.id]})
      await rpc('labels/delete',{...data,labelId:item.id})
      const reply={...data,to:['peer@orchard.test'],cc:[],subject:'Re: Delivery checklist',text:'Internal test',inReplyToMessageId:message.id}
      expect(user.botEmailRepliesEnabled).toBe(false)
      await rpc('send',reply,400)
      expect(await db.botEmailMessage.count({where:{sent:true}})).toBe(0)
      // Explicit opt-in for the disposable test account only. No production grants.
      await db.user.update({where:{id:user.id},data:{botEmailRepliesEnabled:true}})
      await rpc('send',reply)
      expect(unexpected).toEqual([])
      console.log('PASS all nine upstream mail RPCs under the application database role with the local emulator')
      return
    }
    await db.user.update({where:{id:user.id},data:{botEmailRepliesEnabled:true}})
    await desktop('owner',address)
    expect(log.filter(s=>s.startsWith('/rpc/mail/send'))).toEqual(['/rpc/mail/send 200'])
    expect(log.filter(s=>s.startsWith('/rpc/mail/setThreadState'))).toEqual(['/rpc/mail/setThreadState 200'])
    expect((await db.botEmailMessage.findUniqueOrThrow({where:{id:message.id}})).readAt).not.toBeNull()
    const sent=await db.botEmailMessage.findMany({where:{botId:bot.id,sent:true}})
    expect(sent).toHaveLength(1)
    expect(sent[0].to).toEqual(['peer@orchard.test'])
    expect(sent[0].text).toBe('Selected team folder')
    expect(sent[0].threadId).toBe(message.id)
    expect((await db.emailLabel.findMany({where:{botId:bot.id}})).map(row=>row.name)).toEqual(['Delivery'])
    expect(await db.botEmailMessageLabel.count({where:{messageId:message.id}})).toBe(1)
    expect(unexpected).toEqual([])
    expect(provider.byokCheckouts.size).toBe(0)
    console.log('PASS private actor, one read receipt, one label and one reply into emulator, no external requests')
  }finally{
    server.close()
    server.closeAllConnections()
    await handles.stop()
    globalThis.fetch=previous
    await rm(dataDir,{recursive:true,force:true})
  }
})
