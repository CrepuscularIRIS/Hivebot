// Main process only. No session IDs, credential IDs, archive links or
// downloaded content cross the renderer bridge.
import {randomUUID} from 'node:crypto'
import {isAbsolute,dirname,join} from 'node:path'
import {open,link,unlink} from 'node:fs/promises'
import {crc32} from 'node:zlib'

const accountPaths=new Set(['/rpc/export/accountToken','/rpc/billing/accountDeletion','/rpc/me'])
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const maxBytes=2**31
const day=value=>typeof value==='string' && Number.isFinite(Date.parse(value))

// Check every entry, including the final directory and CRCs. Never unpack file paths.
async function verifyZip(file,email,signal,check){
  const {default:yauzl}=await import('yauzl')
  const zip=await new Promise((resolve,reject)=>yauzl.open(file,
    {autoClose:false,lazyEntries:true,strictFileNames:true},(err,z)=>err?reject(err):resolve(z)))
  let failure
  zip.on('error',error=>{failure=error})
  try{
    check(zip.entryCount>0 && zip.entryCount<=100000,'profileArchive')
    const seen=new Set()
    let total=0,manifest
    for(let n=0;n<zip.entryCount;n++){
      signal.throwIfAborted()
      const entry=await new Promise((resolve,reject)=>{
        const failed=err=>{zip.off('entry',next);reject(err)}
        const next=row=>{zip.off('error',failed);resolve(row)}
        zip.once('error',failed)
        zip.once('entry',next)
        zip.readEntry()
      })
      const path=entry.fileName
      check(!failure && !seen.has(path) && !entry.isEncrypted() && !/[\0-\x1f]/.test(path) &&
        (path==='manifest.json' || path.startsWith('spaces/')) &&
        !path.split('/').some(part=>!part || part==='.' || part==='..') &&
        (entry.externalFileAttributes>>>16 & 0xf000)!==0xa000,'profileArchive')
      seen.add(path)
      const first=path==='manifest.json'
      check(n===0?first:!first,'profileArchive')
      total+=entry.uncompressedSize
      check(total<=maxBytes && (!first||entry.uncompressedSize<=4*1024*1024),'profileArchive')
      const stream=await new Promise((resolve,reject)=>zip.openReadStream(entry,(err,s)=>err?reject(err):resolve(s)))
      let crc=0,size=0
      const chunks=[]
      for await(const bytes of stream){
        signal.throwIfAborted()
        size+=bytes.length
        check(size<=entry.uncompressedSize,'profileArchive')
        crc=crc32(bytes,crc)
        if(first)chunks.push(bytes)
      }
      check(size===entry.uncompressedSize && crc===entry.crc32,'profileArchive')
      if(first){
        manifest=JSON.parse(Buffer.concat(chunks).toString())
        check(manifest?.format==='rakazo-account-export' && manifest.version===1 &&
          manifest.user?.email===email && day(manifest.exportedAt) && Array.isArray(manifest.spaces),'profileArchive')
      }
    }
    check(!failure && manifest.spaces.every(s=>typeof s.id==='string' &&
      seen.has('spaces/'+s.id+'/records.jsonl')),'profileArchive')
  }finally{zip.close()}
}

async function saveArchive(state,destination,token,email,check){
  const temp=join(dirname(destination),'.hive-'+randomUUID()+'.part')
  const signal=AbortSignal.any([state.abort.signal,AbortSignal.timeout(300000)])
  let handle,owned=false
  try{
    handle=await open(temp,'wx',0o600)
    owned=true
    const res=await state.jar.fetch(state.origin+'/api/account/export?token='+encodeURIComponent(token),{
      method:'GET',credentials:'omit',redirect:'error',cache:'no-store',signal,
    })
    if(res.status!==200 || res.headers.get('content-type')?.split(';')[0]!=='application/zip' || !res.body){
      await res.body?.cancel().catch(()=>{})
      check(false,res.status===410?'profileChanged':'profileArchive')
    }
    let size=0
    for await(const bytes of res.body){
      signal.throwIfAborted()
      size+=bytes.length
      check(size<=maxBytes,'profileArchive')
      await handle.writeFile(bytes)
    }
    await handle.sync()
    await handle.close()
    handle=null
    await verifyZip(temp,email,signal,check)
    signal.throwIfAborted()
    // Atomic publication without replacement. An existing file or symlink wins.
    await link(temp,destination)
  }catch(error){
    if(error.message==='profileChanged')throw error
    check(false,error.code==='EEXIST'?'profileExists':'profileArchive')
  }finally{
    if(handle)await handle.close().catch(()=>{})
    if(owned)await unlink(temp).catch(()=>{})
  }
}

