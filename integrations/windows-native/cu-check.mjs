// Run from the installed app (Electron in host mode) with this module on stdin.
// No team, catalog of open windows, screen pixels, clipboard or input events.
let stage = 'registry'
try {
  const registry = await import('@deepseek-ai/dsh-computer-use')
  if (typeof registry.default !== 'function') throw Error()
  stage = 'experimental-provider'
  const provider = await import('@deepseek-ai/dsh-experimental-computer-use-cua-driver-native')
  if (provider.name !== 'experimental-computer-use-cua-driver-native' || typeof provider.apply !== 'function') throw Error()
  stage = 'native-binding'
  const { CuaDriver } = await import('@trycua/cua-driver')
  const driver = CuaDriver.create(undefined)
  try {
    stage = 'tool-catalog'
    const { tools } = JSON.parse(await driver.listToolsJson({ signal: AbortSignal.timeout(8000) }))
    const names = new Set(tools.map(tool => tool.name))
    if (names.size !== tools.length || !['list_windows', 'get_window_state', 'click', 'type_text'].every(name => names.has(name))) throw Error()
    stage = 'shutdown'
  } finally {
    try { await driver.shutdown() } finally { driver.uniffiDestroy() }
  }
  console.log('CU_OK')
} catch {
  console.log('CU_FAIL ' + stage)
  process.exitCode = 1
}
