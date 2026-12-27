import {randomUUID} from 'node:crypto'

function refuse(){
  throw Object.assign(Error('Refresh this conversation and check the server in Shared capabilities.'),{code:'bot/refused'})
}
const nextRevision=item=>Math.max(Date.now(),item.updatedAt+1)
function direct(rt,bot,id){
  return process.env.DS_BOT_APP==='1'&&id&&bot&&!bot.hiveArchive&&rt.selfOf(id)===bot.id&&
    rt.chatOf(bot.id)===id&&!rt.groupOwners?.has(id)&&!rt.taskOwners?.has(id)&&!rt.isLocalAgentSession?.(id)
}
async function replace(items,item,next,commit,check){
  await commit({
    apply(){
      check()
      if(items[item.name]!==item)refuse()
      items[item.name]=next
    },
    rollback(){if(items[item.name]===next)items[item.name]=item}
  })
}

// Called under the native capability mutation queue. Only the actual DSH
// invocation supplies the conversation and call identity.
export async function requestAccess(rt,items,item,bot,exec,commit){
  const session=exec?.agent?.id,call=exec?.callId
  const lease=rt.teamWriteLease()
  const check=()=>{
    rt.assertTeamWriteLease(lease)
    if(!direct(rt,bot,session)||rt.botOf(bot.id)!==bot||exec.signal?.aborted||!rt.live?.get(session)?.userInput||
      typeof call!=='string'||!call||call.length>256||exec.rootCallId&&exec.rootCallId!==call||
      items[item.name]!==item||item.kind!=='mcp'||rt.readOnly()!=null)refuse()
    rt.checkAwake(bot.id)
  }
  check()
  if(bot.capabilities?.includes(item.name)||bot.packs?.includes(item.name)||item.hiveLimits?.[bot.id])
    return {message:'Already assigned. Use only the tools available now. Ask the user to change access in settings.'}
  if(Object.values(items).some(p=>p.kind==='pack'&&p.items?.includes(item.name)))
    return {message:'This server belongs to a pack. Ask the user to review it in Shared capabilities.'}
  const rows=[...(item.hiveCards??[])]
  if(rows.some(r=>r.session===session&&r.call===call))refuse()
  if(rows.length>=128){
    const done=rows.findIndex(row=>row.status!=='pending')
    if(done!==-1)rows.splice(done,1)
  }
  if(rows.length>=128)return {message:'Review this server in Shared capabilities. No access was added.'}
  const card={id:randomUUID(),botId:bot.id,session,call,status:'pending'}
  await replace(items,item,{...item,hiveManaged:true,hiveCards:[...rows,card],updatedAt:nextRevision(item)},commit,check)
  return {message:'MCP request '+card.id+'. Wait for the user to review the card. No access granted yet. Do not retry.'}
}

export function checkCard(rt,item,bot,request){
  const ref=request.card
  if(!ref||typeof ref.id!=='string'||!direct(rt,bot,ref.session))refuse()
  const card=item.hiveCards?.find(r=>r.id===ref.id)
  if(!card||card.session!==ref.session||card.call!==ref.call||card.botId!==bot.id||
    card.status!=='pending'||request.mode!=='off')refuse()
  return card
}
export async function dismissAccess(rt,items,item,bot,request,commit,check){
  checkCard(rt,item,bot,request)
  const hiveCards=item.hiveCards.map(row=>row.botId===bot.id&&row.status==='pending'?{...row,status:'dismissed'}:row)
  await replace(items,item,{...item,hiveCards,updatedAt:nextRevision(item)},commit,check)
}
export function paintAccess(updated,botId,connected,fromCard){
  if(!updated.hiveCards)return
  updated.hiveCards=updated.hiveCards.map(row=>{
    if(row.botId!==botId)return row
    if(connected&&(!fromCard||row.status==='pending'))return {...row,status:'connected'}
    return !connected&&row.status==='connected'?{...row,status:'pending'}:row
  })
}

// Never hold the capability queue while opening a session. Delivery can
// itself need a capability mount. A failed wake must not repeat a grant.
export async function resumeAccess(rt,items,request,prompt){
  const {card,botId,name}=request
  const bot=rt.botOf(botId)
  const ready=()=>{
    const item=items[name]
    return direct(rt,bot,card.session)&&rt.botOf(botId)===bot&&rt.readOnly()==null&&
      item?.hiveLimits?.[botId]?.length>0&&item.hiveCards?.some(r=>r.id===card.id&&r.status==='connected'&&
        r.call===card.call&&r.session===card.session&&r.botId===botId)
  }
  try{
    // DS-Bot keeps the transcript entry after a turn ends.
    const busy=()=>{const live=rt.live?.get(card.session);return !!(live?.turn||live?.pending||live?.pendingUserInput)}
    if(!ready()||busy())return false
    rt.checkAwake(botId)
    let enqueued=false
    await rt.deliver({toId:botId,sessionId:card.session,role:'connector',text:prompt(name),
      idempotencyKey:'hive-mcp-'+card.id+'-'+request.revision,callId:card.call,
      shouldEnqueue:agent=>enqueued=!!ready()&&!busy()&&agent.status!=='running'})
    return enqueued
  }catch{return false}
}
