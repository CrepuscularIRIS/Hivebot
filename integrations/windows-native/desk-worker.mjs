// A single local, offline guest per member. No listener or caller-supplied path.
import {spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {createHash} from 'node:crypto'

const hash=(...ids)=>createHash('sha256').update(JSON.stringify(ids)).digest('hex')
const source=name=>readFileSync(new URL(name,import.meta.url),'utf8')
// A recipient may already have a supported Ubuntu image registered under a
// different name. Pin a single explicit distro for both V and normal launches.
// Do not discover, install or fall back to a different user environment.
export function wslArguments(name='Ubuntu-24.04'){
  if(typeof name!=='string'||name.length>64||name!==name.trim()||
    !/^[\p{L}\p{N}][\p{L}\p{N}_. -]*$/u.test(name))throw Error('Invalid WSL distribution')
  return ['--distribution',name,'--cd','/','--exec','/usr/bin/python3']
}
export function launchDesk(home,botId,roomId,onClose,probe=false) {
  const win=process.platform==='win32'
  const env=win?{SystemRoot:process.env.SystemRoot,USERPROFILE:process.env.USERPROFILE,
                 LOCALAPPDATA:process.env.LOCALAPPDATA,TEMP:process.env.TEMP}:
                {HOME:process.env.HOME,PATH:'/usr/bin:/bin'}
  const cmd=win?join(env.SystemRoot,'System32','wsl.exe'):'/usr/bin/python3'
  const prefix=win?wslArguments(process.env.HIVEBOT_DESK_DISTRO):[]
  const script=Buffer.from(source('desk_runner.py')).toString('base64')
  const payload={probe,wsl:win,instance:hash('instance',home),member:hash('member',botId),
    scope:roomId?hash('team',roomId):hash('private',botId),
    'guest.py':source('desk_guest.py'),'screen.py':source('screen.py')}
  const child=spawn(cmd,[...prefix,'-IBu','-c',"import base64;exec(base64.b64decode('"+script+"'))"],
    {windowsHide:true,env,stdio:['pipe','pipe','ignore']})
  const exited=new Promise(resolve=>child.once('close',code=>resolve(code)))
  let pending,buffer='',closed=false
  const close=()=>{
    if(closed)return
    closed=true
    child.stdin.end()
    const kill=setTimeout(()=>{if(child.exitCode===null)child.kill()},3000)
    kill.unref()
    child.once('close',()=>clearTimeout(kill))
    pending?.({error:'offline'})
    onClose()
  }
  child.once('error',close)
  child.once('exit',close)
  child.stdin.on('error',close)
  child.stdout.setEncoding('utf8').on('data',chunk=>{
    if(closed)return
    buffer+=chunk
    if(buffer.length>3200000 || !pending)return close()
    if(!buffer.includes('\n'))return
    try{
      const value=JSON.parse(buffer)
      buffer=''
      if(!value || typeof value!=='object')return close()
      pending(value)
    }catch{close()}
  })
  function send(req,ms=8000){
    if(closed)return Promise.resolve({error:'offline'})
    if(pending)return Promise.resolve({error:'busy'})
    return new Promise(resolve=>{
      const timer=setTimeout(close,ms)
      pending=value=>{clearTimeout(timer);pending=null;resolve(value)}
      child.stdin.write(JSON.stringify(req)+'\n')
    })
  }
  return {ready:send(payload,24000),send,close,exited,marker:probe?payload.member.slice(0,6):undefined}
}
