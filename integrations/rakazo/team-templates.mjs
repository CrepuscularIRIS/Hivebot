// Server-scoped templates. The renderer never chooses RPC names, share IDs,
// draft fingerprints, template versions, author IDs or executable content.
import {createHash,randomUUID} from 'node:crypto'

const paths=new Set(['me','bots/get','bots/list','bots/listArchived','bots/templateSharing','bots/shareTemplate',
  'bots/unshareTemplate','bots/templates','bots/createFromTemplate','bots/templateShares',
  'bots/reviewTemplateShare','routines/list','agentSkills/list','agentSkills/get'].map(p=>'/rpc/'+p))
const statuses=['pending','approved','rejected']
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const hash=s=>createHash('sha256').update(JSON.stringify(s)).digest('hex')
const privateText=/(?:[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]|[^\s@]+@[^\s@]+\.[\w-]+|\/(?:home|Users|root)\/|[a-z]:[\\/]Users[\\/]|-----BEGIN [A-Z ]*PRIVATE KEY|\b(?:api[_-]?key|secret|password|authorization)\s*[:=]\s*\S|https?:\/\/[^\s/]*@)/iu

// The service exposes a draft fingerprint, not the draft. Recreate the exact
// field order used by botTemplateDraft, and never guess when the two disagree.
async function draft(rpc,bot,k,check){
  const rows=await rpc.routines.list({botId:bot.id})
  check(Array.isArray(rows) && rows.every(r=>r.botId===bot.id),'invalid')
  const routines=rows.filter(r=>r.editable!==false && r.runsAs?.isViewer!==false &&
      !r.subscriptions?.length && !r.endsAt && r.crons?.length && !r.crons.some(c=>c.trim()==='@once'))
    .sort((a,b)=>Date.parse(a.createdAt)-Date.parse(b.createdAt))
    .map(({name,prompt,crons})=>({name,prompt,crons})).slice(0,5)
  const skills=[]
  if(bot.instructions.includes('@') || routines.length){
    const all=await rpc.agentSkills.list()
    check(Array.isArray(all) && all.length<=5000 && all.every(s=>typeof s.name==='string' && s.name.length<=100),'invalid')
    const names=all.map(s=>s.name)
    const known=new Set(names.map(s=>s.toLowerCase()))
    const mentions=phrase=>k.extractRoutineSkillMentions(phrase,names)
    const mentioned=new Set([...mentions(bot.instructions),...routines.flatMap(r=>{
      const forced=k.extractForcedSkillName(r.prompt)
      return forced && known.has(forced.name.toLowerCase())?[forced.name]:mentions(r.prompt)
    })].map(name=>name.toLowerCase()))
    for(const entry of all){
      if(!mentioned.delete(entry.name.toLowerCase()) || entry.source!=='user' || entry.organization)continue
      const skill=await rpc.agentSkills.get({skillId:entry.id})
      check(skill.id===entry.id && skill.name===entry.name && skill.source==='user' && !skill.organization,'tplChanged')
      const parsed=k.parseSkillMd(skill.content)
      if('error' in parsed)continue
      skills.push({name:skill.name,description:parsed.description,body:parsed.body.trim()})
      if(skills.length===5)break
    }
  }
  return {name:bot.name,description:bot.description,instructions:bot.instructions,skills,routines}
}

