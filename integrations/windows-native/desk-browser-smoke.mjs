// Linux only. Two fresh seats, real WebKit and X selections, no user data or model.
// Optional arguments: extracted integrations/windows-native, new screenshot folder.
import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'
import {copyFile,mkdir,mkdtemp,readdir,readFile,rm,writeFile} from 'node:fs/promises'
import {dirname,join,resolve} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {setTimeout as wait} from 'node:timers/promises'

assert.equal(process.platform,'linux')
const kit=process.argv[2]?resolve(process.argv[2]):dirname(fileURLToPath(import.meta.url))
const output=process.argv[3]&&resolve(process.argv[3])
if(output)await mkdir(output)
const root=await mkdtemp('/tmp/Hive Native Browser ')
const instance=randomUUID()
const ids=['alpha','bravo']
const workers=[]
const home=process.env.HOME
try{
  // Assemble the same module layout as desks.py, with an empty HOME.
  for(const name of ['desk-worker.mjs','desk_guest.py','desk_runner.py','screen.py']){
    const source=name==='screen.py'?join(kit,'../rakazo',name):join(kit,name)
    await copyFile(source,join(root,name))
  }
  process.env.HOME=root
  const {launchDesk}=await import(pathToFileURL(join(root,'desk-worker.mjs')))
  for(const id of ids)workers.push(launchDesk(instance,id,null,()=>{}))
  const started=await Promise.all(workers.map(w=>w.ready))
  for(const item of started)assert.ok(item.ready)
  const both=fn=>Promise.all(workers.map(fn))
  const send=async(op,fields={})=>{
    const results=await both((w,i)=>w.send({op,...(typeof fields==='function'?fields(i):fields)}))
    for(const r of results)assert.ok(r.ok,op)
  }
  const key=key=>send('key',{key})
  const base=join(root,'.hivebot-desks')
  const paths=(await readdir(base,{recursive:true})).filter(p=>p.endsWith('/files'))
  assert.equal(paths.length,2)
  const read=async()=>Promise.all(paths.map(p=>readFile(join(base,p,'notes.txt'),'utf8')
    .catch(e=>{if(e.code!=='ENOENT')throw e})))
  async function untilReady(description,check){
    const end=Date.now()+12000
    do{
      if(await check())return
      await wait(120)
    }while(Date.now()<end)
    assert.fail(description)
  }
  const capture=label=>both(async(w,i)=>{
    const {png}=await w.send({op:'frame'})
    assert.ok(png?.startsWith('iVBORw0KGgo'))
    if(output)await writeFile(join(output,label+'-'+ids[i]+'.png'),Buffer.from(png,'base64'))
  })

  // Use normal guest shortcuts. Do not depend on font metrics, a particular
  // GTK theme or a fixed WebKit startup time.
  await send('text',i=>({text:ids[i]}))
  await key('ctrl+s')
  await untilReady('notes not saved',async()=> (await read()).every(Boolean))
  const originals=await read()
  assert.deepEqual([...originals].sort(),ids)
  // This marker never enters Notes through typing or an earlier selection.
  // Merely copying the original text in Notes cannot make this test pass.
  const markers=originals.map(id=>'web-'+id+'-'+randomUUID().slice(0,8))
  await Promise.all(paths.map((p,i)=>writeFile(join(base,p,'sample.txt'),markers[i])))
  await key('ctrl+b')
  await key('ctrl+l')
  await send('text',{text:'file:///work/sample.txt'})
  await key('Return')
  await untilReady('browser text did not reach its own Notes',async()=>{
    await key('ctrl+b')
    await key('ctrl+a')
    await key('ctrl+c')
    await key('ctrl+n')
    await key('ctrl+a')
    await send('text',{text:'copied '})
    await key('ctrl+v')
    await key('ctrl+s')
    await wait(120)
    return (await read()).every((v,i)=>v==='copied '+markers[i])
  })
  await capture('readback')
  await key('ctrl+b')
  await capture('browser')
  console.log('PASS two offline WebKit browsers copied private documents into their own Notes')
}finally{
  for(const w of workers)w.close()
  await Promise.all(workers.map(w=>w.exited))
  if(home===undefined)delete process.env.HOME
  else process.env.HOME=home
  await rm(root,{recursive:true,force:true})
}
