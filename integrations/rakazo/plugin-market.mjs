import {randomUUID,createHash} from 'node:crypto'
import {checkedFiles} from './skill-resources.mjs'
import kit from './upstream/page-kit/plugin-market.cjs'

const pin='ed5775f18219387c9f31d97cae4e241a1c96ea2e'
const key=value=>createHash('sha256').update(value).digest('hex')
const own=(obj,k)=>Object.hasOwn(obj,k)?obj[k]:undefined
// DS Bot reverts the staged write before saving and applies it again after
// publication. Restoring a removed entry can change only its insertion order.
// Keep each full record and its ordered fields in the revision.
const snapshot=items=>key(JSON.stringify(Object.keys(items).sort().map(name=>[name,items[name]])))
const fail=reason=>{throw Object.assign(Error('Plugin request declined.'),{market:reason})}
const parts=['skills','connector']
const offline=new Map(Object.entries(kit.examples).map(([id,files])=>{
  const source='example:'+id
  const item=kit.parsePluginDirectory({files,resolvedSha:pin})
  return [source,{item,entry:{name:item.name,displayName:kit.pluginDisplayName(id),id:source,registry:'Rakazo',
    source,domains:[],description:item.description,keywords:item.keywords,category:null,skillCount:item.skills.length,
    hasConnector:!!item.mcpServers.length}}]
}))

// No login cookies, GitHub tokens, custom headers, redirects or arbitrary origins.
export async function githubText(url,maxBytes,signal){
  const u=new URL(url)
  const api=u.origin==='https://api.github.com'&&/^\/repos\/[^/]+\/[^/]+\/(?:commits|git\/trees\/(?:HEAD|[a-f0-9]{40}))$/.test(u.pathname)
  if(!(api||u.origin==='https://raw.githubusercontent.com')||u.username||u.password||u.hash)fail('source')
  const response=await fetch(u,{redirect:'error',credentials:'omit',signal:AbortSignal.any(
    [AbortSignal.timeout(15000),signal].filter(Boolean))})
  if(!response.ok){await response.body?.cancel();throw Error('HTTP '+response.status)}
  const {text,truncated}=await kit.readBoundedText(response,Math.min(maxBytes,8_000_000))
  if(truncated)fail('large')
  return text
}

function installs(items){
  const bySource=new Map()
  for(const item of Object.values(items)){
    const meta=item.hivePackage
    if(!meta)continue
    if(!bySource.has(meta.source))bySource.set(meta.source,{...meta,parts:[],names:[]})
    const entry=bySource.get(meta.source)
    entry.names.push(item.name)
    if(!entry.parts.includes(meta.part))entry.parts.push(meta.part)
  }
  return [...bySource.values()]
}
function componentName(raw){
  const name=raw.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')
  if(!name)fail('format')
  const safe=/^[a-z]/.test(name)&&name!=='github'?name:'plugin-'+name
  return safe.length<=32?safe:safe.slice(0,22).replace(/-+$/,'')+'-'+key(raw).slice(0,8)
}
function serverInput(server){
  // Unsupported transports/credentials are reported, never silently activated.
  const url=new URL(server.endpoint)
  if(server.transport!=='streamable_http'||url.protocol!=='https:'||url.username||url.password||
    url.hash||url.search||url.port||!url.hostname.includes('.')||/[^a-z0-9.-]|\.(?:local|localhost|internal|lan|\d+)$/i.test(url.hostname)||
    Object.keys(server.headers).length||/DSH_SECRET_|secret-ref:|\$/i.test(decodeURIComponent(url.href)))return
  return {kind:'mcp',name:componentName(server.name),url:url.href,transport:'streamable-http',headers:{}}
}

