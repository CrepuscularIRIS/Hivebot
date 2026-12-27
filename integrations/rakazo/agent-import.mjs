// Local desktop only. Hold canonical selections in the host until reviewed.
// No supplied connection, tool, URL, folder, model or permission is adopted.
import {createHash,randomUUID} from 'node:crypto'
import {createRequire} from 'node:module'
import {join} from 'node:path'
import {mkdir,mkdtemp,writeFile,rm} from 'node:fs/promises'
import {templateKey} from './bot-templates.mjs'

const kit=createRequire(import.meta.url)('./upstream/page-kit/agent-import.cjs')
const previews=new WeakMap()
const max=4_000_000
const hash=value=>createHash('sha256').update(JSON.stringify(value)).digest('hex')
const refuse=()=>{throw Object.assign(Error('Review your import again.'),{code:'bot/refused'})}
const sensitive=text=>kit.looksLikeCredential(text)||/\b(?:password|passwd|secret|token|api[_-]?key|authorization)\b["']?\s*[:=]\s*\S+|DSH_SECRET_|BEGIN [\w ]*PRIVATE KEY/i.test(text)
const clean=text=>typeof text==='string'&&!sensitive(text)&&!text.includes('\0')
function clock(record){
  const parts=record.expression.split(' ')
  if(parts.length===5&&/^\d+$/.test(parts[0])&&/^\d+$/.test(parts[1]))
    return parts[1].padStart(2,'0')+':'+parts[0].padStart(2,'0')+' '+record.timeZone
  return record.expression+' '+record.timeZone
}
const limits={...kit.AGENT_IMPORT_ARCHIVE_LIMITS,archiveBytes:max,entries:1000,inflatedBytes:16_000_000,retainedBytes:8_000_000}
const exported=(path,content)=>kit.parseAgentImport([{path,content}])
const rakazo=doc=>({plan:exported('rakazo-bot-export.json',JSON.stringify(doc)),extra:doc.leftOut??[],schedules:doc.routines})

async function parse({files=[],archive,origin}){
  if(!Array.isArray(files)||files.length>500||JSON.stringify(files).length>max*2)refuse()
  if(files.some(f=>!clean(f.path)||f.path.length>512||typeof f.content!=='string'))refuse()
  if(archive!==undefined&&(files.length||typeof archive!=='string'||archive.length>5_333_336))refuse()
  if(files.reduce((bytes,f)=>bytes+Buffer.byteLength(f.content),0)>max)refuse()
  const zip=archive?Buffer.from(archive,'base64'):null
  if(zip)kit.openAgentImportArchive(zip,limits,{findHome:false,keepTexts:false,keepUnsupported:true})
  if(origin==='rakazo'){
    if(files.length>100)refuse()
    const docs=zip?(await kit.readRakazoBotArchive(zip,{bytes:max})).map(row=>row.exported):
      files.map(f=>kit.readRakazoBotExport(f.content))
    if(docs.length>100||docs.some(doc=>!doc))refuse()
    return {rows:docs.map(rakazo)}
  }
  if(origin==='grok'){
    if(!zip&&files.length!==1)refuse()
    const {bots,groups}=zip?kit.readGrokBotArchive(zip,limits):kit.parseGrokBotBundle(files[0].content)
    if(bots.length>100||groups.length>100)refuse()
    const refs=bots.map(({name,exportId},i)=>({id:String(i),name,exportId}))
    return {rows:bots.map(bot=>({plan:exported('grok-bot-export.json',kit.grokBotExportJson(bot)),bot})),
      groups:kit.resolveGrokBotGroups(groups,refs,new Map(refs.map(row=>[row.id,row])))}
  }
  if(origin==='document'&&!zip&&files.length===1)
    return {rows:[{plan:exported('reply.md',files[0].content)}]}
  if(origin!=='folder')refuse()
  // Allow only the original agent documents and SKILL.md. Never read auth or
  // provider configuration into the plan, or install executable skill files.
  const byPath=new Map(files.map(f=>[f.path,f.content]))
  const source=zip?kit.openAgentImportArchive(zip,limits):{paths:[...byPath.keys()],read:p=>byPath.get(p)}
  const paths=source.paths.filter(path=>/\.md$/i.test(path)&&!kit.isCredentialWorkspacePath(path))
  const {entries}=await kit.chooseAgentImportFiles(paths,source.read,{includeSecrets:false,size:source.size})
  const upload=kit.agentImportUpload(entries,{includeSecrets:false})
  return {rows:[{plan:kit.parseAgentImport(upload)}]}
}

function safeFile(path){
  return clean(path)&&kit.isSafeWorkspaceImportPath(path)===path&&!kit.isCredentialWorkspacePath(path)&&
    /\.(md|txt|csv|json)$/i.test(path)&&!/(^|\/)(agents|claude|gemini|skill)\.md$/i.test(path)&&
    path.split('/').every(part=>/^[\p{L}\p{N}_-][\p{L}\p{N}_. -]{0,119}$/u.test(part)&&
      !/[ .]$/.test(part)&&!/^(con|prn|aux|nul|com\d|lpt\d)(\.|$)/i.test(part))
}
async function review(rt,input){
  const {rows,groups=[]}=await parse(input)
  if(!rows.length||rows.length>100||JSON.stringify(rows).length>max*5)refuse()
  const taken=new Set(rt.capabilityLibraryView().map(c=>c.name))
  const names=new Set(Object.values(rt.state.bots).map(b=>b.name.toLowerCase()))
  const zone=Intl.DateTimeFormat().resolvedOptions().timeZone
  const {createCronScheduleRecord}=await import('@deepseek-ai/dsh-schedule')
  const results=rows.map(({plan:p,bot,extra=[],schedules=[]},i)=>{
    if(p.error||!clean(p.suggestedName)||!clean(p.suggestedDescription))refuse()
    const disabled=new Set(kit.agentImportUncheckedByDefault(p))
    const items=[]
    let skipped=p.skipped.length+extra.length+p.mcpServers.length+p.apiKeys.length+(p.model?1:0)
    const add=(kind,row,data,title=row.title,text=row.content)=>{
      if(!clean(title)||!clean(text)||row.containsKey||!text.trim()){skipped++;return}
      items.push({id:String(items.length),kind,title,text,data,checked:!disabled.has(row.id)&&!['file','skill'].includes(kind)})
    }
    for(const row of p.instructions)add('instructions',row,row)
    for(const row of p.memory){
      const entries=row.content.split(/\r?\n/).map(line=>line.replace(/^\s*[-*]\s+/,'').trim()).filter(Boolean)
      if(!entries.length||entries.length>100||!entries.every(rt.validImportMemory)){skipped++;continue}
      add('memory',row,entries)
    }
    for(const row of p.skills){
      const skill=kit.parseSkillMd(row.content)
      if(skill.error||!clean(skill.body)||!clean(skill.description)||!skill.body.trim()||row.status.kind==='unsupported'||row.warnings.length){skipped++;continue}
      const stem=skill.name.slice(0,28).replace(/-+$/,'')
      if(!/^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/.test(stem)){skipped++;continue}
      let name=stem
      for(let n=2;taken.has(name)||!rt.validImportSkill(name);n++){
        if(n>999)refuse()
        name=stem+'-'+n
      }
      taken.add(name)
      add('skill',row,{name,content:skill.body,description:skill.description},name)
    }
    for(const row of p.workspaceFiles??[]){
      if(!safeFile(row.path)||!rt.teamFolder?.()){skipped++;continue}
      add('file',row,{path:row.path,content:row.content})
    }
    const tasks=[...(bot?.routines??[])]
    for(const [index,routine] of schedules.entries()){
      if(!routine.prompt.trim()||!kit.rakazoRoutineSchedulable(routine))continue
      if(routine.crons.length+tasks.length>500)refuse()
      for(const cron of routine.crons)tasks.push({name:kit.rakazoRoutineName(routine,index),trigger:'schedule',
        cron,instruction:routine.prompt,timeZone:routine.timezone})
    }
    if(tasks.length>500)refuse()
    for(const r of tasks){
      const trigger=kit.grokRoutineTrigger(r,kit.NO_OPTIONAL_ROUTINE_TRIGGERS)
      if(trigger?.kind!=='schedule'){skipped++;continue}
      try{
        const record=createCronScheduleRecord('template-'+randomUUID(),r.instruction,
          {expression:trigger.cron,time_zone:r.timeZone||zone},Date.now(),r.name)
        add('task',r,record,r.name+' · '+clock(record),[record.expression,record.timeZone,'·',r.instruction].join(' '))
      }catch{skipped++}
    }
    const manual=(bot?.apps??[]).map(a=>a.name).filter(clean)
    if(items.length>500)refuse()
    skipped+=p.routines.length+(bot?0:p.leftovers.length)
    const stem=(p.suggestedName.trim()||'Bot').slice(0,36)
    let name=stem
    for(let n=2;names.has(name.toLowerCase());n++)name=stem+' '+n
    names.add(name.toLowerCase())
    return {id:String(i),name,source:p.source,role:p.suggestedDescription.slice(0,24),items,skipped,manual}
  })
  const teams=groups.map((g,i)=>({id:String(i),name:clean(g.name)?g.name:'…',members:g.matchedRowIds,
    ready:clean(g.name)&&g.name.length<=60&&g.status==='ready'&&g.matchedRowIds.length>=2&&!g.missingMembers.length&&!g.ambiguousMembers.length}))
  if(JSON.stringify(results).length>max*4||!results.some(r=>r.items.length))refuse()
  const token=randomUUID(),state=rt.state
  const expires=Date.now()+600000
  const timer=setTimeout(()=>{if(previews.get(rt)?.token===token)previews.delete(rt)},600000)
  timer.unref()
  previews.set(rt,{token,state,rows:results,groups:teams,expires,folder:rt.teamFolder?.(),key:hash(input)})
  return {token,groups:teams,rows:results.map(row=>({...row,items:row.items.map(({data,...view})=>view)}))}
}

async function saveMember(rt,bot,{lease,check,items,key,manual,source}){
  const {state}=rt
  const skills=items.filter(r=>r.kind==='skill').map(r=>r.data)
  const now=Date.now(),library=state.capabilities.items
  const drafts=items.filter(r=>r.kind==='task').map(({data})=>({...data,id:'template-'+randomUUID(),botId:bot.id,updatedAt:new Date(now).toISOString()}))
  const additions=Object.fromEntries(skills.map(s=>[s.name,{...s,kind:'skill',createdBy:null,createdAt:now,updatedAt:now}]))
  bot.capabilities=skills.map(s=>s.name)
  bot.hiveImport={key,source,manual,skills:bot.capabilities}
  function beforeCommit(){
    check()
    if(state.bots[bot.id]||library!==state.capabilities.items||
      skills.some(s=>Object.hasOwn(library,s.name)||rt.capabilityLibraryView().some(c=>c.name===s.name)))refuse()
  }
  function commit(){
    state.bots[bot.id]=bot
    Object.assign(library,additions)
    state.hiveTemplateTasks={...state.hiveTemplateTasks,...Object.fromEntries(drafts.map(t=>[t.id,t]))}
  }
  await rt.save({required:true,syncRename:true,lease,beforeCommit,commit,stage(){
    beforeCommit()
    const old=state.hiveTemplateTasks
    commit()
    return ()=>{
      delete state.bots[bot.id]
      for(const s of skills)delete library[s.name]
      state.hiveTemplateTasks=old
    }
  }})
}

async function member(rt,row,items,name,options){
  const {source,manual,role}=row
  const {key,check}=options
  check()
  let bot=Object.values(rt.state.bots).find(b=>b.hiveImport?.key===key)
  if(bot?.hiveArchive)refuse()
  if(!bot){
    const instructions=kit.importedInstructions(source,items.filter(r=>r.kind==='instructions').map(r=>r.data))
    const files=items.filter(r=>r.kind==='file')
    let workDir
    try{
      if(files.length){
        workDir=await mkdtemp(join(rt.teamFolder(),'import-'))
        for(const {data} of files){
          check()
          const parts=data.path.split('/'),file=parts.pop()
          const parent=join(workDir,...parts)
          await mkdir(parent,{recursive:true,mode:0o700})
          await writeFile(join(parent,file),data.content,{flag:'wx',mode:0o600})
        }
      }
      check()
      const publish=created=>saveMember(rt,created,{...options,source,items,manual})
      bot=await rt.createBot({name,role,instructions,workDir,[templateKey]:{publish}})
    }catch(error){
      if(workDir&&!Object.values(rt.state.bots).some(b=>b.workDir===workDir))
        await rm(workDir,{recursive:true,force:true})
      throw error
    }
  }
  for(const item of items)if(item.kind==='memory')for(const text of item.data){
    check()
    await rt.importOwnMemory(bot.id,text)
  }
  return {id:bot.id,name:bot.name}
}
function pick(list,ids){
  if(!Array.isArray(ids)||new Set(ids).size!==ids.length)refuse()
  const selected=list.filter(row=>ids.includes(row.id))
  if(selected.length!==ids.length)refuse()
  return selected
}
async function apply(rt,{token,selection,groups=[]}){
  const plan=previews.get(rt)
  if(!plan||plan.token!==token||plan.expires<=Date.now()||!Array.isArray(selection)||!selection.length)refuse()
  const lease=rt.teamWriteLease()
  const check=()=>{
    rt.assertTeamWriteLease(lease)
    if(rt.readOnly()!=null||rt.state!==plan.state||rt.teamFolder?.()!==plan.folder)refuse()
  }
  check()
  const rows=pick(plan.rows,selection.map(r=>r.id)).map(row=>{
    const input=selection.find(s=>s.id===row.id)
    if(!clean(input.name)||!input.name.trim()||input.name.length>40)refuse()
    const items=pick(row.items,input.items)
    if(!items.length)refuse()
    return {row,items,name:input.name.trim(),key:hash([plan.key,row.id,items.map(i=>i.id)])}
  })
  if(new Set(rows.map(r=>r.name.toLowerCase())).size!==rows.length)refuse()
  const teams=pick(plan.groups,groups)
  if(teams.some(g=>!g.ready||!g.members.every(id=>rows.some(r=>r.row.id===id))))refuse()
  // Once a row was saved, resubmission may only resume its original selection.
  if(rows.some(({row,key})=>row.committed&&row.committed!==key))refuse()
  const results=new Map(),rooms=[]
  for(const {row,items,name,key} of rows){
    try{results.set(row.id,await member(rt,row,items,name,{check,lease,key}))}
    catch{return {bots:[...results.values()],rooms,failed:name}}
    finally{if(Object.values(rt.state.bots).some(b=>b.hiveImport?.key===key))row.committed=key}
  }
  for(const group of teams){
    try{
      check()
      const members=group.members.map(id=>results.get(id).id)
      const existing=Object.values(rt.state.rooms).find(r=>r.name===group.name&&
        r.members.length===members.length&&members.every(id=>r.members.includes(id)))
      const room=existing??await rt.createRoom({members,name:group.name})
      rooms.push({id:room.id,name:room.name})
    }catch{return {bots:[...results.values()],rooms,failed:group.name}}
  }
  return {bots:[...results.values()],rooms}
}
export async function agentImport(rt,body){
  if(body.action==='prompt')return body.origin==='grok'?kit.GROK_BOT_EXPORT_PROMPT:kit.AGENT_IMPORT_PROMPT
  if(body.action==='commit')return rt.templateMutation(()=>apply(rt,body))
  if(body.action!=='preview')refuse()
  try{return await review(rt,body)}catch{refuse()}
}
