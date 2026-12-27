// Main process only. A card token is scoped to one window, login, space,
// conversation and exact snapshot. The renderer cannot supply RPC paths or headers.
import { randomUUID } from 'node:crypto'
import {
  RPCLink, createORPCClient, withSpaceHeaders, externalConversationAsksPath,
  PAGE_WEB_APP_SPACE_PARAM, isQuestionAskBlock, isSecretAskBlock,
  askSelection, AGENT_IMPORT_ASK_ACTION_ID,
} from '../node_modules/ds-bot/src/host/upstream/page-kit/team-kit.mjs'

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
  const signal = AbortSignal.timeout(closing ? 3000 : 12000)
  const requestHeaders = new Headers(headers)
  requestHeaders.set('origin',state.origin)
  if (body !== undefined) requestHeaders.set('content-type','application/json')
  const response = await state.jar.fetch(state.origin+path,{
    method:body===undefined?'GET':'POST',body,headers:requestHeaders,
    credentials:'include',redirect:'error',cache:'no-store',
    signal:closing ? signal : AbortSignal.any([state.abort.signal,signal]),
  })
  requireThat(response.status!==401,'auth')
  requireThat(response.status!==403 && response.status!==404,'unavailable')
  requireThat(response.status!==409 && response.status!==410,'stale')
  requireThat(response.ok,'network')
  const reader=response.body?.getReader()
  const chunks=[]
  let size=0
  while (reader) {
    const {value,done}=await reader.read()
    if(done) break
    size+=value.byteLength
    if(size>2_000_000) { await reader.cancel(); throw new Issue('invalid') }
    chunks.push(value)
  }
  return new Response(Buffer.concat(chunks),{headers:{'content-type':'application/json'}})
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

function rpcFor(state,target) {
  const link = new RPCLink({url:state.origin+'/rpc',fetch:async request=>{
    const url = new URL(request.url)
    requireThat(url.origin===state.origin && request.method==='POST' &&
      ['/rpc/externalConversations/asks','/rpc/externalConversations/answer','/rpc/dashboard/list','/rpc/threads/replies'].includes(url.pathname),'invalid')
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

async function perform(state,req) {
  if (req.op==='login') {
    requireThat(!state.attempted && text(req.email,320) && typeof req.password==='string' &&
      req.password.length && req.password.length<=4096,'invalid')
    state.attempted=true
    const login=await send(state,'/api/auth/sign-in/email',JSON.stringify({
      email:req.email.trim(),password:req.password,rememberMe:false,
    }))
    const account=await login.json()
    const session=await (await send(state,'/api/auth/get-session')).json()
    requireThat(text(session?.user?.id) && session.user.id===account?.user?.id &&
      session.user.email?.toLowerCase()===req.email.trim().toLowerCase(),'auth')
    state.user=session.user.id
    return {email:session.user.email}
  }
  requireThat(state.user,'auth')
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

export async function dispatchTeam(sender,req,session) {
  let state=sessions.get(sender)
  try {
    if (req?.op==='prepare') {
      requireThat(!state,'busy')
      const origin=serverOrigin(req.origin)
      const id=randomUUID()
      const jar=session.fromPartition('hive-team-'+id,{cache:false})
      state={origin,id,jar,abort:new AbortController(),cards:new Map()}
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
      return result
    } catch (error) {
      state.cards.clear()
      state.board=null
      const code=error instanceof Issue ? error.message : 'network'
      if (req.op==='login' || code==='auth') {
        await close(sender,state)
        return {error:code,closed:true}
      }
      return {error:code}
    } finally { state.busy=false }
  } catch (error) {
    return {error:error instanceof Issue ? error.message : 'network'}
  }
}
