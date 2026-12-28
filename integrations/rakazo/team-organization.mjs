// Scoped routes use the space from fresh organization membership. Links and review tickets
// are bound to this window's authenticated session, not stored in the profile.
import {randomUUID} from 'node:crypto'

const routes=new Set([
  'list','create','rename','remove','setPolicy','integrations','members/list','members/setRole','members/remove',
  'members/setBudget','members/addAllowedDomain','members/removeAllowedDomain',
  'invitations/create','invitations/createMany','invitations/preview',
  'invitations/accept','invitations/cancel',
].map(name=>'/rpc/organizations/'+name))

const policyKeys=['allowGuests','allowPersonalMcp','allowCustomApis','allowPersonalPlugins',
  'allowPersonalModels','allowNeverAsk','allowPermanentApprovals']
const count=value=>Number.isSafeInteger(value) && value>=0
const roles=['owner','admin','member']
const budgetOK=value=>value===null || Number.isSafeInteger(value) && value>=0 && value<=2147483647
const validDomain=value=>typeof value==='string' && value.length<=200 && value.includes('.') &&
  value.split('.').every(part=>/^[a-z0-9][a-z0-9-]{0,62}$/.test(part) && !part.endsWith('-'))
const same=(left,right)=>JSON.stringify(left)===JSON.stringify(right)

