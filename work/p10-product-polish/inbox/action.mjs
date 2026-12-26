// One foreground click in the disposable Electron replay window only.
import { realpathSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
import { strict as assert } from 'node:assert'

const [app,home,button,left,top] = process.argv.slice(2)
const { DISPLAY, XAUTHORITY, INNER } = process.env
assert(/^:\d+$/.test(DISPLAY) && DISPLAY !== INNER && XAUTHORITY?.startsWith('/tmp/xvfb-run.'))
assert(/^\/tmp\/hive-agent-[\w-]+$/.test(home) && realpathSync(home) === home)
assert(['left','right'].includes(button))
const {CuaDriver} = await import(pathToFileURL(realpathSync(app)+'/resources/app/node_modules/@trycua/cua-driver/dist/index.js'))
const d = CuaDriver.create()
const tool = async (name, args) => JSON.parse((await d.callTool(name, JSON.stringify(args))).rawJson)
const windows = (await tool('list_windows',{})).structuredContent.windows
const targets = windows.filter(w=>w.pid && w.width>650 && /DS Bot/.test(w.title) &&
  realpathSync('/proc/'+w.pid+'/cwd')===home && realpathSync('/proc/'+w.pid+'/exe')===realpathSync(app)+'/dsbot')
assert.equal(targets.length,1)
const {window_id,pid,width,height} = targets[0]
const x=Number(left), y=Number(top)
assert(x>=0 && y>=0 && x<width && y<height)
const result = await tool('click',{window_id,pid,x,y,button,delivery_mode:'foreground'})
assert(!result.isError, result.content?.[0]?.text)
console.log('CU',button,x,y,result.content[0].text.slice(0,90))
process.exit(0)