function inspect(plugin,source,fetchSource){
  const dto=kit.pluginPreviewDto(plugin)
  const skipped=[...dto.skipped.map(s=>s.name),...(dto.builtinNames??[])]
  const definitions=[]
  for(const skill of plugin.skills){
    const parsed=kit.parseSkillMd(skill.content)
    if(!parsed.body){skipped.push(skill.name);continue}
    const def={kind:'skill',name:componentName(skill.name),content:parsed.body,description:skill.description}
    if(skill.files){
      try{checkedFiles(skill.files)}catch{skipped.push(skill.name);continue}
      def.hiveResources={document:skill.content,files:skill.files}
    }
    definitions.push(def)
  }
  for(const server of plugin.mcpServers){
    const input=serverInput(server)
    if(input)definitions.push(input)
    else skipped.push(server.name)
  }
  if(definitions.length>100||Buffer.byteLength(JSON.stringify(definitions))>2_000_000)fail('large')
  if(new Set(definitions.map(s=>s.name)).size!==definitions.length)fail('conflict')
  const meta={source,fetchSource,name:dto.name,version:dto.version,sha:dto.resolvedSha,digest:dto.digest}
  const preview={...meta,author:dto.author,license:dto.license,description:dto.description,
    skipped:skipped.map(x=>String(x??'unknown').slice(0,120)),components:definitions.map(d=>({
      files:Object.keys(d.hiveResources?.files??{}).sort(),name:d.name,part:d.kind==='mcp'?'connector':'skills',description:d.kind==='skill'?d.description:d.url}))}
  return {definitions,meta,preview}
}

