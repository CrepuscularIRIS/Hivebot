// Only the dedicated launcher supplies this pair. No API for arbitrary displays or host paths.
import { spawn } from 'node:child_process'
import { createInterface } from 'node:readline'
import { fileURLToPath } from 'node:url'
import { writeFile, realpath } from 'node:fs/promises'
import { join } from 'node:path'
import { createHash, randomUUID } from 'node:crypto'

export function displayEnv(env) {
  const display=env.HIVE_CU_DISPLAY
  const auth=env.HIVE_CU_AUTH
  if (!/^:\d+$/.test(display) || display===env.DISPLAY?.split('.')[0] ||
      !/^\/tmp\/xvfb-run\.[\w-]+\/Xauthority$/.test(auth)) return null
  return {DISPLAY:display,XAUTHORITY:auth}
}

export function lease(now=Date.now) {
  let expires=0
  return op => {
    if (op==='take') expires=now()+60000
    if (op==='release') expires=0
    if (expires<=now()) return false
    if (['click','key','drag','scroll','text'].includes(op)) expires=now()+60000
    return true
  }
}

function pipe(display) {
  let worker
  const pending=[]
  function open() {
    const child=spawn('/usr/bin/python3',['-I','-u',fileURLToPath(new URL('./screen.py',import.meta.url))],
      {env:{...display,PATH:'/usr/bin:/bin',LANG:'C.UTF-8'},stdio:['pipe','pipe','ignore']})
    worker=child
    const stop=()=>{
      if(worker!==child)return
      worker=null
      child.kill()
      for (const done of pending.splice(0)) done({error:'display'})
    }
    child.on('error',stop)
    child.on('exit',stop)
    child.stdin.on('error',stop)
    createInterface({input:child.stdout}).on('line',s=>{
      if(worker!==child)return
      try {
        const answer=JSON.parse(s)
        pending.shift()?.(answer)
      } catch {stop()}
    })
  }
  return {
    send(req) {
      if(pending.length>=24)return Promise.resolve({error:'busy'})
      if(!worker)open()
      return new Promise(resolve=>{
        const timer=setTimeout(()=>worker?.kill(),req.op==='text'?15000:5500)
        pending.push(data=>{clearTimeout(timer);resolve(data)})
        worker.stdin.write(JSON.stringify(req)+'\n')
      })
    },
    close(){worker?.kill()}
  }
}

let owner
const windows=new WeakMap()
export async function local(sender, req) {
  const display=displayEnv(process.env)
  if(!display || !req || typeof req.op!=='string') return {error:'offline'}
  let session=windows.get(sender)
  if(!session) {
    session={active:lease(),pipe:pipe(display)}
    windows.set(sender,session)
    const reset=()=>{
      if(owner===session)owner=null
      session.active('release')
      session.pipe.close()
    }
    sender.once('destroyed',reset)
    sender.on('did-start-loading',reset)
  }
  const {op}=req
  if(op==='shelf'||op==='changeShelf'||op==='clips'){
    shelfQueue=shelfQueue.then(()=>shelf(req)).catch(()=>({error:'shelf'}))
    return shelfQueue
  }
  if(op==='take'){
    if(owner && owner!==session && owner.active('frame'))return {error:'busy'}
    owner=session
  }
  if(op==='release'&&owner===session)owner=null
  const held=session.active(op)
  if(op==='take'||op==='release')return {held}
  if(op==='observe'){
    if(!held||owner!==session)return {error:'expired'}
    const frame=await session.pipe.send({op:'frame'})
    if(!session.active('frame')||owner!==session||!frame.png)return {error:'expired'}
    return {hash:createHash('sha256').update(frame.png,'base64').digest('hex')}
  }
  if(op==='frame'||op==='save'){
    const frame=await session.pipe.send({
      op:'frame',appearance:op==='frame'?req.appearance:undefined,
      hover:held && op==='frame'?req.hover:undefined,mark:op==='save'?req.mark:undefined
    })
    if(frame.error)return frame
    if(op==='frame')return {...frame,held:session.active('frame')}
    const root=process.env.HIVE_DESK_ROOT || join(process.env.HOME,'workspace','Hive Desk')
    if(await realpath(root)!==root)return {error:'directory'}
    const name='Screen-'+randomUUID().slice(0,8)+'.png'
    await writeFile(join(root,name),Buffer.from(frame.png,'base64'),{flag:'wx',mode:0o600})
    return {name,path:join(root,name),...(req.mark ? {png:frame.png} : {})}
  }
  if(!held)return {error:'expired'}
  if(!['click','key','drag','scroll','text'].includes(op))return {error:'invalid'}
  return session.pipe.send(req)
}

import { update, validShelf } from './shelf.mjs'
import { lstat, readFile, rename } from 'node:fs/promises'
let shelfQueue=Promise.resolve()
async function shelf(req){
  const clips=req.op==='clips'
  const configured=process.env.HIVE_SHELF_ROOT || process.env.HOME
  // Windows temp directories can use short names. Compare actual entries, not path spellings.
  const base=await realpath(configured)
  if(process.platform==='win32' ? !(await lstat(configured)).isDirectory() : base!==configured)
    throw Error('Unsafe preference directory')
  const file=join(base,clips?'saved-excerpts.json':'chat-shelf.json')
  const entry=await lstat(file).catch(e=>{if(e.code!=='ENOENT')throw e})
  if(entry && !entry.isFile())throw Error('Unsafe preference file')
  const records=JSON.parse(await readFile(file,'utf8').catch(e=>{
    if(e.code==='ENOENT')return clips?'[]':'{}'
    throw e
  }))
  if(!clips && !validShelf(records))throw Error('Invalid shelf')
  if(req.op==='shelf')return {records}
  let next
  if(clips){
    if(req.remove)next=records.filter(i=>i.id!==req.remove)
    else if(req.text!==undefined){
      if(typeof req.text!=='string'||!req.text.trim()||req.text.length>8000)return {error:'invalid'}
      next=[{id:randomUUID(),text:req.text.trim()},...records.filter(i=>i.text!==req.text.trim())]
      if(next.length>200)return {error:'full'}
    }else return {items:records}
  }else next=update(records,req.id,req.action,Date.now(),req.expected)
  const temp=file+'.'+randomUUID()
  await writeFile(temp,JSON.stringify(next),{flag:'wx',mode:0o600})
  await rename(temp,file)
  return clips?{items:next}:{records:next}
}
