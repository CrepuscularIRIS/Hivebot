// Only the main process binds an organization, space, site and grant set.
// Never store sign-in fields in a review ticket or pass service payloads to the UI.
import {randomUUID} from 'node:crypto'

const paths=new Set(['settings','list','create','setAgents','signIn','revokeSession','remove']
  .map(name=>'/rpc/organizations/vault/'+name))
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b)

export async function vault(state,previous,req,rpcFor,check,text){
  const {snapshot}=previous
  const {inventorySpace:space,org}=snapshot
  check(org.manage && space,'orgAccess')
  const api=rpcFor(state,{space},paths).organizations.vault
  const valid=(s,max=512)=>text(s,max) && !/[\u202a-\u202e\u2066-\u2069]/.test(s)
  function site(input){
    check(valid(input,2048) && /^https:\/\/[^/\\?#@]+(?:[/?#]|$)/i.test(input) &&
      !input.includes('\\') && URL.canParse(input),'vaultSite')
    const url=new URL(input)
    check(!url.port && !url.username && !url.password && !url.hostname.includes('*'),'vaultSite')
    return url
  }
  function ids(values){
    check(Array.isArray(values) && values.length<=100 && values.every(id=>valid(id)) &&
      new Set(values).size===values.length,'vaultChanged')
    return [...values].sort()
  }
  function login(row){
    check(valid(row?.id) && valid(row.name,100) && typeof row.hasSession==='boolean' &&
      site(row.origin).origin===row.origin,'invalid')
    return {id:row.id,name:row.name,origin:row.origin,hasSession:row.hasSession,botIds:ids(row.botIds)}
  }
  function entries(rows){
    check(Array.isArray(rows),'invalid')
    const logins=rows.map(login)
    check(new Set(logins.map(i=>i.id)).size===logins.length,'invalid')
    return logins
  }
  async function read(){
    const info=await api.settings()
    check(typeof info?.signInAvailable==='boolean' && Array.isArray(info.agents),'invalid')
    const agents=info.agents.map(a=>{
      check(valid(a?.id) && valid(a.name),'invalid')
      return {id:a.id,name:a.name}
    })
    const known=new Set(agents.map(a=>a.id))
    const logins=entries(info.logins)
    check(known.size===agents.length && logins.every(item=>item.botIds.every(id=>known.has(id))),'vaultChanged')
    return {agents,logins,signInAvailable:info.signInAvailable}
  }
  function show(data,saved=false,reuse=false){
    const ticket=reuse?previous.ticket:randomUUID()
    state.org={ticket,snapshot,vault:data}
    return {ticket,vault:{...data,organizationId:org.organizationId,organization:org.name,saved}}
  }
  const data=await read()
  if(req.op==='openVault')return show(data)
  check(previous.vault,'vaultChanged')
  if(req.op==='refreshVault'){
    check(!previous.vaultCommand,'vaultChanged')
    return show(data,false,req.poll===true && equal(previous.vault,data))
  }
  check(equal(previous.vault,data),'vaultChanged')
  const {agents,logins,signInAvailable}=data
  const byId=id=>logins.find(item=>item.id===id)
  if(req.op==='reviewVault'){
    const action=req.action
    const item=byId(req.loginId)
    check(['create','setAgents','signIn','revokeSession','remove'].includes(action),'invalid')
    check(action==='create' || item,'vaultChanged')
    const cmd={action}
    if(action==='create'){
      check(signInAvailable,'vaultDisabled')
      check(valid(req.name,100),'vaultInput')
      cmd.origin=site(req.site).origin
      cmd.name=req.name.trim()
    }else{
      cmd.loginId=item.id
      if(action==='signIn')check(signInAvailable,'vaultDisabled')
    }
    if(action==='create'||action==='setAgents'){
      cmd.botIds=ids(req.botIds)
      check(cmd.botIds.every(id=>agents.some(a=>a.id===id)),'vaultChanged')
      if(item)check(!equal(item.botIds,cmd.botIds),'vaultInput')
    }
    const ticket=randomUUID()
    state.org={ticket,snapshot,vault:data,vaultCommand:cmd}
    return {ticket,vaultReview:{...cmd,organization:org.name,organizationId:org.organizationId,
      item,agents:agents.filter(a=>cmd.botIds?.includes(a.id)||item?.botIds.includes(a.id))}}
  }
  const cmd=previous.vaultCommand
  check(req.op==='applyVault' && cmd,'vaultChanged')
  const {action,loginId}=cmd
  const item=byId(loginId)
  let result
  if(action==='signIn'){
    // Fields are supplied only at confirmation. No script, selector or arbitrary
    // browser action can be specified. The service uses its protected browser.
    const url=site(req.url)
    check(signInAvailable && url.origin===item.origin,'vaultSite')
    for(const key of ['usernameLabel','passwordLabel','submitLabel','successHeading'])
      check(valid(req[key],300),'vaultInput')
    for(const key of ['username','password'])
      check(typeof req[key]==='string' && req[key].length && req[key].length<=4096,'vaultInput')
    result=login(await api.signIn({loginId,url:url.href,username:req.username,password:req.password,
      usernameLabel:req.usernameLabel.trim(),passwordLabel:req.passwordLabel.trim(),
      submitLabel:req.submitLabel.trim(),successHeading:req.successHeading.trim()}))
    check(result.hasSession,'invalid')
  }else if(action==='create'){
    result=login(await api.create({origin:cmd.origin,name:cmd.name,botIds:cmd.botIds}))
    check(!byId(result.id) && result.origin===cmd.origin && result.name===cmd.name &&
      !result.hasSession && equal(result.botIds,cmd.botIds),'invalid')
  }else if(action==='setAgents'){
    result=login(await api.setAgents({loginId,botIds:cmd.botIds,expectedBotIds:item.botIds}))
    check(equal(result.botIds,cmd.botIds),'invalid')
  }else if(action==='revokeSession'){
    result=login(await api.revokeSession({loginId}))
    check(!result.hasSession,'invalid')
  }else{
    check(action==='remove' && (await api.remove({loginId}))?.ok===true,'invalid')
  }
  if(item && result)check(result.id===item.id && result.origin===item.origin && result.name===item.name,'invalid')
  // An uncertain write is never retried. Verify server state before displaying success.
  const fresh=entries(await api.list())
  check(result?fresh.some(row=>equal(row,result)):!fresh.some(row=>row.id===loginId),'invalid')
  const latest=await read()
  check(equal(latest.logins,fresh),'vaultChanged')
  return show(latest,true)
}