export async function organization(state,req,rpcFor,check,text,downloadAudit){
  const previous=state.org
  state.org=null
  const api=rpcFor(state,{space:null},routes).organizations
  function linkId(link){
    const prefix=state.origin+'/join/'
    check(text(link,2300) && link.startsWith(prefix) &&
      /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(link.slice(prefix.length)),'orgLink')
    return link.slice(prefix.length)
  }
  async function preview(invitationId){
    const info=await api.invitations.preview({invitationId})
    check(text(info?.organizationName) && text(info.inviterName),'invalid')
    return {organizationName:info.organizationName,inviterName:info.inviterName}
  }
  async function load(id,joinedSpace){
    const list=await api.list()
    check(Array.isArray(list?.organizations) && text(list.activeOrganizationId),'invalid')
    const ids=new Set()
    const choices=list.organizations.map(o=>{
      check(text(o?.id) && !ids.has(o.id) && text(o.name) && roles.includes(o.role) &&
        o.canManage===(o.role==='owner') && Array.isArray(o.spaceIds),'invalid')
      ids.add(o.id)
      return {value:o.id,label:o.name}
    })
    const counts=new Map()
    for(const c of choices)counts.set(c.label,(counts.get(c.label)??0)+1)
    for(const c of choices)if(counts.get(c.label)>1)c.label+=' · '+c.value
    const selected=joinedSpace ? list.organizations.find(o=>o.spaceIds.includes(joinedSpace))
      : list.organizations.find(o=>o.id===(id??list.activeOrganizationId))
    check(selected,'orgAccess')
    const {id:organizationId,name,role}=selected
    const row=await api.members.list({organizationId})
    check(Array.isArray(row?.members) && Array.isArray(row.allowedDomains) &&
      Array.isArray(row.invitations) && row.canManage===(role!=='member'),'orgAccess')
    const manage=row.canManage
    const seen=new Set()
    const usage=new Map()
    const members=row.members.map(p=>{
      check(text(p?.userId) && !seen.has(p.userId) && text(p.email,320) && typeof p.name==='string' &&
        roles.includes(p.role) && typeof p.manageable==='boolean' && typeof p.roleChangeable==='boolean','invalid')
      seen.add(p.userId)
      const self=p.userId===state.user
      const editable=manage && !self && p.role!=='owner' && p.manageable
      const person={userId:p.userId,name:p.name,email:p.email,role:p.role,guest:p.guest===true,
        self,editable,changeRole:editable && !p.guest && p.roleChangeable}
      if(manage && !p.guest && p.monthlyUsage){
        const {budgetCents,editable:canEdit}=p.monthlyUsage
        check(budgetOK(budgetCents) && typeof canEdit==='boolean','invalid')
        const stats=p.monthlyUsage
        const counters=['calls','tokens','missingTokens','unpriced']
        const costs=['measuredUsd','estimatedUsd','settledUsd','reservedUsd']
        // Older servers can omit usage. Never convert partial totals to zero.
        if(counters.every(k=>count(stats[k])) && costs.every(k=>Number.isFinite(stats[k]) && stats[k]>=0))
          usage.set(p.userId,Object.fromEntries([...counters,...costs].map(k=>[k,stats[k]])))
        person.budget=budgetCents
        person.editBudget=canEdit && (role==='owner' || editable)
      }
      return person
    })
    check(members.some(m=>m.self && !m.guest && m.role===role),'orgAccess')
    const domains=row.allowedDomains
    check(domains.every(validDomain) && new Set(domains).size===domains.length,'invalid')
    const pending=manage ? row.invitations.map(i=>{
      check(text(i?.email,320) && text(i.expiresAt) && Number.isFinite(Date.parse(i.expiresAt)) &&
        text(i.id) && linkId(i.url)===i.id,'invalid')
      return {id:i.id,email:i.email,expiresAt:i.expiresAt}
    }) : []
    check(new Set(pending.map(i=>i.id)).size===pending.length,'invalid')
    const otherOwner=list.organizations.some(o=>o.id!==organizationId && o.role==='owner')
    const deleteBlock=role!=='owner'?'owner':!otherOwner?'last':
      members.some(m=>!m.self && !m.guest)?'members':null
    const org={organizationId,name,role,manage,members,domains,deleteBlock}
    if(manage && selected.policy){
      check(policyKeys.every(k=>typeof selected.policy[k]==='boolean'),'invalid')
      org.policy=Object.fromEntries(policyKeys.map(k=>[k,selected.policy[k]]))
    }
    // Monthly consumption can change while a dialog is open. Compare permissions,
    // limits, recipients and domains, never counters that change on every call.
    const space=selected.defaultSpaceId
    const active=text(space) && selected.spaceIds.includes(space) && Array.isArray(selected.pausedSpaceIds??[]) &&
      !selected.pausedSpaceIds?.includes(space)
    const snapshot={org,pending,auditSpace:active?space:null,spaces:[...selected.spaceIds].sort(),inventorySpace:manage && active?space:null}
    const ticket=same(snapshot,previous?.snapshot)?previous.ticket:randomUUID()
    const invitations=pending.map(({email,expiresAt},index)=>({email,expiresAt,index}))
    const displayed=members.map(person=>usage.has(person.userId)
      ? {...person,usage:usage.get(person.userId)} : person)
    return {snapshot,ticket,view:{org:{...org,members:displayed,invitations},choices,ticket}}
  }
  function show(result,notice){
    state.org={snapshot:result.snapshot,ticket:result.ticket}
    return {...result.view,notice}
  }
  if(req.op==='organizations'){
    const result=await load(req.organizationId)
    if(!req.inventory)return show(result)
    const space=result.snapshot.inventorySpace
    check(space && result.ticket===req.ticket,'orgChanged')
    const items=await rpcFor(state,{space},routes).organizations.integrations()
    check(Array.isArray(items),'invalid')
    const inventory=items.map(({kind,name,connectedMembers,shared})=>{
      check(['mcp','app'].includes(kind) && (name===null || text(name)) &&
        count(connectedMembers) && count(shared),'invalid')
      return {kind,name,connectedMembers,shared}
    })
    return {...show(result),inventory}
  }
  if(req.op==='previewOrg'){
    const invitationId=linkId(req.link)
    const invite=await preview(invitationId)
    const ticket=randomUUID()
    state.org={invite,invitationId,ticket}
    return {invite,ticket}
  }
  check(previous && previous.ticket===req.ticket,'orgChanged')
  if(req.op==='joinOrg'){
    const {invitationId,invite}=previous
    check(invite && same(invite,await preview(invitationId)),'orgChanged')
    const joined=await api.invitations.accept({invitationId})
    check(text(joined?.spaceId),'invalid')
    return show(await load(null,joined.spaceId),{joined:true})
  }
  check(previous.snapshot,'orgChanged')
  const {org,pending}=previous.snapshot
  const {organizationId}=org
  const current=await load(organizationId)
  check(current.ticket===previous.ticket,'orgChanged')
  if(['openAudit','moreAudit','filterAudit','exportAudit'].includes(req.op)){
    const {audit}=await import('./team-audit.mjs')
    return audit(state,previous,req,rpcFor,check,text,load,downloadAudit)
  }
  check(!previous.audit,'orgChanged')
  if(['openVault','refreshVault','reviewVault','applyVault'].includes(req.op)){
    const {vault}=await import('./team-vault.mjs')
    return vault(state,previous,req,rpcFor,check,text)
  }
  check(!previous.vault,'orgChanged')
  if(req.op==='orgLink'){
    check(org.manage && Number.isSafeInteger(req.index) && pending[req.index],'orgAccess')
    return {...show(current),link:{index:req.index,url:state.origin+'/join/'+pending[req.index].id}}
  }
  if(req.op==='reviewOrg'){
    // Preserve the draft only for local input errors after a successful recheck.
    state.org=previous
    const action=req.action
    const command={action,organizationId}
    const review={action,name:current.view.choices.find(c=>c.value===organizationId).label}
    check(org.manage || action==='create','orgAccess')
    switch(action){
      case 'deleteOrganization':
        check(org.deleteBlock===null,'orgAccess')
        review.confirm=command.confirm=org.name
        review.guests=org.members.filter(m=>m.guest).length
        break
      case 'policy':
        check(policyKeys.includes(req.key) && typeof org.policy?.[req.key]==='boolean','orgAccess')
        command.key=review.key=req.key
        command.allowed=review.allowed=!org.policy[req.key]
        break
      case 'create':
      case 'rename':
        check(action==='create' || org.role==='owner','orgAccess')
        check(text(req.name,60) && (action==='create'||req.name.trim()!==org.name),'orgInput')
        command.name=review.next=req.name.trim()
        break
      case 'invite': {
        check(typeof req.addresses==='string' && req.addresses.length<=14000,'orgInput')
        const emails=[...new Set(req.addresses.toLowerCase().split(/[\s,;，；]+/).filter(Boolean))]
        check(emails.length && emails.length<=50 && emails.every(email=>{
          const [local,domain,...rest]=email.split('@')
          return !rest.length && email.length<=254 && /^[a-z0-9_+'%.\-]+$/.test(local) &&
            !local.startsWith('.') && !local.endsWith('.') && !local.includes('..') && validDomain(domain)
        }),'orgInput')
        check(!org.domains.length || emails.every(e=>org.domains.includes(e.split('@')[1])),'orgDomain')
        review.renew=emails.filter(e=>pending.some(i=>i.email.toLowerCase()===e))
        command.emails=review.emails=emails
        break
      }
      case 'cancel':
        check(Number.isSafeInteger(req.index) && pending[req.index],'orgChanged')
        command.invitationId=pending[req.index].id
        review.email=pending[req.index].email
        break
      case 'allow':
      case 'disallow': {
        check(text(req.domain,300),'orgInput')
        const domain=req.domain.trim().toLowerCase().replace(/^@/,'')
        check(validDomain(domain) && (action==='allow' ? !org.domains.includes(domain) && org.domains.length<20
          : org.domains.includes(domain)),'orgInput')
        command.domain=review.domain=domain
        review.unrestricted=action==='disallow' && org.domains.length===1
        break
      }
      case 'remove':
      case 'role':
      case 'budget': {
        const target=org.members.find(m=>m.userId===req.userId)
        check(target && (action==='budget'?target.editBudget:target.editable),'orgAccess')
        command.userId=target.userId
        review.email=target.email
        if(action==='role'){
          check(target.changeRole,'orgAccess')
          command.role=review.next=target.role==='admin'?'member':'admin'
        }
        if(action==='budget'){
          check(typeof req.amount==='string' && req.amount.length<=20,'orgInput')
          const value=req.amount.trim().replace(',','.')
          check(!value || /^\d+(\.\d{1,2})?$/.test(value),'orgInput')
          const cents=value ? Math.round(Number(value)*100) : null
          check(budgetOK(cents) && cents!==target.budget,'orgInput')
          command.budgetCents=review.cents=cents
          review.before=target.budget
        }
        break
      }
      default:check(false,'orgInput')
    }
    const ticket=randomUUID()
    state.org={...previous,ticket,command}
    return {review,ticket,organizationId}
  }
  check(req.op==='applyOrg' && previous.command,'orgChanged')
  // The renderer can confirm only the exact command that was reviewed.
  const cmd=previous.command
  const member={organizationId,userId:cmd.userId}
  let ack,notice
  switch(cmd.action){
    case 'deleteOrganization': {
      check(org.deleteBlock===null && org.role==='owner' && req.confirm===cmd.confirm &&
        req.organizationId===organizationId,'orgChanged')
      const result=await api.remove({organizationId})
      check(result?.ok===true && text(result.activeSpaceId),'invalid')
      const after=await load(null,result.activeSpaceId)
      check(!after.view.choices.some(c=>c.value===organizationId),'invalid')
      return show(after,{deleted:true})
    }
    case 'create': {
      const created=await api.create({name:cmd.name})
      check(text(created?.id) && created.name===cmd.name,'invalid')
      return show(await load(created.id),{saved:true})
    }
    case 'rename': {
      const renamed=await api.rename({organizationId,name:cmd.name})
      check(renamed?.id===organizationId && renamed.name===cmd.name,'invalid')
      break
    }
    case 'invite': {
      const {emails}=cmd
      let failed,manual
      if(emails.length===1){
        const result=await api.invitations.create({organizationId,email:emails[0]})
        check(typeof result?.emailed==='boolean' && linkId(result.url),'invalid')
        failed=[]
        manual=result.emailed ? [] : emails
      }else{
        const batch=await api.invitations.createMany({organizationId,emails})
        check(Array.isArray(batch?.manual) && Array.isArray(batch.failed),'invalid')
        failed=batch.failed
        manual=batch.manual.map(entry=>{linkId(entry.url);return entry.email})
        const others=[...failed,...manual]
        check(new Set(others).size===others.length && others.every(e=>emails.includes(e)),'invalid')
      }
      notice={failed,manual,sent:emails.length-failed.length-manual.length}
      break
    }
    case 'cancel':
      ack=await api.invitations.cancel({organizationId,invitationId:cmd.invitationId})
      break
    case 'policy': {
      ack=await api.setPolicy({organizationId,key:cmd.key,allowed:cmd.allowed})
      check(ack?.ok===true,'invalid')
      const updated=await load(organizationId)
      check(updated.snapshot.org.policy?.[cmd.key]===cmd.allowed,'invalid')
      return show(updated,{saved:true})
    }
    case 'role':ack=await api.members.setRole({...member,role:cmd.role});break
    case 'budget':ack=await api.members.setBudget({...member,budgetCents:cmd.budgetCents});break
    case 'remove':ack=await api.members.remove(member);break
    case 'allow':
    case 'disallow': {
      const input={organizationId,domain:cmd.domain}
      const domains=cmd.action==='allow'?await api.members.addAllowedDomain(input):await api.members.removeAllowedDomain(input)
      check(Array.isArray(domains?.allowedDomains) && domains.allowedDomains.includes(cmd.domain)===(cmd.action==='allow'),'invalid')
      break
    }
    default:check(false,'orgInput')
  }
  if(['cancel','role','budget','remove'].includes(cmd.action))check(ack?.ok===true,'invalid')
  return show(await load(organizationId),notice??{saved:true})
}
