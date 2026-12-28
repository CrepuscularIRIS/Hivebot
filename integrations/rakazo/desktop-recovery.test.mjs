import assert from 'node:assert/strict'
import { test } from 'node:test'
import { EventEmitter, once } from 'node:events'
import { connect } from 'node:net'
import { mkdtempSync, chmodSync, symlinkSync, mkdirSync, lstatSync, existsSync,
  writeFileSync, readFileSync, rmSync } from 'node:fs'
import { join } from 'node:path'
import { guardGraphics, listenForOpen } from './desktop-recovery.mjs'

function setup(t) {
  const dir = mkdtempSync('/tmp/hive-graphics-')
  t.after(()=>rmSync(dir,{recursive:true,force:true}))
  const file=join(dir,'hivebot-gpu.json')
  let time=0
  function boot({version='0.4.15',...extra}={}) {
    const app=Object.assign(new EventEmitter(),{
      disabled:false,getVersion:()=>version,getPath:()=>dir,
      disableHardwareAcceleration(){ this.disabled=true },
    })
    const result=guardGraphics(app,{kernel:'test',build:'A',now:()=>time,fatal:false,...extra})
    assert.equal(result,app.disabled)
    return {disabled:app.disabled,at(ms,reason='crashed',type='GPU') {
      time=ms
      app.emit('child-process-gone',null,{type,reason})
    }}
  }
  return {dir,file,boot}
}
test('only three unexpected GPU exits within 15s arm the next boot', t=>{
  const {file,boot}=setup(t)
  const first=boot()
  first.at(0)
  first.at(1,'clean-exit')
  first.at(3,'crashed','Utility')
  first.at(4,'killed')
  first.at(5000,'oom')
  first.at(15001)
  assert.equal(existsSync(file),false)
  first.at(20000,'launch-failed')
  assert.equal(lstatSync(file).mode & 0o777,0o600)
  assert.equal(boot().disabled,true)
  for (const change of [{kernel:'new'},{version:'0.4.16'},{build:'B'}])
    assert.equal(boot(change).disabled,false)
})
test('a fatal Chromium signal applies to the immediate recovery and following boot', t=>{
  const {boot}=setup(t)
  assert.equal(boot({fatal:true}).disabled,true)
  assert.equal(boot().disabled,true)
})
test('corrupted or unsafe state cannot overwrite a linked file', t=>{
  const {dir,file,boot}=setup(t)
  writeFileSync(file,'{')
  assert.equal(boot().disabled,false)
  rmSync(file)
  const other=join(dir,'unrelated')
  writeFileSync(other,'safe')
  symlinkSync(other,file)
  const app=boot()
  assert.equal(app.disabled,false)
  for(const n of [1,2,3])app.at(n)
  assert.equal(readFileSync(other,'utf8'),'safe')
  assert.ok(lstatSync(file).isSymbolicLink())
})
test('a private per-profile socket only acknowledges an activation, and reports shutdown',async t=>{
  const {dir}=setup(t)
  const base=join(dir,'team'), folder=join(dir,'.hive-spaces-team'), path=join(folder,'open.sock')
  mkdirSync(folder,{mode:0o700})
  let calls=0
  const server=listenForOpen(base,()=>++calls===1)
  assert.ok(server)
  t.after(()=>server.close())
  await once(server,'listening')
  for(const answer of ['shown','closing']){
    const client=connect(path)
    const [data]=await once(client,'data')
    assert.equal(String(data),answer)
    client.destroy()
  }
  assert.equal(calls,2)
})
test('never replace a non-socket or use a public activation directory',t=>{
  const {dir}=setup(t)
  const base=join(dir,'preview'), folder=join(dir,'.hive-spaces-preview'), path=join(folder,'open.sock')
  mkdirSync(folder,{mode:0o700})
  writeFileSync(path,'existing')
  assert.equal(listenForOpen(base,()=>true),undefined)
  assert.equal(readFileSync(path,'utf8'),'existing')
  rmSync(path)
  chmodSync(folder,0o755)
  assert.equal(listenForOpen(base,()=>true),undefined)
})
