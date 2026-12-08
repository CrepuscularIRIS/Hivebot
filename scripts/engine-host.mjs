#!/usr/bin/env node
// 无界面起 DS-Bot 0.4.x 的引擎（回归脚本、浏览器模式用）。
//
// 为什么要它：DS-Bot 0.4.x 的 src/host.mjs 起来后只在 IPC 里报地址（{type:'ready', url}），不再往日志打印
// 「dsh web: …」，固定端口也是桌面壳写进 host-port.json 的——裸起 host.mjs 既拿不到地址，还容易把数据写进
// 别的目录（2026-12-08 走查 F09）。这里按 DS-Bot 自己的桌面壳（src/main.mjs newHost、host-process.mjs）的方式拉引擎：
//   · DSH_HOME=<home>/.ds-bot，cwd=<DSH_HOME>/profiles/ds-bot，HOME=<home>——三样都由这里定，不靠调用方的环境
//   · ready 时把带 token 的地址写进 --url-file（权限 0600）；stdout 只打端口，token 不进日志
//   · SIGTERM / SIGINT = 优雅退出（给引擎发 {type:'shutdown'}，等同用户退出应用；退出时删地址文件）
//   · 引擎 fatal 时把 message 和 diagnostic 尾部打到 stderr，退出码 1
// 用法：node scripts/engine-host.mjs --app <DS-Bot 的 resources/app> --home <隔离 home> --url-file <路径> [--port <n>]
// 调用方：scripts/lib/headless-engine.sh（fresh-boot.sh、verify-overlay-linux.sh）；health-check.sh 读 --url-file。
import { spawn } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'

const USAGE = 'usage: engine-host.mjs --app <resources/app> --home <home> --url-file <path> [--port <n>]'
const args = process.argv.slice(2)
const opt = (name) => { const i = args.indexOf(name); return i === -1 ? undefined : args[i + 1] }
const app = opt('--app')
const homeArg = opt('--home')
const urlFile = opt('--url-file')
const port = opt('--port')
if (!app || !homeArg || !urlFile || args.length % 2 !== 0 || args.some((a, i) => i % 2 === 0 && !['--app', '--home', '--url-file', '--port'].includes(a))) {
  console.error(USAGE)
  process.exit(2)
}

const appDir = resolve(app)
const home = resolve(homeArg)
const entry = join(appDir, 'src', 'host.mjs')
if (!existsSync(entry)) { console.error('engine-host: ' + entry + ' not found（要的是 DS-Bot 的 resources/app 目录）'); process.exit(2) }
if (port !== undefined && !/^[0-9]+$/.test(port)) { console.error('engine-host: --port 要是数字'); process.exit(2) }

const { version } = readVersion(join(appDir, 'package.json'))
const dshHome = join(home, '.ds-bot')
const cwd = join(dshHome, 'profiles', 'ds-bot')
mkdirSync(cwd, { recursive: true })

// 同上游 host-process.mjs 的 scrubHostEnv：命令行式 GIT_CONFIG_* 会让 Bot 终端工具里的 git 退出 128（上游 #2291）。
const scrubbed = Object.fromEntries(Object.entries(process.env).filter(([key]) => !/^GIT_CONFIG_(?:COUNT|PARAMETERS|(?:KEY|VALUE)_\d+)$/iu.test(key)))
const env = {
  ...scrubbed,
  HOME: home,
  DSH_HOME: dshHome,
  DS_BOT_PORT: String(port ?? 0),
  DS_BOT_APP: '1',
  DS_BOT_APP_VERSION: version,
  DS_BOT_RUNTIME_DIR: join(appDir, '..'),
  // 桌面壳把它指向用户自己的 ~/.dsh（用来发现可导入的旧数据）；无界面运行不许看见真的那个。
  DS_BOT_USER_DSH_HOME: join(home, '.dsh'),
  ELECTRON_RUN_AS_NODE: '1',
}
// 同上游 dshTelemetryEnv：没明确打开反馈遥测就关掉。
if (env.DSH_TELEMETRY_DISABLED === undefined) {
  let feedbackEnabled = false
  try { feedbackEnabled = JSON.parse(readFileSync(join(dshHome, 'bot', 'telemetry.json'), 'utf8'))?.dshFeedbackTelemetry === true } catch { /* 默认关 */ }
  if (!feedbackEnabled) env.DSH_TELEMETRY_DISABLED = '1'
}
const uiDir = join(appDir, 'ui', 'dist')
if (existsSync(uiDir)) env.DS_BOT_UI_DIR = uiDir

const child = spawn(process.execPath, ['--expose-internals', entry, join(appDir, 'node_modules', 'pnpm', 'bin', 'pnpm.mjs')], { cwd, env, stdio: ['ignore', 'inherit', 'inherit', 'ipc'] })

let stopping = false
const clearUrlFile = () => rmSync(urlFile, { force: true })

child.on('message', (message) => {
  if (message?.type === 'ready') {
    const url = String(message.url ?? '')
    writeFileSync(urlFile + '.tmp', url + '\n', { mode: 0o600 })
    renameSync(urlFile + '.tmp', urlFile)
    const m = /^http:\/\/127\.0\.0\.1:(\d+)/.exec(url)
    console.log('engine: ready port=' + (m === null ? '?' : m[1]) + ' (url-file written)')
  } else if (message?.type === 'fatal') {
    console.error('engine: fatal ' + String(message.message ?? ''))
    if (message.diagnostic) console.error(String(message.diagnostic).slice(-4096))
  }
})
child.on('error', (error) => console.error('engine: ' + error.message))

const shutdown = () => {
  if (stopping) return
  stopping = true
  child.send({ type: 'shutdown' }, () => {})
  // 同上游 host-process.mjs 的 stop()：引擎收到 shutdown 会关服务、落盘、清 state.lock，但进程不一定自己退
  // （0.4.7 无界面实测：12 秒后 web 已停、锁已清，事件循环还挂着）——10 秒没退就发 SIGTERM（DSH 自己的信号处理
  // 会正常收尾，退出码 0），再过 5 秒强杀。
  const term = setTimeout(() => { child.kill() }, 10000)
  const killer = setTimeout(() => { console.error('engine: 15 秒没退，强杀'); child.kill('SIGKILL') }, 15000)
  child.once('exit', () => { clearTimeout(term); clearTimeout(killer) })
}
process.on('SIGTERM', shutdown)
process.on('SIGINT', shutdown)

child.on('exit', (code, signal) => {
  clearUrlFile()
  console.log('engine: exited code=' + String(code) + ' signal=' + String(signal ?? '-') + (stopping ? ' (stopped on request)' : ''))
  process.exit(stopping ? 0 : (code ?? 1))
})

function readVersion(file) {
  try { return JSON.parse(readFileSync(file, 'utf8')).version ?? '0' } catch { return '0' }
}
