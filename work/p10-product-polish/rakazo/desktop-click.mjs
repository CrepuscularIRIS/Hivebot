// Run with node desktop-click.mjs /path/to/desktop. Never target the user's display.
import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const home=mkdtempSync(join(tmpdir(),'hive-click-'))
try {
  const run=spawnSync('xvfb-run',['-a','-s','-screen 0 1100x720x24 -nolisten tcp','node','--input-type=module','-e',
    '('+exercise.toString()+')().then(()=>process.exit(0)).catch(e=>{console.error(e);process.exit(1)})',
    pathToFileURL(resolve(process.argv[2],'resources/app/node_modules/@trycua/cua-driver/dist/index.js')).href],
    {env:{PATH:process.env.PATH,HOME:home,LANG:'C.UTF-8'},stdio:'inherit',timeout:15000})
  assert.equal(run.status,0)
} finally {rmSync(home,{recursive:true,force:true})}

async function exercise(){
  const {spawn}=await import('node:child_process')
  const {once}=await import('node:events')
  const {default:assert}=await import('node:assert/strict')
  const {CuaDriver}=await import(process.argv[1])
  const wm=spawn('fluxbox',[],{stdio:'ignore'})
  await new Promise(ok=>setTimeout(ok,600))
  const p=spawn('python',['-u','-c',`import tkinter as tk
r=tk.Tk()
r.title("Hivebot test")
r.geometry("360x160+80+90")
tk.Button(r,text="Click to verify",command=lambda:print('CLICKED')).pack(expand=True,fill='both')
r.after(600,lambda:print('ready'))
r.mainloop()`])
  try {
    const d=CuaDriver.create()
    const call=async(name,args)=>JSON.parse((await d.callTool(name,JSON.stringify(args))).rawJson)
    assert.match(String((await once(p.stdout,'data'))[0]),/ready/)
    const wins=(await call('list_windows',{})).structuredContent.windows.filter(w=>w.title==='Hivebot test')
    assert.equal(wins.length,1)
    const button=once(p.stdout,'data',{signal:AbortSignal.timeout(4000)})
    const result=await call('click',{pid:p.pid,window_id:wins[0].window_id,x:180,y:100,delivery_mode:'foreground'})
    assert.ok(!result.isError)
    assert.equal(String((await button)[0]).trim(),'CLICKED')
    console.log('PASS Xvfb / Fluxbox / Tk button received CLICKED via bundled CuaDriver',result.structuredContent.delivery.mode)
  } finally {p.kill();wm.kill()}
}
