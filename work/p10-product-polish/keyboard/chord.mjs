// CuaDriver 0.28 represents modifiers separately from the key name.
import { realpathSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
const {HOME, DISPLAY, XAUTHORITY} = process.env
if (!/^\/tmp\/hive-cu\.\w+$/.test(HOME) || !/^:\d+$/.test(DISPLAY) ||
    !XAUTHORITY?.startsWith('/tmp/xvfb-run.')) throw Error('Private display required')
const [app, pid, modifier, key] = process.argv.slice(2)
if (realpathSync('/proc/'+pid+'/exe') !== app+'/dsbot' ||
    realpathSync('/proc/'+pid+'/cwd') !== HOME+'/.local/share/hivebot-local-03') throw Error('Wrong window')
const {CuaDriver} = await import(pathToFileURL(app+'/resources/app/node_modules/@trycua/cua-driver/dist/index.js'))
const driver = CuaDriver.create()
const call = async (name, args) => JSON.parse((await driver.callTool(name, JSON.stringify(args))).rawJson)
const list = (await call('list_windows', {})).structuredContent.windows
const win = list.find(w => w.pid === Number(pid) && w.width > 650 && /DS Bot/.test(w.title))
if (!win) throw Error('Missing team window')
const result = await call('press_key', {window_id:win.window_id, pid:win.pid, delivery_mode:'foreground',
  modifiers:[modifier], key})
console.log(modifier,key,result.content[0].text.slice(0,145))
process.exit(result.isError ? 1 : 0)
