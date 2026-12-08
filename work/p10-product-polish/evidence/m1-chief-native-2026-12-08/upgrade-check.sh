#!/usr/bin/env bash
# 旧 home 升级实测（p10，2026-12-08）：Chief 曾被旧版插件接管的 home，装上新版插件、重启引擎、再跟 Chief 说一句话，
# 读它最新一次请求实际用的系统提示和工具清单——应当回到 DS-Bot 原生。
# 用法：REPO=<仓库> TRIAL=<DS-Bot 0.4.7 解包目录> bash upgrade-check.sh <旧 home 的副本>
# 退出码：0 = 升级并重启后 Chief 是原生的；其它 = 不是。
set -u
REPO="${REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)}"
TRIAL="${TRIAL:-/tmp/bot-demo-047}"
H="${1:?用法: upgrade-check.sh <home>}"
export DSH_LITELLM_API_KEY="${DSH_LITELLM_API_KEY:-$(grep LITELLM_MASTER_KEY "$REPO/app/ui/.env" | cut -d= -f2)}"
PROBE=$TRIAL/upgrade-probe
rm -rf "$PROBE"; mkdir -p "$PROBE"; ln -s "$H" "$PROBE/home-fresh"
probe() { DSBOT_TRIAL="$PROBE" python3 "$REPO/scripts/fresh_boot_evidence.py" "$@" 2>&1 | sed -E 's/token=[^ ]+/token=<hidden>/g'; return "${PIPESTATUS[0]}"; }
echo "== 0) 升级前：上一次运行留在会话文件里的记录（预期：不是原生的）"
probe --chief-native; echo "rc=$?"
echo "== 1) 装新版插件（源码目录取仓库里的 app/superagent）"
"$REPO/scripts/dsbot-provision/provision.sh" "$H" --app-dir "$TRIAL/squashfs-root/resources/app" > "$TRIAL/upgrade-provision.out" 2>&1; PRC=$?
grep -E 'plugin:  (installed|up to date)|FAIL' "$TRIAL/upgrade-provision.out" | cut -c1-110
echo "provision rc=$PRC"
[ "$PRC" -eq 0 ] || { echo "安装器失败——后面不测了（这不是本次改动要验的东西）。pnpm 输出尾部："; tail -n 12 "$TRIAL/upgrade-provision.out" | cut -c1-160; exit 2; }
ENGINE_NODE=$TRIAL/squashfs-root/resources/primary-runtime/dependencies/node/bin/node
ENGINE_APP=$TRIAL/squashfs-root/resources/app
ENGINE_URLF=$TRIAL/upgrade-engine.url
ENGINE_LOG=$TRIAL/upgrade-engine.log
: > "$ENGINE_LOG"
. "$REPO/scripts/lib/headless-engine.sh"
rm -f "$H/.ds-bot/bot/state.lock"
engine_start "$H"
engine_wait 45 || { echo "FAIL: 引擎没起来（看 $ENGINE_LOG）"; engine_stop_all; exit 1; }
BEFORE=$(probe --wait-request 0); BEFORE=${BEFORE#requests=}
TOKEN=$(echo "$URL" | grep -oP 'token=\K[^ ]+')
PORT="$PORT" TOKEN="$TOKEN" node -e "
const { PORT, TOKEN } = process.env;
const BASE = 'http://127.0.0.1:' + PORT;
const r1 = await fetch(BASE + '/?token=' + TOKEN, {redirect:'manual'});
const cookie = (r1.headers.get('set-cookie')||'').split(';')[0];
const call = (endpoint, payload) => fetch(BASE + '/api/bot', {method:'POST', headers:{'content-type':'application/json', cookie}, body: JSON.stringify({endpoint, payload})}).then(r=>r.json());
const st = await call('state', {since:0});
const chiefId = st.value ? (st.value.mainBotIds||[])[0] : null;
if (!chiefId) { console.log('FAIL: no chief'); process.exit(1); }
const send = await call('send', {sessionId: chiefId, text: 'In one short line: who are you and what do you run for me?'});
if (!send.ok) { console.log('FAIL send:', JSON.stringify(send).slice(0,120)); process.exit(1); }
console.log('message sent to Chief');
" --input-type=module 2>&1 || { echo "FAIL: 发消息"; engine_stop_all; exit 1; }
ok=3
for i in $(seq 1 40); do OUT=$(probe --wait-request "$BEFORE"); ok=$?; [ "$ok" -eq 0 ] && break; sleep 3; done
[ "$ok" -eq 0 ] || { echo "FAIL: 120 秒内没有新的模型请求: $OUT"; engine_stop_all; exit 1; }
sleep 2
echo "== 2) 升级并重启后，Chief 最新一次请求实际用的："
probe --chief-native; RC=$?
echo "== 3) 这一轮插件库里的新记账（旧 trigger 是升级前留下的，只作参考）"
DSBOT_STATE="$H/.ds-bot/superagent-state" probe --no-echo
engine_stop_all
echo "engines left: $(pgrep -f '[e]ngine-host[.]mjs' | wc -l)"
exit $RC
