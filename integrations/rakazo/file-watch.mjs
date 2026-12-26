// Linux: hold each parent open while inspecting names, never open regular
// files or follow links. Only the bot's existing DS-Bot work folder applies.
import {constants as fs,realpathSync,statSync} from 'node:fs'
import {lstat,open,opendir,realpath} from 'node:fs/promises'
import {resolve,basename,isAbsolute} from 'node:path'
import {createHash} from 'node:crypto'

const reject=eventCode=>{throw Object.assign(Error('Cannot inspect this selection.'),{eventCode})}
const pathOk=path=>typeof path==='string'&&path.length>0&&path.length<=500&&
  (path==='.'||path.split('/').every(p=>p&&p!=='.'&&p!=='..'&&!/[\x00-\x1f\x7f\\\u202a-\u202e\u2066-\u2069\ufffd]/u.test(p)))
const stamp=(path,info)=>createHash('sha256').update(JSON.stringify([path,String(info.dev),String(info.ino)])).digest('hex')
const directory=fs.O_RDONLY|fs.O_DIRECTORY|fs.O_NOFOLLOW
const fdPath=handle=>'/proc/self/fd/'+handle.fd
const join=(base,name)=>base==='.'?name:base+'/'+name
const error=e=>{
  if(e?.eventCode)throw e
  if(e?.code==='ENOENT')reject('file-missing')
  if(e?.name==='TimeoutError')reject('file-limit')
  reject('file-access')
}
const limit=16*1024*1024

export function watchConfig(kit,paths,everyMinutes,clean){
  if(!Number.isInteger(everyMinutes)||!Array.isArray(paths)||paths.length>20||
    !paths.every(p=>pathOk(p)&&p.trim()===p&&clean(p)===p))reject('file-path')
  const result=kit.RoutineWatchSchema.safeParse({kind:'files',paths,everyMinutes})
  if(!result.success)reject('file-path')
  return {...result.data,paths:[...new Set(paths)]}
}

export async function workspace(rt,owner,guard,revision){
  const current=()=>rt.workDirOf({botId:owner.botId})??rt.teamFolder()
  const root=current()
  if(process.platform!=='linux'||!root||!isAbsolute(root)||root==='/')reject('file-access')
  try{
    guard()
    const base=await realpath(root)
    if(base!==resolve(root)||await rt.guarded(base))reject('file-access')
    const info=await lstat(base,{bigint:true})
    if(!info.isDirectory())reject('file-access')
    const identity=stamp(base,info)
    if(revision&&identity!==revision)reject('folder-changed')
    function authorized(){
      guard()
      if(root!==current())reject('folder-changed')
      try{
        if(realpathSync.native(root)!==base||stamp(base,statSync(base,{bigint:true}))!==identity)reject('folder-changed')
      }catch{reject('folder-changed')}
    }
    const run=async work=>{
      authorized()
      const handle=await open(base,directory)
      try{
        if(stamp(base,await handle.stat({bigint:true}))!==identity)reject('folder-changed')
        const timer=AbortSignal.timeout(60000)
        let examined=0
        const step=()=>{
          guard()
          timer.throwIfAborted()
          if(++examined>250000)reject('file-limit')
        }
        const child=async(parent,name,fn)=>{
          const dir=await open(fdPath(parent)+'/'+name,directory)
          try{
            const info=await dir.stat({bigint:true})
            if(info.dev!== (await handle.stat({bigint:true})).dev)reject('file-access')
            return await fn(dir)
          }finally{await dir.close()}
        }
        async function visit(dir,rel,rest,onDir,onFile){
          step()
          if(!rest.length)return onDir(dir,rel)
          const [name,...next]=rest
          const path=join(rel,name)
          const info=await lstat(fdPath(dir)+'/'+name,{bigint:true})
          if(info.isDirectory())return child(dir,name,sub=>visit(sub,path,next,onDir,onFile))
          if(info.isFile()&&!next.length&&onFile)return onFile(path,info)
          reject('file-access')
        }
        const walk=(path,onDir,onFile)=>{
          if(!pathOk(path)||owner.clean(path)!==path)reject('file-path')
          return visit(handle,'.',path==='.'?[]:path.split('/'),onDir,onFile)
        }
        const result=await work({walk,step,child})
        authorized()
        return result
      }catch(e){error(e)}finally{await handle.close()}
    }
    async function browse(path,offset=0){
      if(!Number.isSafeInteger(offset)||offset<0||offset>250000)reject('file-path')
      return run(({walk,step})=>walk(path,async(dir,rel)=>{
        const entries=[]
        for await(const item of await opendir(fdPath(dir))){
          step()
          const key=join(rel,item.name)
          if(!item.isDirectory()&&!item.isFile()||!pathOk(key)||owner.clean(key)!==key)continue
          entries.push({name:item.name,directory:item.isDirectory()})
        }
        entries.sort((a,b)=>Number(b.directory)-Number(a.directory)||a.name.localeCompare(b.name))
        return {root:owner.clean(basename(base)),path,offset,total:entries.length,entries:entries.slice(offset,offset+80)}
      }))
    }
    async function reading(kit,paths){
      return run(async({walk,child,step})=>{
        const entries=Object.create(null),visited=new Set()
        let bytes=0
        function record(path,info){
          const signature=String(info.size)+':'+String(info.mtimeNs)
          if(!Object.hasOwn(entries,path))bytes+=Buffer.byteLength(path)+signature.length+4
          if(bytes>limit)reject('file-limit')
          entries[path]=signature
        }
        async function scan(dir,rel){
          if(visited.has(rel))return
          visited.add(rel)
          for await(const item of await opendir(fdPath(dir))){
            step()
            if(item.isSymbolicLink())continue
            const key=join(rel,item.name)
            if(!pathOk(key))reject('file-path')
            if(item.isDirectory())await child(dir,item.name,sub=>scan(sub,key))
            else if(item.isFile()){
              const info=await lstat(fdPath(dir)+'/'+item.name,{bigint:true})
              if(!info.isFile())reject('file-access')
              record(key,info)
            }
          }
        }
        for(const path of paths)await walk(path,scan,record)
        const fingerprint=kit.sha256(kit.stableStringify(entries))
        const count=Object.keys(entries).length
        return count>kit.MAX_TRACKED_ENTRIES?
          {fingerprint,count,detail:count+' watched files; something among them changed.'}:
          {fingerprint,count,entries,detail:null}
      })
    }
    authorized()
    return {revision:identity,authorized,browse,reading,root:owner.clean(basename(base)),
      withRoot:fn=>run(({walk})=>walk('.',dir=>fn(dir.fd)))}
  }catch(e){error(e)}
}