export async function templates(state,req,previous,rpcFor,check,text,navigation,k){
  const {mode}=req
  const open=mode==='open'
  if(!open)check(previous && previous.ticket===req.ticket,'tplChanged')
  const {choices,active}=open?await navigation(state):previous
  const space=open?(req.spaceId??active):previous.space
  check(choices.some(row=>row.value===space),'tplAccess')
  const rpc=rpcFor(state,{space},paths)
  const parse=(schema,x,code='invalid')=>{
    const result=schema.safeParse(x)
    check(result.success,code)
    return result.data
  }
  const safe=s=>typeof s==='string' && !privateText.test(s) && !k.looksLikeCredential(s) && !k.containsRandomToken(s)
  const clean=t=>[t.name,t.summary,t.description,t.instructions,t.sample??'',
    ...t.skills.flatMap(s=>[s.name,s.description,s.body]),
    ...t.routines.flatMap(r=>[r.name,r.prompt,...r.crons])].every(safe)
  const me=await rpc.me()
  check(me?.userId===state.user && me.spaceId===space,'tplAccess')
  const admin=me.isAdmin===true
  const sharing=me.templateSharingEnabled===true
  const tab=open?(req.tab??'catalog'):previous.tab
  check(['catalog','mine','archived'].includes(tab) || admin && statuses.includes(tab),'tplAccess')
  const ticket=randomUUID()
  const base={space,choices,tab,admin,sharing}
  const view=extra=>({ticket,library:{...base,...extra}})
  function keep(next,extra){
    check(!state.abort.signal.aborted,'closed')
    state.library={...base,ticket,...next}
    return view(extra)
  }
  async function entries(){
    if(tab==='catalog'){
      const list=await rpc.bots.templates()
      check(Array.isArray(list),'invalid')
      return list.map(r=>parse(k.BotTemplateListingSchema,r))
    }
    if(statuses.includes(tab)){
      const list=await rpc.bots.templateShares({status:tab})
      check(Array.isArray(list) && list.every(s=>s.status===tab),'invalid')
      return list.map(r=>parse(k.BotTemplateShareSchema,r))
    }
    const list=await (tab==='mine'?rpc.bots.list():rpc.bots.listArchived())
    check(Array.isArray(list) && list.every(b=>b.spaceId===space && (tab==='mine'?b.archivedAt===null:!!b.archivedAt)),'tplAccess')
    return list.filter(b=>b.ownerId===state.user).map(({id,name,description,instructions})=>({id,name,description,instructions}))
  }
  function unique(list){
    check(new Set(list.map(r=>r.id)).size===list.length && list.every(r=>text(r.id)),'invalid')
    return list
  }
  if(open){
    const targets=new Map()
    const items=unique(await entries()).map(row=>{
      const token=randomUUID()
      targets.set(token,{id:row.id,revision:hash(row)})
      const item=row.template??row
      return {token,name:safe(item.name)?item.name:null,summary:safe(item.summary)?item.summary:undefined,
        community:row.community,used:!!row.botId,date:row.createdAt,version:row.version}
    })
    return keep({targets},{items})
  }
  const target=mode==='detail'?previous.targets?.get(req.token):previous.target
  check(target,'tplChanged')
  const row=unique(await entries()).find(r=>r.id===target.id)
  check(row && hash(row)===target.revision,'tplChanged')
  const id=row.id
  const mine=tab==='mine'||tab==='archived'
  const info=mine?parse(k.BotTemplateSharingSchema,await rpc.bots.templateSharing({botId:id})):null
  const revision=hash({info,admin,sharing})
  if(mode!=='detail')check(previous.revision===revision,'tplChanged')
  const share=info?.latest??(statuses.includes(tab)?row:null)
  const detail={name:safe(row.name)?row.name:null,status:share?.status,
    reason:safe(share?.reason)?share.reason:undefined,listed:info?.listed,used:!!row.botId,
    version:row.version,community:row.community}
  if(mine){
    detail.canWithdraw=!!info.latest || info.listed
    detail.summary=safe(share?.template?.summary)?share.template.summary:''
    if(tab==='mine' && sharing){
      const profile=await rpc.bots.get({botId:id})
      check(profile.id===id && profile.spaceId===space && profile.ownerId===state.user && !profile.archivedAt,'tplAccess')
      const current=await draft(rpc,profile,k,check)
      const content=k.BotTemplateContentSchema.safeParse({...current,summary:'Preview',apps:[]})
      if(hash(current)!==info.fingerprint)detail.problem='tplMismatch'
      else if(!content.success || !current.name.trim() || !current.instructions.trim())detail.problem='tplMissing'
      else if(!clean(content.data))detail.problem='tplSensitive'
      else detail.content=current
    }
  }else{
    const {id:listingId,version,botId,community,...body}=row
    const content=share?.template??body
    if(clean(content))detail.content=content
    else detail.problem='tplSensitive'
  }
  if(mode==='detail')return keep({target,revision},{detail})
  if(mode==='review'){
    check(!previous.command,'tplChanged')
    const {action}=req
    let input
    if(action==='publish'){
      check(mine && detail.content && sharing,'tplAccess')
      check(safe(req.summary),'tplSensitive')
      input=parse(k.ShareBotTemplateInput,{botId:id,fingerprint:info.fingerprint,summary:req.summary},'tplInput')
    }else if(action==='withdraw'){
      check(mine && detail.canWithdraw,'tplAccess')
      input={botId:id}
    }else if(action==='install'){
      check(tab==='catalog' && !row.botId && detail.content,'tplAccess')
      check(safe(req.name),'tplSensitive')
      input=parse(k.CreateBotFromTemplateInput,{templateId:id,version:row.version,name:req.name},'tplInput')
    }else{
      check(admin && (tab==='pending' && ['approve','reject'].includes(action) ||
        tab==='approved' && action==='reject'),'tplAccess')
      if(action==='reject')check(safe(req.reason),'tplSensitive')
      else check(detail.content,'tplSensitive')
      input=parse(k.ReviewBotTemplateShareInput,{id,decision:action,...(action==='reject'?{reason:req.reason}:{})},'tplInput')
    }
    return keep({target,revision,command:{action,input}},{detail,review:{action,name:input.name,summary:input.summary,reason:input.reason}})
  }
  check(mode==='apply' && previous.command,'tplChanged')
  const {action,input}=previous.command
  check(!state.abort.signal.aborted,'closed')
  let notice=action
  if(action==='publish'){
    check(detail.content,'tplChanged')
    const sent=parse(k.BotTemplateShareSchema,await rpc.bots.shareTemplate(input))
    const after=parse(k.BotTemplateSharingSchema,await rpc.bots.templateSharing({botId:id}))
    check(sent.status==='pending' && after.latest?.id===sent.id && equal(sent.template,
      parse(k.BotTemplateContentSchema,{...detail.content,summary:input.summary,apps:[]})),'invalid')
  }else if(action==='withdraw'){
    check((await rpc.bots.unshareTemplate(input))?.ok===true,'invalid')
    const after=parse(k.BotTemplateSharingSchema,await rpc.bots.templateSharing({botId:id}))
    check(!after.listed && !after.latest,'invalid')
  }else if(action==='install'){
    const result=await rpc.bots.createFromTemplate(input)
    check(result?.bot?.spaceId===space && text(result.bot.id) && typeof result.created==='boolean','invalid')
    const installed=(await entries()).find(t=>t.id===id)
    check(installed?.botId===result.bot.id,'invalid')
    if(!result.created)notice='existing'
  }else{
    const review=parse(k.BotTemplateShareSchema,await rpc.bots.reviewTemplateShare(input))
    check(review.id===id && review.status===(action==='approve'?'approved':'rejected') &&
      equal(review.template,row.template) && (action==='approve'||review.reason===input.reason),'invalid')
  }
  return keep({},{notice})
}
