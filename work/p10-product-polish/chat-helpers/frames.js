// Test only. Augment the real private DM snapshot and simulate child streams.
({parent,restarted})=>{
  const original=window.fetch
  const catalog=[
    ['sandbox-1','Mira','Review delivery notes','completed'],
    ['sandbox-2','Alex','Check offline documentation','error'],
    ['sandbox-3','June','Compare launch options',restarted?'aborted':null],
  ].map(([id,name,label,reason])=>({id,name,label,mode:'continuable',reason}))
  const encode=frame=>new TextEncoder().encode('event: frame\ndata: '+JSON.stringify(frame)+'\n\n')
  window.attempts=[]
  window.snapshots=0
  window.fetch=async function(url,init){
    const u=new URL(url,location.href)
    if(u.pathname.endsWith('/api/bot')&&init?.body){
      const {endpoint,payload}=JSON.parse(init.body)
      if(endpoint==='stop-subagent'){
        window.attempts.push(payload)
        return Response.json({ok:true,value:window.attempts.length>1})
      }
    }
    if(!u.pathname.endsWith('/api/bot/session'))return original.apply(this,arguments)
    const id=u.searchParams.get('id')
    const child=catalog.find(c=>c.id===id)
    if(child&&u.searchParams.get('parent')===parent){
      const events=[]
      const add=(type,data={})=>events.push({type,seq:events.length+1,time:Date.now(),data:{turn:1,...data}})
      add('turn/start')
      add('tool/call',{name:'read_file',callId:'a'})
      add('tool/call',{name:'read_file',callId:'b'})
      add('assistant/message',{message:{role:'assistant',content:[
        {type:'reasoning',text:'hidden fixture'},
        {type:'text',text:id==='sandbox-1'?'**Ready** for delivery.':'Checking the second option.'}]}})
      if(child.reason)add('turn/end',{reason:{kind:child.reason}})
      const body=new ReadableStream({start(controller){
        controller.enqueue(encode({type:'snapshot',header:{id,origin:'subagent',parentSession:parent},
          cursor:events.length,records:events.map(event=>({event})),hasMore:false}))
        if(id==='sandbox-3')window.confirmEnd=()=>{
          add('turn/end',{reason:{kind:'aborted'}})
          controller.enqueue(encode({type:'event',event:events.at(-1)}))
        }
        init.signal.addEventListener('abort',()=>{try{controller.close()}catch{}},{once:true})
      }})
      return new Response(body,{headers:{'Content-Type':'text/event-stream'}})
    }
    if(id!==parent)return original.apply(this,arguments)
    u.searchParams.delete('after')
    const response=await original.call(this,u,init)
    let buf=''
    const body=response.body.pipeThrough(new TextDecoderStream()).pipeThrough(new TransformStream({
      transform(str,controller){
        buf+=str
        const parts=buf.split('\n')
        buf=parts.pop()
        for(let line of parts){
          if(line.startsWith('data:')){
            const data=JSON.parse(line.slice(5))
            if(data.type==='snapshot'){
              window.snapshots++
              data.projections??={}
              data.projections.values??={}
              data.projections.values.subagentCatalog=catalog.map(({reason,...item})=>item)
              line='data: '+JSON.stringify(data)
            }
          }
          controller.enqueue(line+'\n')
        }
      }
    })).pipeThrough(new TextEncoderStream())
    return new Response(body,{headers:response.headers})
  }
}
