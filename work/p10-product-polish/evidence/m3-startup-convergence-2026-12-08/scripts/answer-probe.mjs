// 发一句话，等 Chief 的新回复落进会话文件；再试开新段。用法：node answer-probe.mjs <url 文件> <会话文件>
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
const [urlf, sess] = process.argv.slice(2);
const U = readFileSync(urlf, 'utf8').trim();
const PORT = U.match(/:(\d+)/)[1], TOKEN = U.match(/token=([^ &]+)/)[1];
const BASE = 'http://127.0.0.1:' + PORT;
const r1 = await fetch(BASE + '/?token=' + TOKEN, { redirect: 'manual' });
const cookie = (r1.headers.get('set-cookie') || '').split(';')[0];
const call = (endpoint, payload) => fetch(BASE + '/api/bot', { method: 'POST', headers: { 'content-type': 'application/json', cookie }, body: JSON.stringify({ endpoint, payload }) }).then(r => r.json());
const st = await call('state', { since: 0 });
const chief = st.value.mainBotIds[0];
const events = () => execFileSync('/home/lingxufeng/miniconda3/bin/zstd', ['-dc', sess], { maxBuffer: 64e6 }).toString().split('\n').filter(Boolean).map(l => { try { return JSON.parse(l) } catch { return {} } });
const before = events().length;
const T0 = Date.now();
const sent = await call('send', { sessionId: chief, text: 'In one short line: who are you and what do you run for me?' });
console.log('sent ok=' + sent.ok + ' at +' + (Date.now() - T0) + 'ms');
let answer = -1, ended = -1;
for (let i = 0; i < 240 && ended < 0; i++) {
  await new Promise(r => setTimeout(r, 500));
  const ev = events().slice(before);
  if (answer < 0 && ev.some(e => e.type === 'assistant/message')) answer = Date.now() - T0;
  const end = ev.find(e => e.type === 'turn/end');
  if (end) { ended = Date.now() - T0; console.log('turn/end', JSON.stringify(end.data).slice(0, 160)); }
}
console.log('assistant message at +' + answer + 'ms, turn end at +' + ended + 'ms');
const np = await call('new-part', { botId: chief, manual: true });
console.log('new-part ->', JSON.stringify(np).slice(0, 160));
