// Boot the shipped host from the actual staged directory. No user HOME, .env, or model.
import assert from 'node:assert/strict'
import { fork } from 'node:child_process'
import { once } from 'node:events'
import { mkdtemp, mkdir, rm } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { tmpdir } from 'node:os'
import { pathToFileURL } from 'node:url'

const resources = resolve(process.argv[2], 'resources')
const app = join(resources, 'app')
const home = await mkdtemp(join(tmpdir(), 'hive-engine-'))
const workspace = join(home, 'workspace')
const data = join(home, '.ds-bot')

async function boot() {
  const child = fork(join(app, 'src/host.mjs'), [join(app, 'node_modules/pnpm/bin/pnpm.mjs')], {
    execArgv: ['--expose-internals'],
    cwd: workspace, silent: true,
    execPath: join(resources, 'primary-runtime/dependencies/node/bin/node'),
    env: {
      HOME: home, PATH: '/usr/bin:/bin', LANG: 'C.UTF-8', DSH_HOME: data,
      DS_BOT_HOME: data, DS_BOT_PORT: '0', DS_BOT_APP: '1', DS_BOT_APP_VERSION: '0.4.15',
      DS_BOT_WORKSPACE: workspace, DS_BOT_UI_DIR: join(app, 'ui/dist'),
      DS_BOT_RUNTIME_DIR: resources, DS_BOT_APP_USER_DATA: join(home, 'shell'),
      DS_BOT_TELEMETRY_DISABLED: '1', DSH_TELEMETRY_DISABLED: '1',
    },
  })
  // Keep credentials out of diagnostics, including error messages and assertions.
  child.stdout.resume()
  child.stderr.resume()
  const exit = once(child, 'exit')
  let checked = false
  try {
    const ready = new Promise((resolve, reject) => {
      child.on('message', message => {
        if (message.type === 'ready') resolve(message)
        if (message.type === 'fatal') reject(Error('Host reported fatal startup error'))
        // No Electron account broker in this isolated check. Never grant account access.
        if (message.type === 'ds-bot:chatgpt' && child.connected) {
          child.send({ type: 'ds-bot:chatgpt-response', id: message.id,
            error: { state: 'temporarily-unavailable', message: 'Offline test' } })
        }
      })
      AbortSignal.timeout(35000).addEventListener('abort', () => reject(Error('Host timeout')))
    })
    const msg = await Promise.race([
      ready, exit.then(() => { throw Error('Host exited before reporting ready') }),
    ])
    assert.equal(msg.type, 'ready')
    const url = new URL(msg.url)
    assert.ok(url.protocol === 'http:' && url.hostname === '127.0.0.1' && url.pathname === '/'
      && url.port && url.searchParams.has('token') && !url.username && !url.password)
    const root = url.origin
    const request = async (path, options = {}) => {
      // Only log a fixed phase. The login URL and cookie are private.
      const phase = path === '/api/bot' ? (options.headers?.cookie ? 'state' : 'anonymous API')
        : path === '/' ? (options.headers?.cookie ? 'desktop' : 'anonymous page') : 'local sign-in'
      const start = performance.now()
      try {
        const result = await fetch(root + path, {
          ...options, redirect: 'manual', signal: AbortSignal.timeout(8000),
        })
        console.log('Probe', phase, result.status, Math.round(performance.now()-start), 'ms')
        return result
      } catch (error) {
        throw Error('Probe failed at ' + phase + (error.name === 'TimeoutError' ? ' (8s timeout)' : ' (transport)'))
      }
    }
    const state = cookie => request('/api/bot', {
      method: 'POST', body: JSON.stringify({ endpoint: 'state', payload: { since: 0 } }),
      headers: { 'content-type': 'application/json', origin: root, ...(cookie && { cookie }) },
    })
    assert.equal((await request('/')).status, 401)
    assert.equal((await state()).status, 401)
    const login = await request('/' + url.search)
    assert.equal(login.status, 303)
    const cookie = login.headers.get('set-cookie')?.split(';')[0]
    assert.ok(cookie)
    const page = await request('/', { headers: { cookie } })
    assert.equal(page.status, 200)
    assert.ok((await page.text()).includes('<html'))
    const response = await state(cookie)
    assert.equal(response.status, 200)
    const {ok, value} = await response.json()
    assert.ok(ok && value?.computer?.enabled === false)
    checked = true
    console.log('PASS host: anonymous HTML/API 401, official sign-in 303, HTML/API 200, CU disabled')
  } finally {
    if (child.connected) child.send({ type: 'shutdown' })
    const timer = setTimeout(() => child.kill('SIGKILL'), 12000)
    try {
      const [code] = await exit
      if (checked) assert.equal(code, 0)
    } finally {
      clearTimeout(timer)
    }
  }
}

try {
  const { classify, levelAllows } = await import(pathToFileURL(
    join(app, 'node_modules/ds-bot/src/host/computer/catalog.js')))
  for (const method of ['click', 'type_text', 'press_key', 'hotkey']) {
    const kind = args => classify('cua_driver_native__' + method, args).kind
    assert.equal(kind({}), 'background')
    assert.equal(kind({ delivery_mode: 'background' }), 'background')
    for (const args of [{ foreground: true }, { delivery_mode: 'foreground' },
      { foreground: false, delivery_mode: 'foreground' }, { delivery_mode: 'unexpected' }]) {
      assert.equal(kind(args), 'foreground')
      assert.equal(levelAllows('background', kind(args)), false)
      assert.equal(levelAllows('foreground', kind(args)), true)
    }
  }
  console.log('PASS native driver delivery modes respect DS Bot levels')
  await mkdir(workspace)
  await boot()
  await boot()
  console.log('PASS clean home and restart')
} finally {
  await rm(home, { recursive: true, force: true })
}
