import { readFileSync } from 'node:fs';
const U = readFileSync(process.argv[2], 'utf8').trim();
const PORT = U.match(/:(\d+)/)[1], TOKEN = U.match(/token=([^ &]+)/)[1];
const BASE = 'http://127.0.0.1:' + PORT;
const r1 = await fetch(BASE + '/?token=' + TOKEN, { redirect: 'manual' });
const cookie = (r1.headers.get('set-cookie') || '').split(';')[0];
const call = (endpoint, payload) => fetch(BASE + '/api/bot', { method: 'POST', headers: { 'content-type': 'application/json', cookie }, body: JSON.stringify({ endpoint, payload }) }).then(r => r.json());
const st = await call('state', { since: 0 });
const chief = st.value.mainBotIds[0];
const before = (Array.isArray(st.value.bots) ? st.value.bots : Object.values(st.value.bots || {})).find(b => b.id === chief)?.sessionId;
// 等这一轮说完（DS-Bot：turn 没结束不给开新段）
const empty = o => !o || Object.keys(o).length === 0;
let i = 0; for (; i < 180; i++) { const s = await call('state', { since: 0 }); const w = s.value.work || {}; if (empty(w.turns) && empty(w.delegations) && empty(s.value.sessionQueues)) break; await new Promise(r => setTimeout(r, 500)); }
console.log('waited ' + i * 500 + 'ms for idle');
let r = await call('new-part', { botId: chief, manual: true });
let k = 0; for (; k < 120 && r.ok === false; k++) { await new Promise(r => setTimeout(r, 1000)); r = await call('new-part', { botId: chief, manual: true }); }
console.log('retried ' + k + 's until accepted');
await new Promise(r => setTimeout(r, 4000));
const st2 = await call('state', { since: 0 });
const after = (Array.isArray(st2.value.bots) ? st2.value.bots : Object.values(st2.value.bots || {})).find(b => b.id === chief)?.sessionId;
console.log('response ' + JSON.stringify(r).slice(0, 300));
console.log('new-part ok=' + r.ok + ' session ' + String(before).slice(8, 16) + ' -> ' + String(after).slice(8, 16));
