// 优雅退出：对浏览器级 CDP 端点发 Browser.close。用法：node close-browser.mjs <端口>
const v = await (await fetch('http://127.0.0.1:' + process.argv[2] + '/json/version')).json()
const ws = new WebSocket(v.webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('ws')) })
ws.send(JSON.stringify({ id: 1, method: 'Browser.close' }))
await new Promise(r => setTimeout(r, 1500))
console.log('Browser.close sent')
