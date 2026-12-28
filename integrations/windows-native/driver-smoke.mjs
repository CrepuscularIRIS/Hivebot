// A real background click delivered only to our child fixture. This covers
// the installed SDK, not DSH policy, model routing or external applications.
import { spawn } from 'node:child_process'
import { createInterface } from 'node:readline'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'
import { CuaDriver } from '@trycua/cua-driver'

assert.equal(process.platform, 'win32')
const local=process.env.HIVE_TEST_ENVIRONMENT==='interactive-fixture'
if(local)assert.ok(process.env.HIVE_TEST_CHILD && process.env.HIVE_TEST_PYTHON)
else {
  assert.equal(process.env.GITHUB_ACTIONS, 'true')
  assert.equal(process.env.HIVE_TEST_ENVIRONMENT, 'github-hosted')
}
const driver = CuaDriver.create(undefined)
console.log('CU_STEP launch')
const child = spawn(...(local
  ? [process.env.HIVE_TEST_PYTHON, ['-IB', process.env.HIVE_TEST_CHILD]]
  : [process.env.SystemRoot+'/System32/WindowsPowerShell/v1.0/powershell.exe',
     ['-NoProfile','-NonInteractive','-STA','-File', fileURLToPath(new URL('fixture-standard.ps1', import.meta.url))]]),
  { stdio: ['ignore','pipe','inherit'] })
const lines = createInterface({ input: child.stdout })
const iter = lines[Symbol.asyncIterator]()
const next = async () => {
  let timer
  try {
    return await Promise.race([
      iter.next().then(({value}) => value),
      new Promise((_,reject) => { timer=setTimeout(() => reject(Error('Fixture timeout')),18000) }),
    ])
  } finally { clearTimeout(timer) }
}
try {
  const target = /^FIXTURE_READY (\d+) (\d+)$/.exec(await next())
  assert.ok(target)
  const pid = Number(target[1])
  const window_id = Number(target[2])
  assert.equal(pid, child.pid)
  assert.ok(Number.isSafeInteger(window_id) && window_id > 0)
  console.log('CU_STEP ready')
  const session = 'dsbot-hive-fixture'
  const catalog = JSON.parse(await driver.listToolsJson({signal:AbortSignal.timeout(8000)}))
  const schema = method => catalog.tools.find(t=>t.name===method)?.inputSchema?.properties ?? {}
  console.log('Windows click fields:',Object.keys(schema('click')).join(','))
  const call = async (method, params, target=true) => {
    assert.equal(child.exitCode, null)
    const reply = await driver.callTool(method, JSON.stringify({
      ...(target?{pid,window_id}:{}), ...('session' in schema(method)?{session}:{}), ...params,
    }),{signal:AbortSignal.timeout(15000)})
    const result = JSON.parse(reply.rawJson)
    if (result.isError) throw Error(method + ': ' + result.content?.[0]?.text?.slice(0,350))
    return result
  }
  await call('start_session',{},false)
  await call('list_windows',{pid},false)
  console.log('CU_STEP capture')
  const view = await call('get_window_state',{include_screenshot:true,include_accessibility_tree:true})
  assert.ok(view.content.some(c => c.type === 'image' && c.data?.length > 80))
  console.log('PASS native CUA capture of the test window')
  console.log('CU_STEP delivery')
  await call('click',{x:152,y:95,delivery_mode:'background'})
  console.log('CU_STEP receipt')
  assert.equal(await next(),'FIXTURE_CLICKED')
  console.log('PASS native CUA background click confirmed by the target window')
} finally {
  lines.close()
  child.kill()
  await driver.shutdown()
  driver.uniffiDestroy()
}