export function marketHost(rt,{library,build,commit,serialize,reconcile,read=githubText,directoryFetch=globalThis.fetch}){
  // Browse from the index and file tree. Fetch individual plugin manifests
  // during preview only, leaving the shared deadline for actual MCP configs.
  const newCatalog=()=>{
    let incomplete=false
    const market=kit.createPluginMarketplace(async(url,...args)=>{
      if(/\/\.(cursor|grok)-plugin\/plugin\.json$/.test(url))return '{}'
      try{return await read(url,...args)}catch(err){incomplete=true;throw err}
    })
    return {market,get incomplete(){return incomplete}}
  }
  let catalog=newCatalog()
  const pending=new Map()
  async function preview(source,online){
    if(typeof source!=='string'||!source.trim()||source.length>2048)fail('source')
    if(offline.has(source))return inspect(offline.get(source).item,source,source)
    const local=source.startsWith('rakazo://skills/')
    if(!local&&!online)fail('network')
    const plugin=await kit.previewPluginInstall({source,
      fetcher:(ref,signal)=>kit.fetchGitHubRepo(ref,signal,read)})
    const {gitUrl,subdir}=plugin.source
    const suffix=subdir?'#'+subdir:''
    return inspect(plugin,gitUrl+suffix,gitUrl+'@'+plugin.resolvedSha+suffix)
  }
  async function publish(items,remove,add,check){
    const old=Object.fromEntries(remove.map(n=>[n,items[n]]))
    // A restored library can have dangling grants. A new capability with the
    // same name must not inherit them. Leave retained components untouched.
    const detach=new Set([...remove,...add.map(item=>item.name)])
    const changes=[]
    function strip(obj,field){
      const previous=obj[field]
      if(previous?.some(name=>detach.has(name))){
        const next=previous.filter(name=>!detach.has(name))
        changes.push([obj,field,previous,next])
        obj[field]=next
      }
    }
    await commit({
      apply(){
        check()
        const bots=rt.state?.bots
        if(!bots||typeof bots!=='object'||Array.isArray(bots))fail('stale')
        changes.length=0
        for(const name of remove)delete items[name]
        for(const item of add)items[item.name]=item
        if(detach.size){
          for(const item of Object.values(items))if(item.kind==='pack')strip(item,'items')
          for(const bot of Object.values(bots)){strip(bot,'capabilities');strip(bot,'packs')}
        }
      },
      rollback(){
        for(const item of add)if(items[item.name]===item)delete items[item.name]
        for(const [name,item] of Object.entries(old))if(!Object.hasOwn(items,name))items[name]=item
        for(const [obj,k,value,next] of changes)if(obj[k]===next)obj[k]=value
      }
    })
    reconcile()
  }

  return async function market(body){
    try{
      const {op,source,online}=body??{}
      const lease=rt.teamWriteLease(),items=library()
      const check=()=>{
        rt.assertTeamWriteLease(lease)
        if(rt.readOnly()!=null||library()!==items)fail('stale')
      }
      check()
      const listing=()=>({ok:true,installed:installs(items),revision:snapshot(items)})
      if(op==='list')return listing()
      if(op==='directory'){
        const query=typeof body.query==='string'?body.query.trim():''
        if(online!==true||!kit.skillDirectoryQuery(query,query).eligible)fail('source')
        const results=await kit.searchSkillDirectory({
          query,signal:new AbortController().signal,
          fetch:(url,opts)=>directoryFetch(url,{...opts,credentials:'omit'})
        }).catch(()=>fail('directory'))
        check()
        return {ok:true,results}
      }
      if(op==='catalog'){
        const active=catalog
        const remote=online===true?await active.market.catalog(''):{entries:[],unavailableRegistries:[],skippedEntries:0}
        const incomplete=online===true&&active.incomplete
        if(incomplete&&active===catalog)catalog=newCatalog()
        check()
        const entries=[...Array.from(offline.values(),v=>v.entry),...kit.CURATED_SKILL_PACKS.filter(e=>online===true||e.source.startsWith('rakazo:')),...remote.entries]
        return {...listing(),entries:kit.filterPlugins(entries,String(body.query??'').slice(0,150),body.category||null,c=>c),
          unavailable:remote.unavailableRegistries,skipped:remote.skippedEntries,incomplete}
      }
      if(op==='preview'){
        const revision=snapshot(items)
        const result=await preview(source,online===true)
        check()
        if(snapshot(items)!==revision)fail('stale')
        for(const [id,v] of pending)if(v.expires<Date.now())pending.delete(id)
        if(pending.size>=8)pending.delete(pending.keys().next().value)
        const token=randomUUID()
        pending.set(token,{...result,lease,items,revision,expires:Date.now()+600000})
        return {...listing(),preview:result.preview,token}
      }
      if(!['apply','remove'].includes(op))fail('source')
      return await serialize(async()=>{
        const current=()=>{
          check()
          if(body.revision!==snapshot(items))fail('stale')
        }
        current()
        if(typeof source!=='string'||!source)fail('source')
        const previous=Object.values(items).filter(i=>i.hivePackage?.source===source)
        if(op==='remove'){
          if(!previous.length)fail('stale')
          await publish(items,previous.map(i=>i.name),[],current)
        }else{
          const plan=pending.get(body.token)
          if(!plan||plan.items!==items||plan.expires<Date.now()||body.revision!==plan.revision||
             source!==plan.meta.source||plan.meta.digest!==body.digest)fail('stale')
          rt.assertTeamWriteLease(plan.lease)
          const selected=body.parts
          if(!Array.isArray(selected)||!selected.length||selected.length!==new Set(selected).size||
            selected.some(part=>!parts.includes(part)||!plan.preview.components.some(c=>c.part===part)))fail('format')
          if(previous.some(i=>i.hivePackage.digest!==plan.meta.digest))fail('version')
          const add=[],remove=previous.filter(i=>!selected.includes(i.hivePackage.part)).map(i=>i.name)
          for(const def of plan.definitions){
            const part=def.kind==='skill'?'skills':'connector'
            if(!selected.includes(part))continue
            const existing=own(items,def.name)
            if(existing?.hivePackage?.source===source)continue
            if(existing)fail('conflict')
            const item=build(def)
            if(def.hiveResources)item.hiveResources=def.hiveResources
            item.hivePackage={...plan.meta,part}
            if(item.kind==='mcp')item.hiveManaged=true
            add.push(item)
          }
          if(add.length||remove.length)await publish(items,remove,add,current)
          pending.delete(body.token)
        }
        return listing()
      })
    }catch(error){
      return {ok:false,reason:error.market??(kit.isTransientFetchError(error)?'network':'format')}
    }
  }
}
