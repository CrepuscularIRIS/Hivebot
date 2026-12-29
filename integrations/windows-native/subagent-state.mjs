// DSH emits an epoch for each activation, including resumes of the same child.
// Keep only timing and outcome. Session ownership always comes from DS Bot.
const outcomes = new Map([
  ['completed','done'], ['aborted','stopped'], ['interrupted','stopped'],
  ['error','failed'], ['max-tokens','limit'],
])
export function subagentState(rt) {
  const epochs = new Map()
  rt.ctx?.on?.('subagent/start', ({id,parentSessionId,runId}={})=>{
    if (!id || !runId || !parentSessionId) return
    epochs.delete(id)
    epochs.set(id,{parentSessionId,runId,start:Date.now()})
    if (epochs.size>512) epochs.delete(epochs.keys().next().value)
  })
  rt.ctx?.on?.('subagent/end', ({id,parentSessionId,runId,stopReason}={})=>{
    const epoch=epochs.get(id)
    if (!epoch || epoch.runId!==runId || epoch.parentSessionId!==parentSessionId || epoch.end!=null) return
    epoch.end=Date.now()
    epoch.outcome=outcomes.get(stopReason)??'interrupted'
  })
  async function describe(row,signal) {
    signal.throwIfAborted()
    const {id,parentId,mode,depth}=row
    const meta={id,parentId,mode,depth,title:String(row.title).slice(0,150),name:row.agentName?.slice(0,64)}
    if (row.external) return {...meta,status:'external'}
    if (!row.transcriptAvailable || !['one-shot','continuable'].includes(mode)) return {...meta,status:'unavailable'}
    const epoch=epochs.get(id)
    if (epoch?.parentSessionId===parentId && (epoch.end==null)===(row.status==='running')) {
      return {...meta,status:epoch.outcome??'running',ms:Math.max(0,(epoch.end??Date.now())-epoch.start),open:true}
    }
    // After a restart a non-resident child is not necessarily a successful one.
    // Read durable projections without reopening the child or reading its messages.
    // An expired child must not take down unrelated rows in the same poll.
    try {
      const observed=await rt.observeSession?.(id,obs=>{
        if (obs.header?.origin!=='subagent'||obs.header.parentSession!==parentId) return
        const timing=obs.projections?.values?.subagentTiming
        const status=row.status==='running'?'running':timing?.lastTurnCompleted===true?'done':
          timing?.lastTurnCompleted===false?'interrupted':'inactive'
        return {...meta,status,ms:timing?.settledMs,open:true}
      },{signal})
      if (observed) return observed
    } catch (error) {
      signal.throwIfAborted()
      if (error?.name==='AbortError') throw error
    }
    return {...meta,status:'unavailable'}
  }
  return async ({sessionId,descendants},signal)=>{
    const owner=rt.agentOf(sessionId)
    if (!owner) throw Error('Session unavailable')
    const rows=[]
    for (let i=0;i<descendants.length;i+=4) {
      rows.push(...await Promise.all(descendants.slice(i,i+4).map(row=>describe(row,signal))))
    }
    signal.throwIfAborted()
    if (rt.agentOf(sessionId)!==owner) throw Error('Session changed')
    return {sessionId,rows}
  }
}
