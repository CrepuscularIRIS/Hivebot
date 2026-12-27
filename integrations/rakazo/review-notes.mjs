// Rakazo's pending queue runs under DS-Bot's memory writer lock. A desktop
// profile has a single local owner. Never accept an actor from the renderer.
import {randomUUID} from 'node:crypto'
import kit from './upstream/page-kit/review-notes.cjs'

export const suggestionTool='suggest_team_learning'
const owner='desktop-owner'
const fail=(message='Suggestion unavailable. Reopen Memory to refresh.')=>{
  throw Object.assign(new Error(message),{code:'bot/refused'})
}
export function canSuggest(rt,sid){
  if(process.env.DS_BOT_APP!=='1'||!sid||!rt.memoryEnabled||rt.groupOwners?.has(sid)||
    rt.taskOwners?.has(sid)||rt.isLocalAgentSession?.(sid))return false
  const id=rt.selfOf(sid),bot=id&&rt.botOf(id)
  return !!bot&&bot.private===true&&!bot.hiveArchive&&rt.chatOf(id)===sid&&
    !rt.pluginDeniedRules?.(id)?.scopedDenied?.has(suggestionTool)
}

export function installSuggestions(rt,defineTool,output){
  if(process.env.DS_BOT_APP!=='1')return
  rt.teamTools.push(defineTool({
    name:suggestionTool,output,
    description:'Propose one general process or correction from this private chat for human review before adding to this Bot’s memory. No personal details or credentials. Never also save this proposal with bot_remember. Tell the user to review it in Memory.',
    parameters:{content:{type:'string',required:true,description:kit.SUGGEST_TEAM_LEARNING_CONTENT_DESCRIPTION}},
    async execute(args,exec){
      try{
        await rt.load()
        const sid=exec?.agent?.id
        if(!canSuggest(rt,sid))fail()
        return JSON.stringify(await rt.hiveReview({botId:rt.selfOf(sid),op:'suggest',content:args.content},exec))
      }catch{return JSON.stringify({error:'Could not suggest. Check access and try again.'})}
    }
  }))
}

function protectedText(rt,text){
  return kit.looksLikeCredential(text)||rt.hiveSecretNote(text)
}
function invalid(rt,text){
  if(!text)return kit.TEAM_LEARNING_CONTENT_REQUIRED
  if(text.length>kit.MEMORY_SUGGESTION_MAX_LENGTH)return kit.teamLearningTooLong(kit.MEMORY_SUGGESTION_MAX_LENGTH)
  if(protectedText(rt,text))return kit.TEAM_LEARNING_CONTAINS_CREDENTIALS
}
async function propose(rt,data,rows,save){
  const content=typeof data.content==='string'?data.content.trim():''
  const error=invalid(rt,content)
  if(error)return {error}
  // A one-owner, one-bot projection. The native writer already serializes
  // the read and append, including the upstream duplicate and capacity checks.
  const tx={
    $queryRaw:async()=>{},
    memorySuggestion:{
      findMany:()=>rows,
      create:({data})=>({id:randomUUID(),...data,status:'pending',createdAt:new Date().toISOString()})
    }
  }
  const result=await kit.createMemorySuggestion({$transaction:work=>work(tx)},{...data,content})
  if(result.status==='full')return {error:kit.TEAM_LEARNING_TOO_MANY_PENDING}
  if(result.status==='duplicate')return {ok:true,note:kit.TEAM_LEARNING_ALREADY_SUGGESTED_NOTE}
  await save([...rows,result.suggestion])
  return {ok:true,note:'Suggested for review. Ask the user to open Memory for this Bot.'}
}

export function reviewQueue(rt,storage,request,exec){
  const {botId,op}=request??{}
  if(!rt.memoryEnabled||typeof botId!=='string'||!Object.hasOwn(rt.state.bots,botId))fail()
  const bot=rt.botOf(botId),sid=exec?.agent?.id
  if(!bot||bot.private!==true||bot.hiveArchive||!['suggest','list','review'].includes(op)||
    (op==='suggest')!==!!exec)fail()
  const lease=rt.teamWriteLease()
  const check=()=>{
    if(rt.botOf(botId)!==bot||bot.private!==true||bot.hiveArchive||!rt.memoryEnabled||rt.readOnly()!=null)fail()
    rt.assertTeamWriteLease(lease)
    rt.checkAwake(botId)
    if(exec&&(!canSuggest(rt,sid)||rt.selfOf(sid)!==botId||exec.signal?.aborted||
      !rt.live?.get(sid)?.userInput))fail()
  }
  check()
  return storage(botId,check,async({rows,save,approve})=>{
    await rt.loadSecrets?.()
    check()
    if(!Array.isArray(rows)||rows.length>kit.PENDING_SUGGESTIONS_PER_MEMBER||
       new Set(rows.map(row=>row.id)).size!==rows.length||rows.some(row=>
       row.botId!==botId||row.spaceId!=='desktop'||row.proposerUserId!==owner||
       row.status!=='pending'||typeof row.content!=='string'||typeof row.id!=='string'))fail()
    if(exec)return propose(rt,{botId,spaceId:'desktop',proposerUserId:owner,content:request.content,
      sourceThreadId:sid,sourceRunId:rt.live.get(sid).turn?.id},rows,save)
    if(op==='list'){
      const suggestions=rows.map(({id,content,createdAt})=>({id,botId,mine:true,createdAt,
        content:protectedText(rt,content)?'':content}))
      return kit.MemorySuggestionListSchema.parse({canReview:true,suggestions})
    }
    const parsed=kit.ReviewMemorySuggestionInput.safeParse(request)
    if(!parsed.success)fail('Check the suggestion text.')
    const {suggestionId,decision,content}=parsed.data
    const item=rows.find(row=>row.id===suggestionId)
    if(!item)fail('This suggestion was already reviewed. Refresh the list.')
    const rest=rows.filter(row=>row!==item)
    if(decision==='reject')await save(rest)
    else{
      const text=content??item.content
      const error=invalid(rt,text)
      if(error||protectedText(rt,item.content))fail(error||kit.TEAM_LEARNING_CONTAINS_CREDENTIALS)
      await approve(text,rest)
    }
    return {ok:true}
  })
}
