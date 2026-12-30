// Search only explicit, visible assignments. Neither the default model nor
// a past response identifies which provider a member will use next.
export function withMembers(models,bots){
  const members=new Map()
  for(const bot of bots??[]){
    if(!bot.model||!bot.name||bot.archived||bot.hiveArchive||bot.private)continue
    const names=members.get(bot.model)??new Set()
    names.add(bot.name)
    members.set(bot.model,names)
  }
  return (models??[]).map(model=>({...model,hiveMembers:[...(members.get(model.ref)??[])].join(' · ')}))
}

export function delegationMark(status) {
  switch(status){
    case 'done': return 'done'
    case 'failed': return 'failed'
    case 'paused': case 'needs_verification': return 'alert'
    case 'waiting': case 'queued': case 'stopping': return 'waiting'
    case 'running': return 'working'
    default: return 'idle'
  }
}

// Only use the host's public, bounded room projection. A finished job is
// distinct from a result the viewer can actually navigate to.
export function summarize(entries) {
  const counts = {done:0,active:0,attention:0,stopped:0}
  const results = []
  for (const entry of entries) {
    switch (entry.status) {
      case 'done':
        counts.done++
        if (Number.isSafeInteger(entry.resultSeq) && entry.resultSeq>=0) results.push(entry)
        break
      case 'stopped': counts.stopped++; break
      case 'queued': case 'running': case 'waiting': case 'stopping': counts.active++; break
      default: counts.attention++
    }
  }
  return {counts,results}
}
