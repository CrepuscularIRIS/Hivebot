// Main process only. A card token is scoped to one window, login, space,
// conversation and exact snapshot. The renderer cannot supply RPC paths or headers.
import { randomUUID } from 'node:crypto'
import * as teamKit from '../node_modules/ds-bot/src/host/upstream/page-kit/team-kit.mjs'
const {
  RPCLink, createORPCClient, withSpaceHeaders, externalConversationAsksPath,
  PAGE_WEB_APP_SPACE_PARAM, isQuestionAskBlock, isSecretAskBlock,
  askSelection, AGENT_IMPORT_ASK_ACTION_ID,
}=teamKit

const sessions = new WeakMap()
const text = (s,n=512) => typeof s === 'string' && s.trim().length > 0 && s.length <= n && !/[\x00-\x1f\x7f]/.test(s)
class Issue extends Error {}
function requireThat(value,code) { if (!value) throw new Issue(code) }

export function serverOrigin(value) {
  requireThat(text(value,2048) && !/[\\?#@]/.test(value), 'server')
  let url
  try { url = new URL(value.trim()) } catch { throw new Issue('server') }
  const local = url.protocol === 'http:' && ['127.0.0.1','[::1]','localhost'].includes(url.hostname)
  requireThat((url.protocol === 'https:' || local) && url.pathname === '/' &&
    !url.username && !url.password && /^https?:\/\/[^/]+\/?$/i.test(value.trim()),'server')
  return url.origin
}

export function conversationTarget(origin,link) {
  requireThat(text(link,4096) && !link.includes('\\'),'link')
  let url, conversation
  try {
    url = new URL(link.trim())
    conversation = decodeURIComponent(url.pathname.slice('/app/c/'.length))
  } catch { throw new Issue('link') }
  const space = url.searchParams.get(PAGE_WEB_APP_SPACE_PARAM)
  requireThat(url.origin === origin && !url.username && !url.password && !url.hash &&
    url.pathname.startsWith('/app/c/') && !conversation.includes('/') &&
    text(space) && text(conversation) && url.searchParams.size === 1,'link')
  return { space, conversation, path:externalConversationAsksPath(conversation,space) }
}

// Do not turn a protected login, purchase, draft or policy edit into a text input.
const questionFields = new Set([
  'kind','text','detail','detailFormat','detailMarkdown','actions','input','multiple','status',
])
function visibleCard(block) {
  if (isSecretAskBlock(block)) return {kind:'secret'}
  const {actions=[],text:question,detail,multiple} = block
  if (!isQuestionAskBlock(block) || Object.keys(block).some(key=>!questionFields.has(key)) ||
      (block.input!==undefined && block.input!=='text') ||
      !Array.isArray(actions) || !actions.every(a =>
        text(a?.id) && text(a?.label) && Object.keys(a).every(k=>k==='id'||k==='label') &&
        a.id !== AGENT_IMPORT_ASK_ACTION_ID) ||
      new Set(actions.map(a=>a.id)).size!==actions.length ||
      new Set(actions.map(a=>a.label)).size!==actions.length) return {kind:'protected'}
  requireThat(typeof question === 'string' && question.trim() &&
    (detail === undefined || typeof detail === 'string'),'invalid')
  return {kind:'question',question,detail,multiSelect:multiple===true,options:actions.map(a=>a.label)}
}

export function answerFor(block,request) {
  const card=visibleCard(block)
  if (card.kind==='secret' && request.dismiss===true) return {answer:'',dismiss:true}
  requireThat(card.kind==='question' && !request.dismiss,'protected')
  const {selected=[],custom=''}=request.answer ?? {}
  requireThat(Array.isArray(selected) && typeof custom==='string' && custom.length<=16000 &&
    new Set(selected).size===selected.length && selected.every(s=>card.options.includes(s)),'invalid')
  const ids = selected.map(s=>block.actions.find(a=>a.label===s).id)
  const other = custom.trim()
  if (card.multiSelect) {
    const answer=askSelection(ids,other||undefined)
    requireThat(answer,'invalid')
    return {answer}
  }
  requireThat(ids.length===1 && !other || !ids.length && other,'invalid')
  return {answer:ids[0] ?? other}
}

async function send(state,path,body,headers,closing=false) {
  // A preflight can finish after the user signs out. Never start its follow-up write.
  requireThat(closing || !state.abort.signal.aborted,'closed')
  const timeout=path==='/rpc/organizations/remove'?910000:
    path==='/rpc/organizations/vault/signIn'?110000:12000
  const signal = AbortSignal.timeout(closing?3000:timeout)
  const requestHeaders = new Headers(headers)
  requestHeaders.set('origin',state.origin)
  if (body !== undefined) requestHeaders.set('content-type','application/json')
  const response = await state.jar.fetch(state.origin+path,{
    method:body===undefined?'GET':'POST',body,headers:requestHeaders,
    credentials:'include',redirect:'error',cache:'no-store',
    signal:closing ? signal : AbortSignal.any([state.abort.signal,signal]),
  })
  if(!response.ok && ['/api/auth/sign-up/email','/api/auth/request-password-reset','/api/auth/sign-in/email'].includes(path)){
    let code
    try{code=JSON.parse((await responseBytes(response,16384)).toString()).code}catch{}
    if(code==='EMAIL_NOT_VERIFIED')throw new Issue('entryVerify')
    if(response.status===429)throw new Issue('entryRate')
    if(path==='/api/auth/sign-in/email')throw new Issue(response.status>=500?'network':'auth')
    if(response.status>=500)throw new Issue('entryUnknown')
    if(code==='REGISTRATION_CLOSED'||code==='EMAIL_NOT_ALLOWED')throw new Issue('entryClosed')
    throw new Issue('entryRejected')
  }
  if(!response.ok && path.startsWith('/api/auth/') && body!==undefined && !closing){
    await response.body?.cancel().catch(()=>{})
    if(response.status===429)throw new Issue('entryRate')
    if(response.status===401 && path!=='/api/auth/confirm-identity')throw new Issue('auth')
    throw new Issue(response.status>=500?'profileUnknown':'profileRejected')
  }
  requireThat(response.status!==401,'auth')
  if(path.startsWith('/rpc/mail/') && !response.ok){
    await response.body?.cancel().catch(()=>{})
    if(path==='/rpc/mail/send' && response.status===409)throw new Issue('mailUnknown')
    if(response.status===403)throw new Issue('mailDenied')
    if([404,409,410].includes(response.status))throw new Issue('mailChanged')
    if(response.status===429)throw new Issue('mailLimit')
    if([400,422].includes(response.status))throw new Issue('mailInput')
    throw new Issue('network')
  }
  if(path==='/rpc/feedback/submit' && !response.ok){
    await response.body?.cancel().catch(()=>{})
    throw new Issue(response.status===429?'feedbackLimit':[403,404].includes(response.status)?'feedbackRefused':'feedbackUnknown')
  }
  if(path.startsWith('/rpc/bots/') && !response.ok){
    await response.body?.cancel().catch(()=>{})
    if([403,404].includes(response.status))throw new Issue('tplAccess')
    if(response.status===409)throw new Issue('tplChanged')
    if([400,422].includes(response.status))throw new Issue('tplRejected')
    if(response.status===429)throw new Issue('tplLimit')
    throw new Issue('network')
  }
  if(path.startsWith('/rpc/organizations/') && !response.ok){
    if(path.startsWith('/rpc/organizations/vault/')){
      const status=response.status
      await response.body?.cancel().catch(()=>{})
      if([403,404].includes(status))throw new Issue('orgAccess')
      if(status===409)throw new Issue('vaultChanged')
      if(status===429)throw new Issue('vaultBusy')
      if(status===400)throw new Issue('vaultRejected')
      throw new Issue('network')
    }
    const invite=path.endsWith('/preview') || path.endsWith('/accept')
    if([400,403,404,409,410,429].includes(response.status)){
      // Translate only the protocol's enumerated error codes. Never surface raw payloads.
      const bytes=await responseBytes(response,16384)
      let code
      try{code=JSON.parse(bytes.toString()).json?.code}catch{}
      if(code==='EMAIL_NOT_VERIFIED')throw new Issue('orgVerify')
      if(code==='INVITATION_EMAIL_MISMATCH')throw new Issue('orgEmail')
      if(code==='EMAIL_DOMAIN_NOT_ALLOWED')throw new Issue('orgDomain')
      if(code==='ALREADY_MEMBER')throw new Issue('orgExisting')
      if(response.status===429 && path.includes('/invitations/'))throw new Issue('orgRate')
      if(invite && [404,410].includes(response.status))throw new Issue('orgGone')
      throw new Issue([403,404].includes(response.status)?'orgAccess':'orgRejected')
    }
  }
  if(spacePaths.has(path)){
    if(path.endsWith('/preview') || path.endsWith('/accept'))
      requireThat(![404,410].includes(response.status),'inviteGone')
    requireThat(![403,404].includes(response.status),'spaceAccess')
  }
  requireThat(response.status!==403 && response.status!==404,'unavailable')
  requireThat(response.status!==409 && response.status!==410,'stale')
  requireThat(response.ok,'network')
  if(path.startsWith('/api/audit-events/export?')){
    requireThat(response.headers.get('content-type')?.split(';')[0]==='application/x-ndjson','invalid')
    return new TextDecoder('utf-8',{fatal:true}).decode(await responseBytes(response,32*1024*1024))
  }
  return new Response(await responseBytes(response,
    ['/rpc/bots/templates','/rpc/bots/templateShares'].includes(path)?32*1024*1024:2_000_000),{headers:{'content-type':'application/json'}})
}

async function responseBytes(response,limit){
  const reader=response.body?.getReader()
  const chunks=[]
  let size=0
  while (reader) {
    const {value,done}=await reader.read()
    if(done) break
    size+=value.byteLength
    if(size>limit) { await reader.cancel(); throw new Issue('invalid') }
    chunks.push(value)
  }
  return Buffer.concat(chunks)
}

async function close(sender,state) {
  if (sessions.get(sender)!==state) return
  sessions.delete(sender)
  sender.removeListener('destroyed',state.clean)
  sender.removeListener('did-start-navigation',state.navigate)
  state.abort.abort()
  state.cards.clear()
  let revoked = !state.attempted
  if (state.attempted) {
    try { revoked = (await (await send(state,'/api/auth/sign-out','{}',undefined,true)).json())?.success===true }
    catch { revoked=false }
  }
  await state.jar.clearStorageData()
  return {revoked}
}

function downloadAudit(state,space,filter){
  return send(state,'/api/audit-events/export?'+new URLSearchParams(filter),undefined,
    withSpaceHeaders(new Headers(),space,state.user))
}

function rpcFor(state,target,paths) {
  const link = new RPCLink({url:state.origin+'/rpc',fetch:async request=>{
    const url = new URL(request.url)
    requireThat(url.origin===state.origin && request.method==='POST' &&
      (paths ? paths.has(url.pathname) : spacePaths.has(url.pathname) || ['/rpc/externalConversations/asks','/rpc/externalConversations/answer','/rpc/dashboard/list','/rpc/threads/replies'].includes(url.pathname)),'invalid')
    return send(state,url.pathname,await request.text(),withSpaceHeaders(request.headers,target.space,state.user))
  }})
  return createORPCClient(link)
}

async function load(state,target) {
  const rpc=rpcFor(state,target)
  const result=await rpc.externalConversations.asks({externalConversationId:target.conversation})
  requireThat(!state.abort.signal.aborted && Array.isArray(result?.messages) && typeof result.title==='string','invalid')
  const next=new Map()
  const cards=[]
  for (const message of result.messages) {
    const {runId,messageId=message.id}=message
    const blocks=message.blocks.filter(b=>b.kind==='ask' && (b.status===undefined || b.status==='pending') && !b.expired && !b.dismissed)
    if (!blocks.length) continue
    requireThat(blocks.length===1 && text(runId) && text(messageId) && messageId===message.id,'invalid')
    const block=blocks[0]
    const key=JSON.stringify([target.path,runId,messageId])
    const snapshot=JSON.stringify(block)
    requireThat(!next.has(key),'invalid')
    const prior=state.cards.get(key)
    const token=prior?.snapshot===snapshot && prior.token!==state.submitted ? prior.token : randomUUID()
    next.set(key,{block,snapshot,token,runId,messageId,target})
    cards.push({...visibleCard(block),token})
  }
  // Two redacted requests are indistinguishable. Never offer a blind choice.
  if (cards.filter(card=>card.kind==='secret').length>1) {
    for (const card of cards) if (card.kind==='secret') card.kind='protected'
    for (const entry of next.values()) if (isSecretAskBlock(entry.block)) entry.hidden=true
  }
  state.cards=next
  state.target=target
  return {title:result.title,cards}
}

// Read-only. Keep opaque targets and pagination in the main process. No card block,
// connection URL, tool arguments, answer token or provider data goes to the view.
const sequence = n => Number.isSafeInteger(n) && n>=0
const kinds = new Set(['ask','choice','app_connect','mcp_approval','tool_question'])
function display(value) {
  return typeof value==='string' ? value.replace(/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g,' ').trim().slice(0,2048) : ''
}

async function dashboard(state,req){
  state.target=null
  state.cards.clear()
  state.board=null
  requireThat(text(req.link,4096) && !req.link.includes('\\'),'link')
  let url
  try { url=new URL(req.link) } catch { throw new Issue('link') }
  const space=url.searchParams.get(PAGE_WEB_APP_SPACE_PARAM)
  requireThat(url.origin===state.origin && !url.username && !url.password && !url.hash &&
    url.pathname==='/app/dashboard' && text(space) && url.searchParams.size===1,'link')
  const {status='pending',botId}=req
  requireThat(['pending','resolved'].includes(status) && (botId===undefined || text(botId)),'invalid')
  const result=await rpcFor(state,{space}).dashboard.list({status,...(botId?{botId}:{}),limit:50})
  requireThat(Array.isArray(result?.items) && result.items.length<=50 && sequence(result.pendingCount) &&
    Array.isArray(result.bots) && !state.abort.signal.aborted,'invalid')
  const bots=result.bots.map(b=>{
    requireThat(text(b?.id) && text(b.name),'invalid')
    return {id:b.id,name:display(b.name)}
  })
  const targets=new Map()
  const items=result.items.map(item=>{
    requireThat(item?.status===status && kinds.has(item.kind) && text(item.messageId) &&
      text(item.threadId) && text(item.botId) && (!botId || botId===item.botId) &&
      (item.groupId===null || text(item.groupId)) && item.block?.kind===item.kind,'invalid')
    const token=randomUUID()
    const target=item.groupId ? {groupId:item.groupId} : {botId:item.botId}
    targets.set(token,{target,thread:item.threadId,messageId:item.messageId})
    const protectedAsk=item.kind==='ask' && visibleCard(item.block).kind!=='question'
    return {token,kind:item.kind,bot:display(item.botName),group:display(item.groupName),
      title:protectedAsk || item.kind==='app_connect' ? '' : display(item.title)}
  })
  state.board={space,targets}
  return {status,botId,items,bots,pendingCount:result.pendingCount}
}

async function replies(state,req){
  const board=state.board
  const entry=board?.targets.get(req.token)
  requireThat(entry,'stale')
  const before=req.older===true ? entry.cursor : undefined
  if(req.older===true) requireThat(sequence(before),'stale')
  const result=await rpcFor(state,board).threads.replies({
    ...entry.target,messageId:entry.messageId,...(before===undefined?{}:{before}),
  })
  requireThat(!state.abort.signal.aborted && Array.isArray(result?.messages) && result.messages.length<=50 &&
    Array.isArray(result.runIds) && result.runIds.every(id=>text(id)),'invalid')
  let seq=-1
  const messages=result.messages.map(msg=>{
    requireThat(msg?.threadId===entry.thread && sequence(msg.seq) && msg.seq>seq &&
      (before===undefined || msg.seq<before) && Array.isArray(msg.blocks),'invalid')
    seq=msg.seq
    const plain=msg.blocks.filter(b=>b.kind==='text').map(b=>display(b.text)).join(' ').slice(0,4096)
    return {seq,role:display(msg.role),text:plain}
  })
  const cursor=result.nextCursor
  requireThat(cursor===null || (sequence(cursor) && messages[0]?.seq===cursor),'invalid')
  entry.cursor=cursor
  return {messages,more:cursor!==null,runs:new Set(result.runIds).size}
}

// Invite links are bearer capabilities. Never follow the URL or carry over the
// selected space header. Only the main process retains a pasted token.
const spacePaths = new Set([
  '/rpc/spacePolicy/get','/rpc/spaceSettings/overrides',
  '/rpc/spaces/list','/rpc/spaces/members/list','/rpc/spaces/members/add',
  '/rpc/spaces/members/remove','/rpc/spaces/members/leave','/rpc/spaces/members/setEnrollment',
  '/rpc/spaces/invites/create','/rpc/spaces/invites/cancel',
  '/rpc/spaces/invites/preview','/rpc/spaces/invites/accept',
])
function inviteToken(origin,link,code='inviteLink'){
  const prefix=origin+'/invite/'
  requireThat(text(link,2300) && link.startsWith(prefix) &&
    /^[A-Za-z0-9_-]{43}$/.test(link.slice(prefix.length)),code)
  return link.slice(prefix.length)
}

async function previewInvite(state,token){
  const info=await rpcFor(state,{space:null}).spaces.invites.preview({token})
  requireThat(text(info?.spaceId) && text(info.spaceName) && text(info.inviterName) &&
    typeof info.alreadyMember==='boolean','invalid')
  const {spaceId,spaceName,inviterName,alreadyMember}=info
  return {spaceId,spaceName,inviterName,alreadyMember}
}

async function readRoster(state,spaceId){
  const row=await rpcFor(state,{space:spaceId}).spaces.members.list({spaceId})
  requireThat(text(row?.spaceName) && Array.isArray(row.members) && typeof row.canManage==='boolean','invalid')
  const seen=new Set()
  function person(p){
    requireThat(text(p?.userId) && !seen.has(p.userId) && typeof p.name==='string' &&
      p.name.length<=512 && text(p.email,320),'invalid')
    seen.add(p.userId)
    return {userId:p.userId,name:p.name,email:p.email}
  }
  const members=row.members.map(p=>{
    requireThat(['owner','member'].includes(p?.role),'invalid')
    return {...person(p),role:p.role,guest:p.guest===true}
  })
  const me=members.find(p=>p.userId===state.user)
  requireThat(me && (me.role==='owner')===row.canManage,'spaceAccess')
  const result={spaceId,name:row.spaceName,members,manage:row.canManage}
  if(row.canManage){
    requireThat(Number.isSafeInteger(row.openInvites) && row.openInvites>=0 &&
      Array.isArray(row.addable??[]),'invalid')
    result.open=row.openInvites
    result.addable=(row.addable??[]).map(person)
    if(text(row.organizationName))result.organization=row.organizationName
    if(result.organization && typeof row.enrollOrganizationMembers==='boolean')
      result.enroll=row.enrollOrganizationMembers
  }
  return result
}

async function rulesFor(state,roster){
  const rpc=rpcFor(state,{space:roster.spaceId})
  const policy=await rpc.spacePolicy.get()
  requireThat(policy?.canEdit===roster.manage && typeof policy.membersCreateBots==='boolean' &&
    (policy.model===null || text(policy.model?.provider,100) && text(policy.model.modelId,300)) &&
    (policy.allowedTools===null || Array.isArray(policy.allowedTools) &&
      policy.allowedTools.length<=5000 && policy.allowedTools.every(key=>text(key,240))),'invalid')
  const overrides=await rpc.spaceSettings.overrides()
  requireThat(Array.isArray(overrides) && overrides.every(key=>
    ['models','voice','confirmations','credentials'].includes(key)),'invalid')
  // No IDs, tool catalog, credentials or approval contents in this read-only summary.
  return {model:policy.model && [policy.model.provider,policy.model.modelId],
    membersCreateBots:policy.membersCreateBots,toolCount:policy.allowedTools?.length??null,overrides}
}

async function navigation(state){
  const nav=await rpcFor(state,{space:null}).spaces.list({inbox:true})
  requireThat(Array.isArray(nav?.spaces) && text(nav.current?.id),'invalid')
  const ids=new Set()
  const choices=nav.spaces.map(s=>{
    requireThat(text(s?.id) && text(s.name) && !ids.has(s.id),'invalid')
    ids.add(s.id)
    return {value:s.id,label:s.name}
  })
  return {choices,active:nav.current.id}
}

async function spaces(state,spaceId,previous,showRules=false,poll=false){
  // Poll the bound membership only. Navigation also contains conversations,
  // so do not fetch it again on every focus or timer tick.
  const {choices,active}=poll && previous?.roster.spaceId===spaceId ? previous : await navigation(state)
  const selected=spaceId??active
  requireThat(choices.some(c=>c.value===selected),'spaceAccess')
  const roster=await readRoster(state,selected)
  const rules=showRules ? await rulesFor(state,roster) : undefined
  const snapshot=JSON.stringify(roster)
  const ticket=previous?.snapshot===snapshot ? previous.ticket : randomUUID()
  state.roster={ticket,snapshot,roster,choices}
  return {choices,roster,ticket,rules}
}

async function manageSpace(state,req){
  const previous=state.roster, pending=state.invitation
  state.roster=state.invitation=state.board=state.target=null
  state.cards.clear()
  if(req.op==='spaces')return spaces(state,req.spaceId,previous,req.rules===true,req.poll===true)
  if(req.op==='previewInvite'){
    const token=inviteToken(state.origin,req.link)
    const preview=await previewInvite(state,token)
    const ticket=randomUUID()
    state.invitation={ticket,token,preview}
    return {preview,ticket}
  }
  if(req.op==='joinSpace'){
    requireThat(pending && pending.ticket===req.ticket,'spaceChanged')
    const {token,preview}=pending
    const fresh=await previewInvite(state,token)
    requireThat(JSON.stringify(fresh)===JSON.stringify(preview),'spaceChanged')
    if(!fresh.alreadyMember){
      const ack=await rpcFor(state,{space:null}).spaces.invites.accept({token})
      requireThat(ack?.spaceId===fresh.spaceId,'invalid')
    }
    return spaces(state,fresh.spaceId)
  }
  requireThat(previous && previous.ticket===req.ticket,'spaceChanged')
  const {spaceId}=previous.roster
  const current=await readRoster(state,spaceId)
  requireThat(JSON.stringify(current)===previous.snapshot,'spaceChanged')
  const {members,invites}=rpcFor(state,{space:spaceId}).spaces
  if(req.action==='leave'){
    requireThat(!current.manage,'spaceAccess')
    const ack=await members.leave({spaceId})
    requireThat(ack?.ok===true && text(ack.activeSpaceId) && ack.activeSpaceId!==spaceId,'invalid')
    return spaces(state,ack.activeSpaceId)
  }
  requireThat(current.manage,'spaceAccess')
  let ack,created
  switch(req.action){
    case 'add':
      requireThat(current.addable.some(p=>p.userId===req.userId),'spaceChanged')
      ack=await members.add({spaceId,userId:req.userId})
      break
    case 'remove':
      requireThat(current.members.some(p=>p.userId===req.userId && p.role==='member'),'spaceChanged')
      ack=await members.remove({spaceId,userId:req.userId})
      break
    case 'enroll':
      requireThat(typeof current.enroll==='boolean' && req.enabled===!current.enroll,'spaceChanged')
      ack=await members.setEnrollment({spaceId,spaceName:current.name,enabled:req.enabled})
      break
    case 'cancel':
      requireThat(current.open>0,'spaceChanged')
      ack=await invites.cancel({spaceId})
      break
    case 'create': {
      requireThat(current.open<20,'inviteLimit')
      const result=await invites.create({spaceId})
      inviteToken(state.origin,result?.url,'invalid')
      requireThat(text(result.expiresAt) && Number.isFinite(Date.parse(result.expiresAt)),'invalid')
      created={url:result.url,expiresAt:result.expiresAt}
      break
    }
    default: throw new Issue('invalid')
  }
  requireThat(created || ack?.ok===true,'invalid')
  const next=await spaces(state,spaceId)
  if(created && next.roster.manage)next.created=created
  return next
}

// Only the options screen asks for capabilities. Existing sign-in does not
// depend on this API. No email link or provider redirect is consumed here.
async function accountOptions(state,req){
  requireThat(!state.attempted && !state.user,'closed')
  const previous=state.entry
  state.entry=null
  const caps=await (await send(state,'/api/auth/capabilities')).json()
  requireThat(typeof caps?.passwordAuth==='boolean' &&
    (caps.registrationOpen===undefined || typeof caps.registrationOpen==='boolean'),'entryRead')
  const register=caps.passwordAuth && caps.registrationOpen!==false && !caps.firstAccountSetup
  const recover=caps.passwordAuth && caps.passwordReset===true &&
    caps.resetUrl===state.origin+'/reset-password'
  if(req.op==='accountOptions'){
    const ticket=randomUUID()
    state.entry={ticket,register,recover}
    return {options:{ticket,register,recover}}
  }
  requireThat(previous && req.ticket===previous.ticket && previous.register===register &&
    previous.recover===recover && text(req.email,320),'entryRead')
  const email=req.email.trim()
  if(req.op==='recover'){
    requireThat(recover,'entryRead')
    const result=await (await send(state,'/api/auth/request-password-reset',
      JSON.stringify({email,redirectTo:caps.resetUrl}))).json()
    requireThat(result?.status===true,'entryUnknown')
    return {notice:'recovery'}
  }
  requireThat(register && req.op==='register' && text(req.name,100) &&
    typeof req.password==='string' && req.password.length>=8 && req.password.length<=128,'entryRead')
  state.attempted=true
  const result=await (await send(state,'/api/auth/sign-up/email',
    JSON.stringify({email,name:req.name.trim(),password:req.password}))).json()
  if(result?.token===null){
    // Some servers deliberately return this for both new and existing users.
    await state.jar.clearStorageData()
    state.attempted=false
    return {notice:'verification'}
  }
  requireThat(text(result?.user?.id) && text(result?.token,8192),'entryUnknown')
  return confirmAccount(state,result,email,'entryUnknown')
}

async function confirmAccount(state,account,email,code){
  const session=await (await send(state,'/api/auth/get-session')).json()
  requireThat(text(session?.user?.id) && session.user.id===account?.user?.id &&
    session.user.email?.toLowerCase()===email.trim().toLowerCase(),code)
  state.user=session.user.id
  return {email:session.user.email}
}

async function perform(state,req) {
  if(['accountOptions','register','recover'].includes(req.op))return accountOptions(state,req)
  if (req.op==='login') {
    requireThat(!state.attempted && text(req.email,320) && typeof req.password==='string' &&
      req.password.length && req.password.length<=4096,'invalid')
    state.attempted=true
    const login=await send(state,'/api/auth/sign-in/email',JSON.stringify({
      email:req.email.trim(),password:req.password,rememberMe:false,
    }))
    return confirmAccount(state,await login.json(),req.email,'auth')
  }
  requireThat(state.user,'auth')
  const profile=state.profile
  state.profile=null
  const sharing=state.sharing
  state.sharing=null
  const referralState=state.referral
  state.referral=null
  const feedbackState=state.feedback
  state.feedback=null
  const mailState=state.mail
  state.mail=null
  if(req.op==='mail'){
    state.library=state.org=state.board=state.target=state.roster=state.invitation=null
    state.cards.clear()
    const {mail}=await import('./team-mail.mjs')
    return mail(state,req,mailState,rpcFor,requireThat,text,navigation)
  }
  if(req.op==='feedback'){
    state.library=state.org=state.board=state.target=state.roster=state.invitation=null
    state.cards.clear()
    const {feedback}=await import('./team-feedback.mjs')
    return feedback(state,req,feedbackState,rpcFor,requireThat,text,navigation)
  }
  if(req.op==='referral'){
    state.library=state.org=state.board=state.target=state.roster=state.invitation=null
    state.cards.clear()
    const {referral}=await import('./team-referral.mjs')
    return referral(state,req,referralState,rpcFor,requireThat,text,navigation)
  }
  if(req.op==='sharing'){
    state.library=state.org=state.board=state.target=state.roster=state.invitation=null
    state.cards.clear()
    const {consent}=await import('./team-consent.mjs')
    return consent(state,req,sharing,rpcFor,requireThat,text,navigation,teamKit)
  }
  if(req.op==='profile'){
    state.library=state.org=state.board=state.target=state.roster=state.invitation=null
    state.cards.clear()
    const {account}=await import('./team-account.mjs')
    return account(state,req,profile,send,rpcFor,requireThat,text)
  }
  const previous=state.library
  state.library=null
  if(req.op==='templates'){
    state.org=state.board=state.target=state.roster=state.invitation=null
    state.cards.clear()
    const {templates}=await import('./team-templates.mjs')
    return templates(state,req,previous,rpcFor,requireThat,text,navigation,teamKit)
  }
  if (['openAudit','moreAudit','filterAudit','exportAudit','openVault','refreshVault','reviewVault','applyVault','organizations','previewOrg','joinOrg','reviewOrg','applyOrg','orgLink'].includes(req.op)){
    state.board=state.target=state.roster=state.invitation=null
    state.cards.clear()
    const {organization}=await import('./team-organization.mjs')
    return organization(state,req,rpcFor,requireThat,text,downloadAudit)
  }
  state.org=null
  if (['spaces','previewInvite','joinSpace','manageSpace'].includes(req.op)) return manageSpace(state,req)
  state.roster=state.invitation=null
  if (req.op==='exitSpaces') return {ok:true}
  if (req.op==='dashboard') return dashboard(state,req)
  if (req.op==='replies') return replies(state,req)
  if (req.op==='open') {
    state.board=null
    state.cards.clear()
    state.target=null
    return load(state,conversationTarget(state.origin,req.link))
  }
  requireThat(state.target,'link')
  if (req.op==='refresh') return load(state,state.target)
  requireThat(req.op==='answer' && text(req.token),'invalid')
  const entry=[...state.cards.values()].find(c=>c.token===req.token)
  requireThat(entry && !entry.hidden && state.submitted!==req.token,'stale')
  const fields=answerFor(entry.block,req)
  await load(state,entry.target)
  requireThat([...state.cards.values()].some(c=>c.token===req.token && !c.hidden) && !state.abort.signal.aborted,'stale')
  // No automatic resend after an ambiguous write. Re-read the server first.
  state.submitted=req.token
  const ack=await rpcFor(state,entry.target).externalConversations.answer({
    externalConversationId:entry.target.conversation,runId:entry.runId,messageId:entry.messageId,...fields,
  })
  requireThat(ack?.ok===true,'invalid')
  return load(state,entry.target)
}

export async function dispatchTeam(sender,req,session,pickAudit) {
  let state=sessions.get(sender)
  try {
    if (req?.op==='prepare') {
      requireThat(!state,'busy')
      const origin=serverOrigin(req.origin)
      const id=randomUUID()
      const jar=session.fromPartition('hive-team-'+id,{cache:false})
      state={origin,id,jar,pickAudit,abort:new AbortController(),cards:new Map()}
      state.clean=()=>{ void close(sender,state).catch(()=>{}) }
      state.navigate=(_event,_url,inPlace,main)=>{ if (main && !inPlace) state.clean() }
      sessions.set(sender,state)
      sender.once('destroyed',state.clean)
      sender.on('did-start-navigation',state.navigate)
      return {origin,id}
    }
    requireThat(state && req?.id===state.id,'closed')
    if (req.op==='close') return await close(sender,state)
    requireThat(!state.busy,'busy')
    state.busy=true
    try {
      const result=await perform(state,req)
      requireThat(sessions.get(sender)===state,'closed')
      if(req.op==='profile' && result.deleted){
        state.attempted=false
        await close(sender,state)
      }
      return result
    } catch (error) {
      state.cards.clear()
      const code=error instanceof Issue ? error.message : 'network'
      if (req.op==='reviewOrg' && state.org && ['orgInput','orgDomain'].includes(code))
        return {error:code,keepDraft:true}
      state.org=state.board=state.roster=state.invitation=null
      if (req.op==='login' || req.op==='register' && state.attempted || code==='auth') {
        await close(sender,state)
        return {error:code,closed:true}
      }
      return {error:code}
    } finally { state.busy=false }
  } catch (error) {
    return {error:error instanceof Issue ? error.message : 'network'}
  }
}
