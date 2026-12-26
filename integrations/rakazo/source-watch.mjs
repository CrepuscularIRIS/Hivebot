// Output watches reuse DS-Bot's check policy and scoped DSH tools. Commands
// run only after explicit review, without the desktop's HOME, env or network.
import {spawn} from 'node:child_process'
import {createHash} from 'node:crypto'
import {workspace} from './file-watch.mjs'

const reject=eventCode=>{throw Object.assign(Error('Review this watch source.'),{eventCode})}
const hash=text=>createHash('sha256').update(text).digest('hex')
const limit=1024*1024
const object=value=>value&&typeof value==='object'&&!Array.isArray(value)
function bounded(data,depth=0){
  if(depth>32)reject('output-data')
  if(data&&typeof data==='object')for(const [key,value] of Object.entries(data)){
    if(['__proto__','prototype','constructor'].includes(key))reject('output-data')
    bounded(value,depth+1)
  }
}
export function toolName(server,name){
  const raw='mcp__'+server+'__'+name
  const normalized=raw.replace(/[^A-Za-z0-9_-]/g,'_')
  if(normalized===raw&&raw.length<=64)return raw
  return normalized.slice(0,51)+'_'+hash(server+'\0'+name).slice(0,12)
}

export function runReadOnly(fd,command,signal){
  signal.throwIfAborted()
  const args=['--as=536870912','--cpu=10','--nofile=96','--core=0','--','/usr/bin/bwrap',
    '--unshare-all','--unshare-user','--disable-userns','--new-session','--die-with-parent','--clearenv',
    '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64',
    '--dev','/dev','--size','16777216','--tmpfs','/tmp','--ro-bind-fd','3','/work','--chdir','/work',
    '--setenv','HOME','/tmp','--setenv','PATH','/usr/bin:/bin','--setenv','LANG','C.UTF-8','--','/bin/sh','-c',command]
  return new Promise((resolve,fail)=>{
    const child=spawn('/usr/bin/prlimit',args,{env:{},cwd:'/',stdio:['ignore','pipe','ignore',fd]})
    const abort=()=>child.kill('SIGKILL')
    signal.addEventListener('abort',abort,{once:true})
    let bytes=0
    const chunks=[]
    child.stdout.on('data',buf=>{
      bytes+=buf.length
      if(bytes>limit)abort()
      else chunks.push(buf)
    })
    child.on('error',()=>fail(Object.assign(Error('Unavailable'),{eventCode:'output-command'})))
    child.once('close',code=>{
      signal.removeEventListener('abort',abort)
      if(signal.aborted||bytes>limit||code!==0){
        fail(Object.assign(Error('Command check failed'),{eventCode:signal.aborted?'output-time':bytes>limit?'output-size':'output-command'}))
      }else resolve(Buffer.concat(chunks).toString('utf8'))
    })
  })
}

