import {pathToFileURL} from 'node:url'
import {setTimeout as wait} from 'node:timers/promises'
import { existsSync, realpathSync } from 'node:fs'
const {HOME,DISPLAY,XAUTHORITY,DESK}=process.env
if(!/^\/tmp\/hive-cu\.\w+$/.test(HOME)||!/^:\d+$/.test(DISPLAY)||!XAUTHORITY.startsWith('/tmp/xvfb-run.'))
  throw Error('Use the isolated replay launcher')
const {CuaDriver}=await import(pathToFileURL(process.argv[2]+'/resources/app/node_modules/@trycua/cua-driver/dist/index.js'))
const d=CuaDriver.create()
const call=async(name,args={})=>JSON.parse((await d.callTool(name,JSON.stringify(args))).rawJson)
const wins=(await call('list_windows')).structuredContent.windows
if(process.argv.length===3)console.log(wins.map(w=>[w.window_id,w.pid,w.title,w.bounds]).slice(0,8))
else{
 const w=wins.find(w=>w.width>650 && (DESK ? w.title==='Hive Desk' : /DS Bot|Hivebot|DSBot/i.test(w.title)))
 if(!w){console.error(wins.map(w=>w.title));process.exit(1)}
 const app=realpathSync(process.argv[2])
 const expectedHome=HOME+'/.local/share/hivebot-local'+(existsSync(app+'/resources/app/hive-engine.json')?'-03':'')
 if(!w.pid || (!DESK && (realpathSync('/proc/'+w.pid+'/cwd')!==expectedHome ||
   realpathSync('/proc/'+w.pid+'/exe')!==app+'/dsbot')))throw Error('Unexpected CU target')
 console.log('Target',w.title,w.bounds)
 const base={window_id:w.window_id,pid:w.pid,delivery_mode:'foreground'}
 for(const op of process.argv.slice(3)){
  if(op.startsWith('wait:')){await wait(+op.slice(5)); continue}
  let r
  if(op.startsWith('text:'))r=await call('type_text',{...base,text:op.slice(5)})
  else if(op.startsWith('key:'))r=await call('press_key',{...base,key:op.slice(4)})
  else {const [x,y]=op.split(',').map(Number);r=await call('click',{...base,x:x-w.x,y:y-w.y})}
  console.log(op,r.content[0].text.slice(0,136))
  if(r.isError) process.exit(1)
  await wait(270)
 }
}
process.exit()
