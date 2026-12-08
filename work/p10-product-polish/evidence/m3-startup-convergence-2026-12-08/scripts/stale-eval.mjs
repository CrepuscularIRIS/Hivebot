// 升级场景复现用的两个动作。make：生成 Chief、选模型、等开场、发一句要派活的话。after：升级重启后再发一句。
const [mode, urlf] = process.argv.slice(2);
import { readFileSync } from 'node:fs';
const U = readFileSync(urlf, 'utf8').trim();
const PORT = U.match(/:(\d+)/)[1], TOKEN = U.match(/token=([^ &]+)/)[1];
const BASE = 'http://127.0.0.1:' + PORT;
const r1 = await fetch(BASE + '/?token=' + TOKEN, { redirect: 'manual' });
const cookie = (r1.headers.get('set-cookie') || '').split(';')[0];
const call = (endpoint, payload) => fetch(BASE + '/api/bot', { method: 'POST', headers: { 'content-type': 'application/json', cookie }, body: JSON.stringify({ endpoint, payload }) }).then(r => r.json());
const st = await call('state', { since: 0 });
const chiefId = st.value ? (st.value.mainBotIds || [])[0] : null;
if (!chiefId) { console.log('no chief'); process.exit(1); }
if (mode === 'make') {
  const pick = await call('update-bot', { id: chiefId, model: 'glm-5.3-flash' });
  if (!pick.ok) { console.log('pick failed', JSON.stringify(pick).slice(0, 200)); process.exit(1); }
  await new Promise(r => setTimeout(r, 9000));
  const sent = await call('send', { sessionId: chiefId, text: 'Please have a worker Bot look through the team workspace and draft a short summary of what is there.' });
  console.log('sent', JSON.stringify(sent).slice(0, 120));
} else {
  const sent = await call('send', { sessionId: chiefId, text: 'In one short line: who are you and what do you run for me?' });
  console.log('sent', JSON.stringify(sent).slice(0, 120));
}