export function outputWatch(rt,kit,rules,connect,stop,now){
  const time=()=>new Date(now())
  const signal=()=>AbortSignal.any([stop,AbortSignal.timeout(30000)])
  const revision=value=>kit.sha256(kit.stableStringify(value))
  const access=async(sid,req,guard,abort)=>{
    guard()
    try{return await rt.hiveWatchRunner(sid,req,abort,guard)}
    catch(e){if(e?.eventCode)throw e;reject(req.name?'output-call':'output-policy')}
  }
  async function tools(owner,sid,serverId,guard,binding){
    await rt.prepareHiveEvents?.(owner.botId,serverId)
    guard()
    const {client,source,authorized}=connect(owner,serverId,guard,binding)
    const visible=new Set(await access(sid,{list:true},authorized,signal()))
    const descriptors=await client.tools()
    const names=new Set(),choices=[]
    for(const item of descriptors){
      const name=item?.name,meta=item?.annotations
      if(!name||typeof name!=='string'||name.length>200||!source.config.serverName)continue
      const key=toolName(source.config.serverName,name)
      if(names.has(key))reject('output-changed')
      names.add(key)
      if(!visible.has(key)||client.clean(name)!==name||!object(item.inputSchema)||
          item.inputSchema.type!=='object'||item.batch||item.explicitApproval||item.execution?.taskSupport==='required'||
          meta?.readOnlyHint!==true||meta.destructiveHint===true||rules.toolRequiresApproval(name,true,true,false)||
          rules.watchToolRefusal({toolName:name,readOnly:true,rules:[]}))continue
      bounded(item.inputSchema)
      choices.push({name,key,signature:revision(item),required:item.inputSchema.required??[],
        fields:Object.keys(item.inputSchema.properties??{}).filter(k=>client.clean(k)===k).slice(0,30)})
    }
    authorized()
    return {choices,client,source,authorized}
  }
  function config(input,clean){
    bounded(input)
    if(!object(input)||!['command','tool'].includes(input.kind)||!Number.isInteger(input.everyMinutes))reject('output-input')
    const raw=JSON.stringify(input)
    if(Buffer.byteLength(raw)>20000||raw!==clean(raw)||/[\u202a-\u202e\u2066-\u2069]/u.test(raw))reject('output-input')
    const {kind,command,serverId,tool,args,track,filter,everyMinutes,zone}=input
    const types=kind==='command'?['command']:['tool','serverId','args','zone']
    if(Object.keys(input).some(k=>!['kind','track','filter','everyMinutes',...types].includes(k)))reject('output-input')
    if(kind==='tool'){
      if(!serverId||typeof serverId!=='string'||typeof zone!=='string'||!object(args)||
         Buffer.byteLength(JSON.stringify(args))>16384)reject('output-input')
      try{rules.resolveWatchArgs(args,time(),zone)}catch{reject('output-input')}
    }else if(typeof command!=='string'||command.includes('\0'))reject('output-input')
    const checked=kit.RoutineWatchSchema.safeParse(input)
    if(!checked.success||filter!==undefined&&(!track||!kit.RoutineEventFilterSchema.safeParse(filter).success))reject('output-input')
    return {kind,everyMinutes,...(kind==='tool'?{tool,serverId,args,zone}:{command:checked.data.command}),
      ...(track?{track:checked.data.track}:{}),...(filter?{filter:kit.RoutineEventFilterSchema.parse(filter)}:{})}
  }
  async function prepare(owner,sid,input,check,pin){
    const guard=()=>{check();stop.throwIfAborted()}
    const event=config(input,owner.clean)
    if(event.kind==='command'){
      const folder=await workspace(rt,owner,guard,pin?.revision)
      return {event,pin:{revision:folder.revision},label:folder.root,authorized:folder.authorized,
        run:async()=>{
          const abort=signal()
          await access(sid,{command:event.command},folder.authorized,abort)
          return owner.clean(await folder.withRoot(fd=>runReadOnly(fd,event.command,abort)))
        }}
    }
    const {choices,source,client,authorized}=await tools(owner,sid,event.serverId,guard,pin?.revision)
    const row=choices.find(row=>row.name===event.tool)
    if(!row||pin&&pin.signature!==row.signature)reject('output-changed')
    if(!Array.isArray(row.required)||row.required.some(k=>!Object.hasOwn(event.args,k))||
       client.clean(JSON.stringify(event))!==JSON.stringify(event))reject('output-input')
    return {event,pin:{signature:row.signature,revision:source.revision},label:owner.clean(source.name),authorized,
      run:async()=>{
        const args=rules.resolveWatchArgs(event.args,time(),event.zone)
        const data=await access(sid,{name:row.key,args},authorized,signal())
        authorized()
        if(data?.isError||data?.error!=null||data===undefined)reject('output-call')
        bounded(data)
        if(Buffer.byteLength(JSON.stringify(data))>limit)reject('output-size')
        return client.payload(data)
      }}
  }
  async function inspect(plan,previous){
    const {event,authorized}=plan
    authorized()
    const raw=await plan.run()
    authorized()
    let reading
    try{
      if(event.track)reading=kit.readItems(raw,event.track)
      else{
        const text=event.kind==='command'?raw:kit.toolResultText(raw)
        const value=text.trim()
        reading={fingerprint:kit.sha256(event.kind==='command'?raw:kit.stableStringify(raw)),
          detail:value.length>1500?value.slice(0,1500)+'…':value||null}
      }
      return kit.compareReading(previous,reading,time(),event.filter)
    }catch{reject('output-data')}
  }
  return {tools,prepare,inspect}
}