export async function account(state,req,previous,send,rpcFor,check,text){
  const get=async path=>(await send(state,'/api/auth/'+path)).json()
  const post=async(path,data)=>(await send(state,'/api/auth/'+path,JSON.stringify(data))).json()
  const rpc=rpcFor(state,{space:null},accountPaths)
  const {mode}=req
  if(mode!=='open')check(previous && req.ticket===previous.ticket,'profileChanged')
  const page=mode==='open'?(req.page??'summary'):previous.page
  check(['summary','sessions','keys','delete'].includes(page),'invalid')
  async function snapshot(){
    const {user,session}=await get('get-session')
    check(user?.id===state.user && session?.userId===state.user && text(session.id) &&
      text(user.email,320) && typeof user.name==='string','auth')
    const security=await get('account-security')
    check(typeof security?.hasPassword==='boolean','invalid')
    const info={id:session.id,email:user.email,name:user.name,verified:user.emailVerified===true,
      hasPassword:security.hasPassword,passwordChange:security.hasPassword && security.passwordChangeEnabled===true}
    if(page==='sessions'){
      const list=await get('list-sessions')
      check(Array.isArray(list) && list.length<=5000 && list.every(s=>text(s.id) && s.userId===state.user &&
        day(s.createdAt) && day(s.expiresAt)) && list.some(s=>s.id===session.id),'invalid')
      info.sessions=list.map(s=>({id:s.id,created:s.createdAt,expires:s.expiresAt})).sort((a,b)=>a.id.localeCompare(b.id))
    }
    if(page==='keys'){
      const caps=await get('capabilities')
      if(caps?.passkeyRpId){
        const list=await get('passkey/list-user-passkeys')
        check(Array.isArray(list) && list.length<=1000 && list.every(k=>text(k.id) &&
          (!k.userId||k.userId===state.user) && (!k.name||text(k.name)) && day(k.createdAt)) &&
          new Set(list.map(k=>k.id)).size===list.length,'invalid')
        info.keys=list.map(k=>({id:k.id,name:k.name||'',created:k.createdAt})).sort((a,b)=>a.id.localeCompare(b.id))
      }
    }
    if(page==='delete'){
      const impact=await rpc.billing.accountDeletion()
      check(typeof impact?.storeCancelRequired==='boolean','invalid')
      info.storeCancel=impact.storeCancelRequired
    }
    return info
  }
  const info=await snapshot()
  if(mode!=='open')check(same(previous.info,info),'profileChanged')
  function keep(current,extra={},command){
    check(!state.abort.signal.aborted,'closed')
    const ticket=randomUUID()
    const {id,sessions,keys,...details}=current
    const tokens=new Map()
    const items=keys?.map(({id,name,created})=>{
      const token=randomUUID()
      tokens.set(token,id)
      return {token,name,created}
    })
    state.profile={ticket,page,info:current,tokens,command}
    return {ticket,profile:{...details,page,items,sessions:sessions?.map(s=>({
      current:s.id===id,created:s.created,expires:s.expires,
    })).sort((a,b)=>Number(b.current)-Number(a.current)||Date.parse(b.created)-Date.parse(a.created)),...extra}}
  }
  if(mode==='open')return keep(info)
  if(mode==='review'){
    const action=req.action
    check(!previous.command && ({summary:['rename','change','save'],sessions:['revoke'],keys:['renameKey','removeKey'],
      delete:['erase']})[page].includes(action),'profileChanged')
    const command={action}
    if(page==='keys'){
      command.key=previous.tokens.get(req.token)
      check(command.key,'profileChanged')
    }
    const key=info.keys?.find(k=>k.id===command.key)
    if(action==='rename'||action==='renameKey'){
      check(text(req.name,80) && req.name.trim()!==(key??info).name,'profileInput')
      command.name=req.name.trim()
    }
    if(action==='revoke')check(info.sessions.length>1,'profileChanged')
    if(action==='change')check(info.passwordChange,'profileChanged')
    if(action==='erase')check(!info.storeCancel,'profileChanged')
    if(['erase','change','save','removeKey'].includes(action))check(info.hasPassword,'profileChanged')
    return keep(info,{review:{action,name:command.name,keyName:key?.name,created:key?.created}},command)
  }
  check(mode==='apply' && previous.command,'profileChanged')
  const {action,name,key}=previous.command
  const password=req.password
  const valid=value=>typeof value==='string' && value.length>0 && value.length<=4096
  if(['erase','save','change','removeKey'].includes(action))check(valid(password),'profileInput')
  if(action==='save'){
    const file=await state.pickAudit('account')
    if(!file)return keep(info,{notice:'canceled'})
    check(isAbsolute(file) && /\.zip$/i.test(file),'profileArchive')
    check(same(await snapshot(),info),'profileChanged')
    check((await post('confirm-identity',{password})).success===true,'profileRejected')
    const result=await rpc.export.accountToken()
    check(text(result?.token,4096),'profileArchive')
    await saveArchive(state,file,result.token,info.email,check)
    return keep(info,{notice:'save'})
  }
  if(action==='erase'){
    check(req.email===info.email && req.ack===true,'profileInput')
    check((await rpc.me())?.userId===state.user,'auth')
    const result=await post('delete-user',{password})
    check(result?.success===true,'profileUnknown')
    return {deleted:true}
  }
  if(action==='change'){
    check(valid(req.next) && req.next.length>=8 && req.next.length<=128 && req.next!==password,'profileInput')
    const result=await post('change-password',{currentPassword:password,newPassword:req.next,revokeOtherSessions:true})
    check(result?.user?.id===state.user,'profileUnknown')
  }else if(action==='rename'){
    await post('update-user',{name})
  }else if(action==='revoke'){
    await post('revoke-other-sessions',{})
  }else if(action==='renameKey'){
    await post('passkey/update-passkey',{id:key,name})
  }else if(action==='removeKey'){
    check((await post('confirm-identity',{password})).success===true,'profileRejected')
    await post('passkey/delete-passkey',{id:key})
  }else check(false,'invalid')
  const after=await snapshot()
  if(action==='rename')check(after.name===name,'profileUnknown')
  if(action==='revoke')check(after.sessions.length===1,'profileUnknown')
  if(action==='renameKey')check(after.keys?.some(k=>k.id===key && k.name===name),'profileUnknown')
  if(action==='removeKey')check(after.keys && !after.keys.some(k=>k.id===key),'profileUnknown')
  return keep(after,{notice:action})
}
