import assert from 'node:assert/strict'
import test from 'node:test'
import {mkdtempSync,openSync,closeSync,writeFileSync,readFileSync,rmSync,symlinkSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {outputWatch,runReadOnly,toolName} from './source-watch.mjs'

test('DSH namespace and 64-character bound are preserved',()=>{
  assert.equal(toolName('dsbp-feed','list_releases'),'mcp__dsbp-feed__list_releases')
  assert.notEqual(toolName('dsbp-feed','get.team'),toolName('dsbp-feed','get_team'))
  const key='list_'+ 'z'.repeat(100)
  assert.equal(toolName('feed',key).length,64)
  assert.notEqual(toolName('feed',key),toolName('feed',key+'1'))
})
test('reject unrelated properties, bad input and unscoped actions before access',async()=>{
  const never=()=>assert.fail('should not access')
  const engine=outputWatch({},null,null,never,AbortSignal.timeout(1000),Date.now)
  const owner={clean:s=>s.replaceAll('MASK-ME','***')}
  for(const item of [{kind:'http'},{command:'MASK-ME'},{command:'cat\0text'},{everyMinutes:0.2},{args:{}},
    {command:'x'.repeat(21000)},{tool:'list'},{zone:'UTC'}]){
    await assert.rejects(engine.prepare(owner,'chat',{kind:'command',everyMinutes:10,command:'true',...item},never),
      {eventCode:'output-input'})
  }
})
test('closed host refuses to launch a command',async()=>{
  await assert.rejects(async()=>runReadOnly(-1,'true',AbortSignal.abort()),{name:'AbortError'})
})

// Explicit opt-in on a Linux host with unprivileged namespaces, not on hosted Windows runners.
test('real command sandbox reads only its mounted input with no desktop credentials, writes or remote interfaces',
  {skip:process.platform!=='linux'||process.env.HIVE_SANDBOX_TEST!=='1'},async()=>{
    const dir=mkdtempSync(join(tmpdir(),'output-check-'))
    const fd=openSync(dir,'r')
    const run=(cmd,ms=4000)=>runReadOnly(fd,cmd,AbortSignal.timeout(ms))
    try{
      writeFileSync(join(dir,'sample'),'input')
      symlinkSync('/etc/passwd',join(dir,'outside'))
      assert.equal(await run('cat sample'),'input')
      assert.equal(await run('printf "%s %s" "$HOME" "$PWD"'),'/tmp /work')
      assert.equal(await run('test ! -e /proc && test ! -e /home && test ! -e /etc/passwd && test ! -e outside && test ! -e /sys && echo isolated'),'isolated\n')
      assert.equal(await run('python3 -c "import socket; print([n for _,n in socket.if_nameindex()])"'),"['lo']\n")
      await assert.rejects(run('echo changed >sample'),{eventCode:'output-command'})
      assert.equal(readFileSync(join(dir,'sample'),'utf8'),'input')
      await assert.rejects(run('exit 17'),{eventCode:'output-command'})
      await assert.rejects(run('head -c 1048577 /dev/zero'),{eventCode:'output-size'})
      await assert.rejects(run('sleep 10',150),{eventCode:'output-time'})
    }finally{closeSync(fd);rmSync(dir,{recursive:true,force:true})}
  })
