#!/usr/bin/env node
// 通用的「看窗口、点窗口」小工具（只依赖 Node 22 自带的 fetch / WebSocket）。
// 这不是那个项目的一部分：它相当于人的眼睛和鼠标，通过 CDP 操作 Electron / Chromium 窗口。
// 用法见 ui --help。环境变量：UI_PORT（默认 9333）、PAGE（窗口序号）。
import fs from 'node:fs';

const PORT = Number(process.env.UI_PORT || 9333);
const [, , cmd, ...rest] = process.argv;

const HELP = [
  '用法：',
  '  ui pages                      列出这个调试口上的窗口（序号、标题、地址）',
  '  ui text [窗口]                读出窗口里看得见的文字（相当于看屏幕）',
  '  ui shot <文件.png> [窗口]     截图存成 PNG（可以再看图）',
  '  ui click "<文字>" [窗口]      点一下写着这段文字的那个东西（按钮、菜单项、链接……）',
  '  ui click-at <x> <y> [窗口]    按坐标点',
  '  ui type "<文字>" [窗口]       往现在聚焦的输入框里打字（先 click 到输入框）',
  '  ui key <键名> [窗口]          按一个键：Enter、Escape、Tab、Backspace、ArrowDown、ArrowUp、Space',
  '  ui wait "<文字>" [秒] [窗口]  等窗口里出现这段文字（默认最多 30 秒）；等到退出码 0，没等到 4',
  '窗口：不写就是地址以 http://127.0.0.1 开头的那个（团队窗口）；没有就是第一个。也可以用环境变量 PAGE=序号。',
  '被操作的程序启动时要带 --remote-debugging-port=<端口>（这里默认按 9333 连，可以用 UI_PORT 改）。',
].join('\n');

