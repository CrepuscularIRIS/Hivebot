// A tool returning an id or a model claiming success is not a child turn boundary.
export function directHelpers(parent,catalog){
  const seen=new Set([parent])
  return catalog.filter(({childSessionId:id,mode})=>{
    if(!id||seen.has(id)||!['continuable','one-shot'].includes(mode))return false
    seen.add(id)
    return true
  })
}

export function childSummary(log,parent,id,kit){
  const header=log?.header
  if(header?.id!==id||header.parentSession!==parent||header.origin!=='subagent')return null
  let turn,reason,progress='',result='',tools=new Map()
  for(const {type,data} of log.events){
    if(!Number.isSafeInteger(data?.turn))continue
    if(type==='turn/start'||turn===undefined||data.turn>turn){
      turn=data.turn
      reason=null
      progress=result=''
      tools=new Map()
    }
    if(data.turn!==turn)continue
    if(type==='turn/end'){
      reason=data.reason?.kind||'unknown'
    }else if(type==='assistant/message'&&Array.isArray(data.message?.content)){
      // Never expose tool arguments, results, reasoning, diagnostics or media.
      const blocks=data.message.content
      const body=blocks.filter(x=>x?.type==='text'&&typeof x.text==='string')
        .map(x=>x.text).join('\n').trim().slice(0,12000)
      if(body)progress=body
      result=blocks.some(x=>['tool-call','tool_use'].includes(x?.type))?'':body
    }else if(type==='tool/call'||type==='tool/ptc-dispatch-start'){
      const name=data.name??data.toolName
      if(typeof name==='string'&&/^[a-zA-Z0-9_.:-]{1,80}$/.test(name))tools.set(name,(tools.get(name)??0)+1)
    }
  }
  const state=turn===undefined?'unknown':reason==='completed'?'completed'
    :reason==='aborted'?'stopped':!reason?'running':reason==='unknown'?'unknown':'failed'
  const card=kit.helperCardState({status:state==='stopped'?'failed':state,
    result:state==='stopped'?kit.STOPPED_HELPER_RESULT:state==='completed'?result:'',
    progress:state==='running'?progress:''})
  return {turn,state:card.stopped?'stopped':card.failed?'failed':state,body:card.body,tools:[...tools]}
}
