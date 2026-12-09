// gateway-proxy.mjs <监听端口> <上游 host:port> <控制文件>
// 故障注入用的可开关转发：把 <监听端口> 上的 TCP 连接原样转给上游网关；控制文件里写什么，它就是什么状态（每 0.2 秒读一次）：
//   up    正常转发
//   down  网关停：关掉监听（新连接被拒），已有连接全部断开——HTTP 的长连接要一起断，否则已经连着的请求还能成功
//   hole  断网：接受连接但永不应答（相当于数据包被丢弃）
//   quit  关掉并退出
// 只做字节转发，不看内容；日志里没有请求内容，也没有 key。
import net from 'node:net'
import fs from 'node:fs'
const [listen, upstream, ctl] = process.argv.slice(2)
const [host, port] = String(upstream).split(':')
const sockets = new Set()
let mode = 'up'
const track = s => { sockets.add(s); s.on('close', () => sockets.delete(s)); s.on('error', () => {}); return s }
const server = net.createServer(client => {
  track(client)
  if (mode === 'hole') return
  if (mode === 'down') { client.destroy(); return }
  const target = track(net.connect(Number(port), host))
  target.on('error', () => client.destroy())
  client.pipe(target); target.pipe(client)
})
const listenAgain = () => server.listen(Number(listen), '127.0.0.1', () => console.log(new Date().toISOString(), 'listening', listen, '->', upstream))
const apply = want => {
  mode = want
  for (const s of sockets) s.destroy()
  if (want === 'down' && server.listening) server.close()
  else if (want !== 'down' && !server.listening) listenAgain()
  console.log(new Date().toISOString(), 'mode', want, 'open sockets after switch', sockets.size)
}
server.on('error', e => console.log(new Date().toISOString(), 'server error', e.code))
listenAgain()
setInterval(() => {
  let want
  try { want = fs.readFileSync(ctl, 'utf8').trim() } catch { want = mode }
  if (!['up', 'down', 'hole', 'quit'].includes(want) || want === mode) return
  apply(want)
  if (want === 'quit') { for (const s of sockets) s.destroy(); server.close(); setTimeout(() => process.exit(0), 300) }
}, 200)
