// 启动后不同时刻各发一句话，看插件的记账漏了哪几句。用法：node startup-race.mjs <url 文件> <间隔毫秒,逗号分隔>
import { readFileSync } from 'node:fs';
const [urlf, spec] = process.argv.slice(2);
const U = readFileSync(urlf, 'utf8').trim();
const PORT = U.match(/:(\d+)/)[1], TOKEN = U.match(/token=([^ &]+)/)[1];
const BASE = 'http://127.0.0.1:' + PORT;
const T0 = Date.now();
const r1 = await fetch(BASE + '/?token=' + TOKEN, { redirect: 'manual' });
const cookie = (r1.headers.get('set-cookie') || '').split(';')[0];
const call = (endpoint, payload) => fetch(BASE + '/api/bot', { method: 'POST', headers: { 'content-type': 'application/json', cookie }, body: JSON.stringify({ endpoint, payload }) }).then(r => r.json());
const st = await call('state', { since: 0 });
const chiefId = st.value.mainBotIds[0];
for (const ms of spec.split(',').map(Number)) {
  const wait = ms - (Date.now() - T0);
  if (wait > 0) await new Promise(r => setTimeout(r, wait));
  const r = await call('send', { sessionId: chiefId, text: 'startup-race probe at +' + ms + 'ms: reply with one word only' });
  console.log('sent at +' + (Date.now() - T0) + 'ms ok=' + r.ok);
}