async function main() {
  if (!cmd || cmd === '--help' || cmd === '-h') { console.log(HELP); return 0; }
  const list = await (await fetch('http://127.0.0.1:' + PORT + '/json/list')).json().catch(() => null);
  if (!Array.isArray(list)) { console.error('连不上 127.0.0.1:' + PORT + ' 上的调试口——被操作的程序带着 --remote-debugging-port=' + PORT + ' 启动了吗？'); return 2; }
  const pages = list.filter((t) => t.type === 'page');
  if (!pages.length) { console.error('调试口上还没有窗口。'); return 3; }
  const nums = rest.filter((a) => /^\d+(\.\d+)?$/.test(a)).map(Number);
  const words = rest.filter((a) => !/^\d+(\.\d+)?$/.test(a));
  const arg = () => words[0];
  let n = cmd === 'wait' ? nums[1] : nums[0];
  if (n === undefined && process.env.PAGE !== undefined && process.env.PAGE !== '') n = Number(process.env.PAGE);
  const page = n !== undefined ? pages[n] : (pages.find((p) => p.url.startsWith('http://127.0.0.1')) || pages[0]);
  if (!page) { console.error('没有第 ' + n + ' 个窗口（一共 ' + pages.length + ' 个）。'); return 3; }

  if (cmd === 'pages') {
    pages.forEach((p, i) => console.log(i + '\t' + p.title + '\t' + p.url + (p === page ? '\t(默认)' : '')));
    return 0;
  }
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = () => no(new Error('连不上窗口')); });
  let seq = 0; const waiting = new Map();
  ws.onmessage = (e) => { const m = JSON.parse(e.data); const w = waiting.get(m.id); if (w) { waiting.delete(m.id); w(m); } };
  const send = (method, params = {}) => new Promise((ok) => { const id = ++seq; waiting.set(id, ok); ws.send(JSON.stringify({ id, method, params })); });
  const evalJs = async (expression) => {
    const m = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (m.error) throw new Error(m.error.message);
    const r = m.result;
    if (r.exceptionDetails) throw new Error('页面里出错：' + ((r.exceptionDetails.exception && r.exceptionDetails.exception.description) || r.exceptionDetails.text));
    return r.result.value;
  };
  const click = async (x, y) => {
    await send('Page.bringToFront');
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
  };
  const KEYS = { Enter: 13, Escape: 27, Tab: 9, Backspace: 8, ArrowDown: 40, ArrowUp: 38, ArrowLeft: 37, ArrowRight: 39, Space: 32 };
  const press = async (name, text) => {
    const base = { key: name === 'Space' ? ' ' : name, code: name === 'Space' ? 'Space' : name, windowsVirtualKeyCode: KEYS[name] || 0 };
    await send('Input.dispatchKeyEvent', Object.assign({ type: 'keyDown' }, base, text !== undefined ? { text, unmodifiedText: text } : {}));
    await send('Input.dispatchKeyEvent', Object.assign({ type: 'keyUp' }, base));
  };
  const typeText = async (text) => {
    await send('Page.bringToFront');
    for (const ch of text) {
      if (ch === '\n') { await press('Enter'); continue; }
      await send('Input.dispatchKeyEvent', { type: 'keyDown', key: ch, text: ch, unmodifiedText: ch });
      await send('Input.dispatchKeyEvent', { type: 'keyUp', key: ch });
    }
  };
  const FIND = '(() => { const want = WANT; const vis = (e) => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== "hidden" && s.display !== "none" && Number(s.opacity) > 0.05; }; const all = [...document.querySelectorAll("body *")].filter((e) => vis(e) && (e.innerText || "").trim().includes(want)); if (!all.length) return null; let best = null; for (const e of all) { const r = e.getBoundingClientRect(); const t = (e.innerText || "").trim(); const score = t.length + (r.width * r.height) / 50; if (!best || score < best.score) best = { e, score }; } best.e.scrollIntoView({ block: "center", inline: "center" }); const r = best.e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, tag: best.e.tagName, text: (best.e.innerText || "").trim().slice(0, 60) }; })()';
  const BODY = 'document.body ? document.body.innerText : ""';
  let rc = 0;
  try {
    if (cmd === 'text') {
      process.stdout.write(String(await evalJs(BODY)) + '\n');
    } else if (cmd === 'eval') {
      console.log(JSON.stringify(await evalJs(String(arg())), null, 1));
    } else if (cmd === 'shot') {
      const m = await send('Page.captureScreenshot', { format: 'png' });
      fs.writeFileSync(String(arg()), Buffer.from(m.result.data, 'base64'));
      console.log('存好了：' + arg());
    } else if (cmd === 'click-at') {
      await click(nums[0], nums[1]); console.log('点了 ' + nums[0] + ',' + nums[1]);
    } else if (cmd === 'click') {
      const want = String(arg());
      const pt = await evalJs(FIND.replace('WANT', JSON.stringify(want)));
      if (!pt) { console.error('窗口里没找到写着「' + want + '」的东西。'); rc = 5; }
      else { await click(pt.x, pt.y); console.log('点了 <' + pt.tag + '> ' + pt.text.replace(/\n/g, ' ')); }
    } else if (cmd === 'type') {
      await typeText(String(arg())); console.log('打好了 ' + String(arg()).length + ' 个字符');
    } else if (cmd === 'key') {
      const name = String(arg());
      await press(name, name === 'Space' ? ' ' : undefined); console.log('按了 ' + name);
    } else if (cmd === 'wait') {
      const want = String(arg());
      const secs = nums[0] !== undefined ? nums[0] : 30;
      const t0 = Date.now();
      for (;;) {
        if (String(await evalJs(BODY)).includes(want)) { console.log('等到了（' + ((Date.now() - t0) / 1000).toFixed(1) + ' 秒）'); break; }
        if (Date.now() - t0 > secs * 1000) { console.error('等了 ' + secs + ' 秒没看到「' + want + '」。'); rc = 4; break; }
        await new Promise((r) => setTimeout(r, 400));
      }
    } else { console.error('不认识的命令：' + cmd + '\n' + HELP); rc = 1; }
  } finally { ws.close(); }
  return rc;
}
main().then((rc) => { process.exit(rc); }, (e) => { console.error('出错：' + e.message); process.exit(1); });
