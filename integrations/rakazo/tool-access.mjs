// Store restricted grants separately from native full attachments. Older
// desktops see an unattached server on downgrade.
import {checkCard,dismissAccess} from './tool-approval.mjs'
import {randomUUID} from 'node:crypto'

const fail=()=>{throw Object.assign(Error('Refresh the server and check access.'),{code:'bot/refused'})}
const probes=new WeakMap()
const probing=new WeakSet()
export const limited=(item,id)=>Object.hasOwn(item?.hiveLimits??{},id)
export function activeNames(bot,library){
  if(!bot)return []
  const extra=Object.values(library).filter(item=>item.kind==='mcp'&&limited(item,bot.id)).map(item=>item.name)
  return [...(bot.capabilities??[]),...extra]
}

// Restrict by exact DS names. A normalized/truncated name could alias a
// different raw tool, so it cannot be selected as an individual grant.
export function grantable(name,raw){
  return typeof raw==='string'&&/^[A-Za-z0-9_-]+$/.test(name)&&/^[A-Za-z0-9_-]+$/.test(raw)&&!/_([a-f0-9]{12})$/.test(raw)&&('mcp__'+name+'__'+raw).length<=64
}
export function registerTool(item,botId,definition,current,register){
  const allowed=server=>{
    if(!server||server.kind!=='mcp')return false
    if(!limited(server,botId))return !limited(item,botId)
    const names=server.hiveLimits[botId]
    return Array.isArray(names)&&names.some(raw=>grantable(server.name,raw)&&definition.name==='mcp__'+server.name+'__'+raw)
  }
  if(!allowed(item)||!allowed(current()))return ()=>{}
  const execute=definition.execute
  return register({...definition,execute(...args){
    // Recheck immediately before delivery even if an old registration outlives a revoke.
    if(!allowed(current()))fail()
    return execute.apply(definition,args)
  }})
}

export function accessMode(bot,item){
  return limited(item,bot.id)?'selected':bot.capabilities?.includes(item.name)?'always':
    bot.packs?.includes(item.name)?'catalog':'off'
}

export async function manage(rt,request,context){
  const {op,name,botId,revision}=request??{}
  const {items,configure,host,save}=context
  if(!['probe','select','dismiss'].includes(op)||typeof name!=='string'||typeof botId!=='string'||
    !Object.hasOwn(items,name)||!Object.hasOwn(rt.state.bots,botId))fail()
  const item=items[name],bot=rt.botOf(botId)
  const lease=rt.teamWriteLease()
  const check=()=>{
    rt.assertTeamWriteLease(lease)
    if(rt.readOnly()!=null||!bot||rt.botOf(botId)!==bot||bot.hiveArchive||items[name]!==item||
       item.kind!=='mcp'||item.updatedAt!==revision||accessMode(bot,item)!==request.mode)fail()
    if(request.card||op==='dismiss')checkCard(rt,item,bot,request)
    rt.checkAwake(botId)
  }
  check()
  if(op==='dismiss'){
    await dismissAccess(rt,items,item,bot,request,context.commit,check)
    return {ok:true}
  }
  const old=item.hiveLimits?.[botId]??[]
  if(op==='select'){
    const names=request.tools
    if(!Array.isArray(names)||(request.card&&!names.length)||names.length>500||names.length!==new Set(names).size)fail()
    const found=probes.get(item)?.get(botId)
    if(names.length&&(!item.approved||Object.values(items).some(p=>p.kind==='pack'&&p.items?.includes(name))))fail()
    for(const raw of names){
      if(typeof raw!=='string'||!grantable(name,raw))fail()
      if(!old.includes(raw)&&(!found||found.token!==request.token||found.until<Date.now()||!found.names.has(raw)))fail()
    }
    await save(item,bot,names,check)
    probes.delete(item)
    return {ok:true}
  }
  if(!item.approved)return {ok:false,stage:'approval'}
  if(probing.has(item))return {ok:false,stage:'busy'}
  probes.get(item)?.delete(botId)
  probing.add(item)
  try{
    const client=await host()
    check()
    const input=await configure(item,bot)
    check()
    if(input.transport==='streamable-http'){
      const url=new URL(input.url)
      if(url.username||url.password||url.hash||
        !(url.protocol==='https:'||url.protocol==='http:'&&['127.0.0.1','[::1]','localhost'].includes(url.hostname)))
        return {ok:false,stage:'address'}
    }
    const config=client.validate(input,['capabilities',name])
    const result=await client.probe(config,{timeoutMs:10000,maxPages:16,maxToolNames:512})
    check()
    if(!result.closeConfirmed||result.cleanupError)return {ok:false,stage:'close'}
    if(!result.ok)return {ok:false,stage:result.stage==='list'?'list':'connect'}
    // Server names, versions and error messages may echo request headers.
    const secrets=Object.values(input.headers??input.env??{}).flatMap(v=>[v,v.replace(/^Bearer +/i,'')]).filter(Boolean)
    if(input.url){
      const url=new URL(input.url)
      secrets.push(...[...url.searchParams.values()].filter(Boolean))
    }
    const safe=text=>typeof text==='string'&&text.length<=200&&!/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/.test(text)&&
      !secrets.some(s=>text.includes(s))&&(rt.redactSecrets?.(text)??text)===text
    const names=[...new Set(result.toolNames.filter(safe))]
    const token=randomUUID()
    if(!probes.has(item))probes.set(item,new Map())
    probes.get(item).set(botId,{token,until:Date.now()+600000,names:new Set(names)})
    return {ok:true,token,ms:result.durationMs,truncated:result.truncated||names.length!==result.toolNames.length,
      tools:names.map(raw=>({name:raw,selectable:grantable(name,raw)}))}
  }catch{
    check()
    return {ok:false,stage:'config'}
  }finally{probing.delete(item)}
}
