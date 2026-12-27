// DS-Bot owns endpoint selection and credentials. No URL or HTTP headers are
// accepted from a task, an agent, a response, or the renderer.
const problem=code=>{throw Object.assign(new Error('MCP events unavailable'),{eventCode:code})}
export function eventSource(config,redact,signal,check,kit,request=fetch){
  const {url,headers={}}=config
  const endpoint=new URL(url)
  if(endpoint.username||endpoint.password||endpoint.hash||
    !(endpoint.protocol==='https:'||(endpoint.protocol==='http:'&&['127.0.0.1','[::1]'].includes(endpoint.hostname))))problem('permission')
  const auth=new Headers(headers)
  for(const key of auth.keys())if(/^(?:host|connection|content-length|transfer-encoding|proxy-.*|mcp-.*|cookie|origin|referer|upgrade)$/i.test(key))problem('permission')
  const secrets=[...(config.secrets??[]),...auth.values(),...endpoint.searchParams.values()].flatMap(value=>[value,value.replace(/^Bearer +/i,'')]).filter(Boolean)
  const clean=text=>{
    let safe=redact(text)
    for(const secret of secrets)if(safe.includes(secret))safe=safe.replaceAll(secret,'[redacted]')
    return safe
  }
  const payload=(value,depth=0)=>{
    if(depth>32)return '[redacted]'
    if(typeof value==='string')return clean(value)
    if(!value||typeof value!=='object')return value
    if(Array.isArray(value))return value.map(v=>payload(v,depth+1))
    return Object.fromEntries(Object.entries(value).map(([key,v])=>[clean(key),
      /token|credential|secret|authorization|cookie|passw|api[._-]?key/i.test(key)?'[redacted]':payload(v,depth+1)]))
  }
  const client=new kit.EventProtocol(async(extra,body)=>{
    check()
    const all=new Headers(auth)
    for(const [name,value] of Object.entries(extra))all.set(name,value)
    return request(endpoint,{method:'POST',headers:all,body,redirect:'error',signal})
  },signal)
  let types
  async function catalog(){
    types??=await kit.pollTypes(client)
    const rows=types.map(({name,title,inputSchema:schema})=>{
      const argumentNames=Object.keys(schema.properties??{})
      return {name,title,argumentNames,argumentFields:kit.argumentFields(schema.properties),
        requiredArguments:schema.required??[],acceptsArguments:!!schema.required?.length||kit.acceptsArguments(schema,argumentNames)}
    })
    const parsed=kit.McpRoutineEventTypeSchema.array().safeParse(rows)
    if(!parsed.success||clean(JSON.stringify(rows))!==JSON.stringify(rows))problem('invalid')
    check()
    return parsed.data
  }
  async function poll(event,previous,revision){
    const matches=await catalog()
    const row=matches.find(row=>row.name===event.name)
    if(!row)problem('missing')
    const args=event.arguments
    if(row.requiredArguments.some(key=>!Object.hasOwn(args,key)))problem('arguments')
    const descriptor=types.find(type=>type.name===event.name)
    const routing=kit.mcpArgumentHeaders(kit.mcpHeaderParams(descriptor.inputSchema),args)
    if(!routing)problem('arguments')
    const cursor=previous?.revision===revision?previous.cursor:null
    const body=await client.send('events/poll',{name:event.name,arguments:args,cursor,
      maxEvents:kit.MAX_EVENTS_PER_POLL,maxAgeMs:2*86400000},routing)
    const parsed=kit.eventPoll.safeParse(body)
    if(!parsed.success||parsed.data.events.some(item=>item.name!==event.name))problem('invalid')
    check()
    const result=parsed.data
    return {revision,cursor:result.cursor??null,truncated:cursor!==null&&result.truncated===true,
      nextPollMs:result.hasMore?0:Math.min(result.nextPollMs??0,86400000),
      events:result.events.map(({eventId,timestamp,data})=>({eventId,timestamp,data:JSON.stringify(payload(data))}))}
  }
  // Only metadata travels on this protocol. Calls must go through the
  // agent's scoped DS-Bot check-script bindings and DSH execution pipeline.
  async function tools(){
    const rows=[],seen=new Set()
    let cursor
    do{
      check()
      const result=await client.send('tools/list',cursor?{cursor}:{})
      check()
      if(!Array.isArray(result?.tools)||rows.length+result.tools.length>512)problem('invalid')
      rows.push(...result.tools)
      cursor=result.nextCursor
      if(cursor&&(typeof cursor!=='string'||cursor.length>4096||seen.has(cursor)||seen.size>=15))problem('invalid')
      seen.add(cursor)
    }while(cursor)
    return rows
  }
  return {catalog,poll,tools,clean,payload}
}
