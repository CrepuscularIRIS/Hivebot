
// 测「Chief 出现 → 插件 masterId 绑到 Chief」的延迟。用法：node bind-latency.mjs <engine.url 文件> <home>
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
const [urlf, home] = process.argv.slice(2);
const URL_ = readFileSync(urlf, 'utf8').trim();
const PORT = URL_.match(/:(\d+)/)[1], TOKEN = URL_.match(/token=([^ &]+)/)[1];
const BASE = 'http://127.0.0.1:' + PORT;
const T0 = Date.now();
const r1 = await fetch(BASE + '/?token=' + TOKEN, { redirect: 'manual' });
const cookie = (r1.headers.get('set-cookie') || '').split(';')[0];
const orch = () => fetch(BASE + '/orchestrator/api/state', { headers: { 'x-orchestrator-request': '1', cookie, origin: BASE } }).then(r => r.json()).catch(() => null);
const before = await orch();
const st = await fetch(BASE + '/api/bot', { method: 'POST', headers: { 'content-type': 'application/json', cookie }, body: JSON.stringify({ endpoint: 'state', payload: { since: 0 } }) }).then(r => r.json());
const chiefId = st.value ? (st.value.mainBotIds || [])[0] : null;
const tChiefReq = Date.now() - T0;
let tState = -1, sessionId = null, bound = -1, last = '';
const statePath = join(home, '.ds-bot', 'bot', 'state.json');
for (;;) {
  const now = Date.now() - T0;
  if (tState < 0 && existsSync(statePath)) {
    try { const s = JSON.parse(readFileSync(statePath, 'utf8')); if ((s.mainBotIds || [])[0]) { tState = now; sessionId = s.bots?.[chiefId]?.sessionId ?? null; } } catch {}
  }
  const o = await orch();
  const m = o ? String(o.masterId) : '';
  if (m !== last) { console.log('  t=' + now + 'ms masterId=' + m.slice(0, 22) + ' setup=' + (o && o.setup)); last = m; }
  if (chiefId && (m === chiefId || (sessionId && m === sessionId))) { bound = Date.now() - T0; break; }
  if (now > 95000) break;
  await new Promise(r => setTimeout(r, 100));
}
console.log(JSON.stringify({ before: String(before && before.masterId).slice(0, 22), chiefId: chiefId && chiefId.slice(0, 18), sessionId: sessionId && sessionId.slice(0, 18), tChiefReq, tState, bound, fromState: tState >= 0 && bound >= 0 ? bound - tState : null }));
process.exit(bound >= 0 ? 0 : 1);
