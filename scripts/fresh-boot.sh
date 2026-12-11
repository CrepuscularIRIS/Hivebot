#!/usr/bin/env bash
# goal-0acebfbf R15：首启回归脚本——干净 home + 预配置发行版形态 + 剧本断言
# 用法：fresh-boot.sh [--keep|--ui]   默认跑完自动清掉自己起的引擎；--keep 保留 fresh 环境供后续走查；
#       --ui 只做 A1+A1.5（干净 home + provision + 起引擎），打印 URL 后退出，引擎留给 ego-browser 走真实 UI
# 断言（全过 exit 0；任一不满足即非 0）：
#   A1    干净 home + 干净插件 state 起引擎（经 scripts/engine-host.mjs；带 token 的地址在 $TRIAL/engine.url）
#   A1.5  provision 后重启引擎仍可达
#   A1.6  源码重建后重跑 provision，已装的插件文件跟着更新（再装回正式构建）
#   A1.7  安装记录写了「装的时候 DS-Bot 是哪个版本」（.hivebot-install.json，验证过）
#   A1.8  版本门槛：没验证过的版本安装器停下且什么都不动；--allow-unverified 才照装并记成 unverified（再装回正式版本）
#   A2    state.json 的 mainBotIds[0] 解析出 Chief
#   A2.5  /orchestrator/api/state 路由 200 且 masterId=Chief（首启是 paused/setupPending，不是 ready）；Chief 出现后 10 秒内绑上
#   A2.7  经 /api/bot update-bot 给 Chief 选模型，等 kickoff 释放、Chief 在首条人类消息前开口
#   A3    开场判据——只有 PASS 算过；FAIL 和 SKIP（四种成因）都 RC=1
#   A4    首条编排（api/bot send）→ worker 建文件、落盘 marker、Chief 回话
#   A5    Chief 会话权限 = profile 默认，且插件没有装饰它（不换提示、不收工具）
#   A6    零回灌：插件没往 Chief 会话投任何消息；用户消息在插件库里只记账（ignore / watchOnly），没有工单
#   A7    重启引擎再跟 Chief 说一句话：它实际用的系统提示和工具清单还是 DS-Bot 原生的
#   A8    插件自己的两个预设不出现在人的预设选择器里（state 的 presets.leaked 为空；界面实测见证据目录）
#   A9    插件没有在 DS-Bot 里自建主会话（K-040）：Chief 出现前的那段空窗里也不建——会话库里没有 orchestrator-* 会话，
#        工作区登记里没有指向插件状态目录的那条（判据：fresh_boot_evidence.py --fallback-residue）
#   A10   插件声明了桌面入口（DS-Bot 0.4.7 起的约定：package.json 的 dsBot.ui.entry 指向一个导出 apply 的模块）。
#         这里只做静态核对（无界面引擎里没有窗口）；界面上「条目在、面板开、改一次状态界面跟着变」由
#         scripts/plugin-visibility-check.sh 真开窗口去判。
# 基线守卫：试验目录里的 DS-Bot 不是当前基线（scripts/dsbot-provision/verified-versions.txt 的最后一个版本）就直接判失败。
#       2026-12-08 第 7 到 10 轮的合并后回测跑在默认的 /tmp/dsbot-trial 上，那里其实是 DS-Bot 0.3.8，输出里又没写版本，
#       证据被标成了 0.4.7。现在第一行就写明版本，最后一行也带。确实要在别的版本上跑：DSBOT_EXPECT_BASE=<版本>。
# 判定只在 fresh_boot_evidence.py；反例回归在 scripts/tests/fresh_boot_evidence_test.py。
set -u
TRIAL="${DSBOT_TRIAL:-/tmp/dsbot-trial}"
REPO="${HIVEBOT_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
FRESH=$TRIAL/home-fresh
LOG=$TRIAL/host-fresh-r15.log
ENGINE_LOG=$LOG
ENGINE_URLF=$TRIAL/engine.url # 引擎就绪时由 engine-host.mjs 写入（DS-Bot 0.4.x 不在日志里打印地址）
# 参数：--keep 跑完保留 fresh 环境；--ui 只做 A1+A1.5，把引擎留给 ego-browser 走查（打印 URL 后 exit 0）
KEEP=""; UI=0
for a in "$@"; do case "$a" in --keep) KEEP=--keep;; --ui) UI=1;; esac; done
ENGINE_NODE=$TRIAL/squashfs-root/resources/primary-runtime/dependencies/node/bin/node
APP=$TRIAL/squashfs-root/resources/app
ENGINE_APP=$APP
# 基线守卫（见头注释）：基线 = verified-versions.txt 的最后一个版本。读版本用 runtime.sh 里安装器那同一个函数。
. "$REPO/scripts/dsbot-provision/runtime.sh"
BASE_V="$(grep -vE '^[[:space:]]*(#|$)' "$VERIFIED_FILE" 2>/dev/null | tail -n 1)"
APP_V="$(dsbot_version "$APP")"
EXPECT_V="${DSBOT_EXPECT_BASE:-$BASE_V}"
echo "base: DS-Bot ${APP_V:-读不到}（基线 ${BASE_V:-读不到}；试验目录 $TRIAL）"
if [ -z "$APP_V" ] || [ "$APP_V" != "$EXPECT_V" ]; then
  echo "FAIL: 这份回归要跑在 DS-Bot ${EXPECT_V:-?} 上，试验目录里的是 ${APP_V:-读不到}（$TRIAL/squashfs-root）——换了版本的结论不作数。"
  echo "  -> 把试验目录里的 squashfs-root 换成基线版本的解包目录（<AppImage> --appimage-extract），或用 DSBOT_TRIAL 指到这样的目录；"
  echo "     确实要在别的版本上跑：DSBOT_EXPECT_BASE=<那个版本>（输出里会标明不是基线）。"
  exit 1
fi
if [ "$APP_V" != "$BASE_V" ]; then echo "注意：这次回归跑在 DS-Bot $APP_V 上，不是基线 $BASE_V（DSBOT_EXPECT_BASE 放行）——结论只对这个版本成立"; fi
# 无界面起 / 等 / 停引擎（引擎进程由 scripts/engine-host.mjs 拉，同 DS-Bot 桌面壳的方式）
. "$REPO/scripts/lib/headless-engine.sh"
PIDFILE=$TRIAL/engine.pids   # --ui 留下的引擎 pid（下次重跑 kill_own 清）
# LLM key 一次性导出（A1 引擎与 A1.5 provision 共用）
DSH_LITELLM_API_KEY="${DSH_LITELLM_API_KEY:-$(grep LITELLM_MASTER_KEY "$REPO/app/ui/.env" 2>/dev/null | cut -d= -f2)}"
export DSH_LITELLM_API_KEY

# 只停本脚本起的引擎（纠错轮 Codex 审查 #1：ps 全匹配会误杀宿主上其他 dsbot 实例）
spawn_engine() {
  engine_start "$FRESH"
  BOOT_PID=$(echo "$ENGINE_PIDS" | awk '{print $NF}')
}
kill_own() {
  engine_stop_all
  # --ui 留下的引擎（PIDFILE）重跑前清掉；只认命令行是 engine-host.mjs 且 --home 是本 fresh home 的（防误杀别的实例）
  for p in $(cat "$PIDFILE" 2>/dev/null); do
    engine_alive "$p" || continue
    C=$(tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null)
    case "$C" in *engine-host.mjs*" --home $FRESH "*) engine_stop "$p";; esac
  done
  : > "$PIDFILE"
  rm -f "$FRESH/.ds-bot/bot/state.lock" 2>/dev/null
}

echo "== A1: fresh home engine =="
# 先停上一轮的引擎再清目录（否则它在被杀前还会往「干净」home 里写）；插件 state 目录一并清——
# 里面是上一轮的 orchestrator.sqlite（KV master-id、未决 trigger/ticket），留着就不是干净首启：
# 旧轮的 candidate 卡会投给新 Chief（UI 验收实测）。
kill_own
rm -rf "$FRESH" "$TRIAL/sa-state-fresh"
mkdir -p "$FRESH"

# 引擎首启（产 profile 骨架）
export HOME=$FRESH DSH_HOME=$FRESH/.ds-bot npm_config_registry=https://registry.npmmirror.com
spawn_engine
# 等 profile 骨架出现（cordis.patch.yml 生成）
for i in $(seq 1 40); do
  [ -f "$FRESH/.ds-bot/profiles/ds-bot/cordis.patch.yml" ] && break
  sleep 2
done
[ -f "$FRESH/.ds-bot/profiles/ds-bot/cordis.patch.yml" ] || { echo "A1 FAIL: profile skeleton missing"; exit 1; }

echo "== A1.5: 预配置（provision.sh——单一真源 scripts/dsbot-provision/） =="
kill_own
"$REPO/scripts/dsbot-provision/provision.sh" "$FRESH" --app-dir "$APP" --state-dir "$TRIAL/sa-state-fresh" || { echo "A1.5 FAIL: provision"; exit 1; }
# A1.6 升级回归：源码重建后重跑安装器，已装的包文件必须跟着变。2026-12-08 实测 pnpm 认为 file: 依赖「已满足」、
#      不重新拷贝，旧安装器打了 installed、装着的还是上一次的构建。做法：复制一份源码、在入口追加一行标记、重装，
#      断言已装入口含标记；再用正式源码装回去（后面的剧本跑的是正式构建），断言标记已消失。
SA_UP=$TRIAL/sa-upgrade-src
INST=$FRESH/.ds-bot/profiles/ds-bot/node_modules/dsh-superagent
rm -rf "$SA_UP" && mkdir -p "$SA_UP" && (cd "$REPO/app/superagent" && tar --exclude=./node_modules -cf - .) | (cd "$SA_UP" && tar -xf -)
[ -f "$SA_UP/lib/index.js" ] || { echo "A1.6 FAIL: 源码副本不完整（$SA_UP/lib/index.js 不存在）"; exit 1; }
printf '\n// fresh-boot upgrade marker\n' >> "$SA_UP/lib/index.js"
"$REPO/scripts/dsbot-provision/provision.sh" "$FRESH" --app-dir "$APP" --state-dir "$TRIAL/sa-state-fresh" --superagent-src "$SA_UP" > "$TRIAL/upgrade-1.out" 2>&1 || { tail -n 15 "$TRIAL/upgrade-1.out"; echo "A1.6 FAIL: 升级重装失败"; exit 1; }
grep -q 'fresh-boot upgrade marker' "$INST/lib/index.js" || { echo "A1.6 FAIL: 源码变了、重跑了安装器，已装的插件文件没更新"; exit 1; }
"$REPO/scripts/dsbot-provision/provision.sh" "$FRESH" --app-dir "$APP" --state-dir "$TRIAL/sa-state-fresh" > "$TRIAL/upgrade-2.out" 2>&1 || { echo "A1.6 FAIL: 回到正式构建失败"; exit 1; }
grep -q 'fresh-boot upgrade marker' "$INST/lib/index.js" && { echo "A1.6 FAIL: 回到正式构建后旧标记还在"; exit 1; }
echo "A1.6 OK: 源码重建后重跑安装器，已装插件跟着更新（标记出现后又消失）"
# A1.7 安装记录：provision 把「装的时候 DS-Bot 是哪个版本」写进 <profile>/.hivebot-install.json，health-check 拿它和运行中的版本比。
REC=$FRESH/.ds-bot/profiles/ds-bot/.hivebot-install.json
APPV="$(grep -oE '"version"[[:space:]]*:[[:space:]]*"[^"]*"' "$APP/package.json" | head -n 1 | sed 's/.*"\([^"]*\)"$/\1/')"
if grep -q "\"dsBotVersion\": \"$APPV\"" "$REC" 2>/dev/null && grep -q '"versionState": "verified"' "$REC" 2>/dev/null; then
  echo "A1.7 OK: 安装记录写了 DS-Bot $APPV（验证过）"
else echo "A1.7 FAIL: 安装记录缺失或不对（$REC）"; cat "$REC" 2>/dev/null; exit 1; fi
# A1.8 版本门槛：假装有一份 9.9.9 的 DS-Bot（只换 package.json，pnpm 指向真的）。不带开关必须 exit 2 且记录不变；
#      带 --allow-unverified 照装并记成 unverified；最后用正式版本装回去，记录跟着变回来、第一次安装时间不变。
FAKE=$TRIAL/app-unverified
rm -rf "$FAKE" && mkdir -p "$FAKE/node_modules" && ln -s "$APP/node_modules/pnpm" "$FAKE/node_modules/pnpm" && ln -s "$APP/node_modules/yaml" "$FAKE/node_modules/yaml"
printf '{ "name": "dsbot", "version": "9.9.9" }\n' > "$FAKE/package.json"
cp "$REC" "$TRIAL/record.before"
if "$REPO/scripts/dsbot-provision/provision.sh" "$FRESH" --app-dir "$FAKE" --state-dir "$TRIAL/sa-state-fresh" > "$TRIAL/gate-1.out" 2>&1; then
  echo "A1.8 FAIL: 没验证过的版本（9.9.9）安装器没有停下"; exit 1
fi
grep -q '还没验证过' "$TRIAL/gate-1.out" || { echo "A1.8 FAIL: 停下了但没说明是版本没验证过"; tail -n 8 "$TRIAL/gate-1.out"; exit 1; }
cmp -s "$REC" "$TRIAL/record.before" || { echo "A1.8 FAIL: 版本门槛拦下后安装记录却变了"; exit 1; }
if "$REPO/scripts/dsbot-provision/provision.sh" "$FRESH" --app-dir "$FAKE" --state-dir "$TRIAL/sa-state-fresh" --allow-unverified > "$TRIAL/gate-2.out" 2>&1; then :; else tail -n 8 "$TRIAL/gate-2.out"; echo "A1.8 FAIL: --allow-unverified 重装失败"; exit 1; fi
if grep -q '"dsBotVersion": "9.9.9"' "$REC" && grep -q '"versionState": "unverified"' "$REC"; then :; else echo "A1.8 FAIL: 放行后安装记录没有如实记成 9.9.9 / unverified"; cat "$REC"; exit 1; fi
FIRST_AT="$(grep '"installedAt"' "$REC")"
if "$REPO/scripts/dsbot-provision/provision.sh" "$FRESH" --app-dir "$APP" --state-dir "$TRIAL/sa-state-fresh" > "$TRIAL/gate-3.out" 2>&1; then :; else tail -n 8 "$TRIAL/gate-3.out"; echo "A1.8 FAIL: 装回 $APPV 失败"; exit 1; fi
if grep -q "\"dsBotVersion\": \"$APPV\"" "$REC" && grep -q '"versionState": "verified"' "$REC"; then :; else echo "A1.8 FAIL: 装回后安装记录不对"; cat "$REC"; exit 1; fi
[ "$(grep '"installedAt"' "$REC")" = "$FIRST_AT" ] || { echo "A1.8 FAIL: 重装把第一次安装时间刷掉了"; exit 1; }
echo "A1.8 OK: 没验证过的版本被拦下（什么都没动）；--allow-unverified 放行并记成 unverified；装回 $APPV 后记录跟着变回来"
# p10（2026-12-08）：下面这次启动按「没启动过就装」的首启来——Windows 一键流程是先装增强包再第一次启动 DS-Bot，那时 bot/ 目录
# 还不存在（DS-Bot 在引擎起来约 1.6 秒后才建）。A1 那次启动已经建过 bot/，这里删掉它来还原这个时序；此时 Chief 还没生成，目录里没有要保留的东西。
rm -rf "$FRESH/.ds-bot/bot"
spawn_engine
engine_wait 45 || { echo "A1 FAIL: no engine（看 $LOG）"; exit 1; }
echo "engine: port=$PORT" # 带 token 的地址在 $ENGINE_URLF，不往输出里打
if [ "$UI" = 1 ]; then
  echo "$BOOT_PID" >> "$PIDFILE"
  echo "ui-mode: engine pid=$BOOT_PID url=$URL"
  exit 0
fi

TOKEN=$(echo "$URL" | grep -oP 'token=\K[^ ]+')
echo "== A2/A3/A4: 剧本（node 断言脚本） =="
PORT="$PORT" TOKEN="$TOKEN" FRESH="$FRESH" EVIDENCE_PY="$REPO/scripts/fresh_boot_evidence.py" DSBOT_TRIAL="$TRIAL" \
  node -e "
const { PORT, TOKEN, FRESH } = process.env;
const BASE = 'http://127.0.0.1:' + PORT;
const fs = await import('node:fs/promises');
const r1 = await fetch(BASE + '/?token=' + TOKEN, {redirect:'manual'});
const cookie = (r1.headers.get('set-cookie')||'').split(';')[0];
const call = (endpoint, payload) => fetch(BASE + '/api/bot', {method:'POST', headers:{'content-type':'application/json', cookie}, body: JSON.stringify({endpoint, payload})}).then(r=>r.json());
// A2: state 面 Chief 在
const st = await call('state', {since:0});
const chiefId = st.value ? (st.value.mainBotIds||[])[0] : null;
if (!chiefId) { console.log('A2 FAIL: no chief'); process.exit(1); }
console.log('A2 OK: chief', chiefId);
// A2.5: SuperAgent 插件激活断言（2026-11-22 实证缺口：A4 的 TEAM_TOOLS 走引擎原生副手，
// 插件不激活也能过——bundle 未注册时瘦身模板静默失效，只有 orchestrator 面能证真激活）。
// fresh home 未走 setup → runtime 是 paused/setupPending 而非 ready；激活证据=路由挂载(200)。
// p10（2026-12-08）：绑定要快。上面这一问才让 DS-Bot 生成 Chief，插件应在 state.json 落盘后约 0.3 秒绑上；旧实现在 bot/ 目录
// 晚于插件初始化出现时要等 60 秒巡检（实测 57.8 秒）。这里从 Chief 出现起计时，超过 10 秒没绑上就判失败。
let orch = null, status = 0, boundMs = -1;
const tChief = Date.now();
for (let i = 0; i < 80 && !(orch && orch.masterId === chiefId); i++) {
  const res = await fetch(BASE + '/orchestrator/api/state', {headers:{'x-orchestrator-request':'1', cookie, origin: BASE}});
  status = res.status;
  if (status === 200) orch = await res.json().catch(() => null);
  if (!(orch && orch.masterId === chiefId)) await new Promise(r => setTimeout(r, 250));
}
if (orch && orch.masterId === chiefId) boundMs = Date.now() - tChief;
if (status !== 200 || !orch) { console.log('A2.5 FAIL: orchestrator route not answering (status ' + status + ')'); process.exit(1); }
if (boundMs < 0) { console.log('A2.5 FAIL: plugin not bound to Chief within 20000ms (masterId=' + String(orch.masterId).slice(0, 22) + '…)'); process.exit(1); }
if (boundMs > 10000) { console.log('A2.5 FAIL: plugin bound to Chief only ' + boundMs + 'ms after Chief appeared (> 10000ms)'); process.exit(1); }
console.log('A2.5 OK: orchestrator activated, masterId=chief (bound ' + boundMs + 'ms after Chief appeared; limit 10000ms)');
// A5（AC-4 最小权限）：Chief 会话的实时权限要等于 profile 的默认这一对。沙箱模式和审批策略成对读——DS-Bot 会把
// 「全权但审批不是 never」归一成 workspace-write，只看沙箱会把「界面 Workspace、实际全权」判成通过。读数来自插件自己的
// /orchestrator/api/state（活的 sandboxPolicy / approval），不是界面文字。
// 还要插件没装饰 Chief（decorated=false）：2026-12-08 实测此前引擎一重启，插件就把 Chief 接管成自己的 orchestrator——系统提示
// 19.8K 字换成 41.9K 字的插件提示（原生小节归零）、收走 bash / write / web_search 等 16 个工具、挂上 14 个编排工具。等读数出现（重绑后才有），最多 15 秒。
const permState = () => fetch(BASE + '/orchestrator/api/state', {headers:{'x-orchestrator-request':'1', cookie, origin: BASE}}).then(r => r.json()).catch(() => null);
let view = null, mine;
for (let i = 0; i < 5; i++) {
  const pv = await permState();
  view = pv && pv.permissions;
  mine = view && Array.isArray(view.sessions) ? view.sessions.find(s => s.role === 'master' && s.sessionId === chiefId) : undefined;
  if (mine) break;
  await new Promise(r => setTimeout(r, 3000));
}
const isDefault = s => !!s && !!view.default && s.sandbox === view.default.sandbox && s.approval === view.default.approval;
if (!mine) { console.log('A5 FAIL: no live permission readout for chief', JSON.stringify(view)?.slice(0,200)); process.exit(1); }
if (mine.decorated) { console.log('A5 FAIL: the plugin decorated the Chief session (its prompt and tools would be replaced)', JSON.stringify(mine)); process.exit(1); }
if (!isDefault(mine)) { console.log('A5 FAIL: chief permission', JSON.stringify(mine), 'default', JSON.stringify(view.default)); process.exit(1); }
for (const s of view.sessions) if (s.role === 'worker' && !isDefault(s)) { console.log('A5 FAIL: worker permission', JSON.stringify(s), 'default', JSON.stringify(view.default)); process.exit(1); }
console.log('A5 OK: chief permission ' + mine.sandbox + '/' + mine.approval + ' = profile default; chief session left native (plugin did not decorate it)');
// A8（走查 N04）：插件自己的两个预设不该出现在人的预设选择器里（Settings → Agent presets、每个 Bot 的 Agent preset 下拉）。
// 判据取自 state 的 presets.leaked：插件启动时按选择器的问法现读预设登记处的 list()，内部预设还在返回里的就是它；应为空。
{ const st = await permState();
  if (!st || !Array.isArray(st.presets && st.presets.leaked)) { console.log('A8 FAIL: state has no presets readout', JSON.stringify(st && st.presets)); process.exit(1); }
  if (st.presets.leaked.length) { console.log('A8 FAIL: internal presets still listed for people: ' + st.presets.leaked.join(', ')); process.exit(1); }
  console.log('A8 OK: internal presets left out of the preset list (' + st.presets.internal.join(', ') + '); registry lists ' + (st.presets.listed || []).length + ': ' + (st.presets.listed || []).join(', ')); }
// A2.7: 给 Chief 选模型。update-bot 与 UI 里点选模型是同一条产品通道（body.model 经 rt.resolveModel 按 id/name 匹配）。
// DS-Bot 的开场白要等 Bot 有模型才投递（roster.js releaseKickoff: greeting === undefined || !bot.model → false），
// 不选模型主会话里连 kickoff relay 都没有、A3 永远判不了（r17–r20 实证：旧判据把这些轮次当成了通过）。
const pick = await call('update-bot', { id: chiefId, model: process.env.TEAM_MODEL || 'glm-5.3-flash' });
if (!pick.ok) { console.log('A2.7 FAIL: pick model ->', JSON.stringify(pick).slice(0, 200)); process.exit(1); }
console.log('A2.7 OK: model picked for Chief');
// 开场白投递是异步的（releaseKickoff → rt.waitForModel → sendKickoff）。必须等「Chief 已在首条人类消息之前开场」
// 落盘再发 A4，否则首条人类消息会抢在 kickoff 前面。等待条件直接复用判据单一真源 fresh_boot_evidence.py --opening
// （退出码 0 = 已开场，3 = 还没有），不在剧本里另造一份 A3 判定。
const { spawnSync } = await import('node:child_process');
// 探针退出码只有 0（已开场）和 3（还没开场）是正常轮询；其它是判据自己出错，快速失败并打出 stderr 尾部。
// 会话文件最后一行写到一半不算错，判据的读层会丢掉那半行。
const NL = String.fromCharCode(10);
const tail = s => String(s || '').trim().split(NL).slice(-6).join(NL);
let opened = false;
let waitedMs = 0;
for (let i = 0; i < 40 && !opened; i++) {
  await new Promise(r => setTimeout(r, 3000));
  waitedMs += 3000;
  const probe = spawnSync('python3', [process.env.EVIDENCE_PY, '--opening'], { encoding: 'utf8' });
  if (probe.status === 0) { opened = true; break; }
  if (probe.status !== 3) {
    console.log('A2.7 FAIL: opening probe errored (exit ' + probe.status + ') after ' + waitedMs + 'ms');
    if (probe.error) console.log(tail(probe.error.message));
    console.log(tail(probe.stderr));
    process.exit(1);
  }
}
if (!opened) { console.log('A2.7 FAIL: Chief did not open before the first human message (' + waitedMs + 'ms)'); process.exit(1); }
console.log('A2.7 OK: Chief opened (kickoff relay + persona)');
// A3/A4: 发首条编排（api/bot send——产品级可靠通道）
const send = await call('send', {sessionId: chiefId, text: 'Use one of your worker Bots (TEAM_TOOLS) to create a file boot-check.txt containing the word ok — delegate it, do not create the file yourself'});
if (!send.ok) { console.log('A4 FAIL send:', JSON.stringify(send).slice(0,120)); process.exit(1); }
console.log('A4 send OK, waiting worker...');
// 轮询 marker（worker 落盘）；A4 的「确系 worker 写」证据在 bash 侧 python 断言（会话作者级）
let marker = false;
for (let i = 0; i < 45; i++) {
  await new Promise(r => setTimeout(r, 4000));
  try { const c = await fs.readFile(FRESH + '/.ds-bot/bot/workspace/boot-check.txt', 'utf8'); 
        if (c.trim() === 'ok') { marker = true; break; } } catch {}
}
console.log(marker ? 'A4-marker OK' : 'A4 FAIL: marker not written in 180s');
process.exit(marker ? 0 : 1);
" --input-type=module 2>&1
RC=$?
echo "boot-check exit: $RC"
# A6（AC-2 零回灌）/ A7（重启后 Chief 还是原生的）。2026-12-08 实测（改之前）：首条人类消息让插件往 Chief 会话投了一张
# candidate 卡；引擎重启后插件把 Chief 接管成自己的 orchestrator。判据单一真源 fresh_boot_evidence.py：--no-echo 会话文件和
# 插件自己的库两头查，--chief-native 读最新一次请求实际用的系统提示和工具清单（不是界面文字）。
echo "== A6/A7: Chief 会话不被插件接管、不回灌 =="
probe() { DSBOT_TRIAL="$TRIAL" DSBOT_STATE="$TRIAL/sa-state-fresh" python3 "$REPO/scripts/fresh_boot_evidence.py" "$@" 2>&1; }
# A4.1（第 38 轮，K-081）：停引擎之前，等 worker 接的第一件委派（W1）做完。以前标记文件一出现就停，worker 的那一轮被切断：
# 它要是先用 ask_user 提了一个没人回答的问题（问候那一轮就会这么问「从哪儿开始」），这件委派之后一直停在 waiting，下一次启动
# 也不续跑，后面第 5 步 Chief 的 New part 被拒（第 4 遍入库的验收清单，b9abbf4e）。最多等 120 秒；等不到只打注意——这一步判的是启动。
ok=3
for i in $(seq 1 40); do
  OUT=$(probe --work-status W1); ok=$?
  [ "$ok" -ne 3 ] && break
  sleep 3
done
case "$ok" in
  0) echo "A4.1 OK: $OUT（等到 worker 把 W1 做完才停引擎）";;
  4) echo "注意（A4.1）：读不到 worker 接的第一件委派的状态——$OUT；这一步照旧往下走，后面第 5 步要是不过先看这里";;
  *) echo "注意（A4.1）：$OUT——停引擎的时候 worker 接的第一件委派还没有做完；它要是留着没回答的提问，后面第 5 步 Chief 的 New part 会被拒（K-081）";;
esac
kill_own # 先停引擎：会话文件和插件库都落盘后再读
OUT=$(probe --no-echo); RC6=$?
echo "A6 first run: $OUT"
[ "$RC6" -eq 0 ] || { echo "A6 FAIL: 插件往 Chief 会话里投了东西，或记账不对（见上面 problems）"; RC=1; }
OUT=$(probe --chief-native); case "$OUT" in "chief-native=ok "*) echo "A7.1 first boot: $OUT";; *) echo "A7.1 FAIL: 首启的 Chief 就不是原生的: $OUT"; RC=1;; esac
BEFORE=$(probe --wait-request 0); BEFORE=${BEFORE#requests=}
# 重启引擎，再跟 Chief 说一句话，等它真的问了一次模型（请求数超过重启前）才读
rm -f "$FRESH/.ds-bot/bot/state.lock"
spawn_engine
engine_wait 45 || { echo "A7 FAIL: 重启后引擎没起来（看 $LOG）"; exit 1; }
TOKEN=$(echo "$URL" | grep -oP 'token=\K[^ ]+')
PORT="$PORT" TOKEN="$TOKEN" node -e "
const { PORT, TOKEN } = process.env;
const BASE = 'http://127.0.0.1:' + PORT;
const r1 = await fetch(BASE + '/?token=' + TOKEN, {redirect:'manual'});
const cookie = (r1.headers.get('set-cookie')||'').split(';')[0];
const call = (endpoint, payload) => fetch(BASE + '/api/bot', {method:'POST', headers:{'content-type':'application/json', cookie}, body: JSON.stringify({endpoint, payload})}).then(r=>r.json());
const st = await call('state', {since:0});
const chiefId = st.value ? (st.value.mainBotIds||[])[0] : null;
if (!chiefId) { console.log('A7 FAIL: no chief after restart'); process.exit(1); }
const send = await call('send', {sessionId: chiefId, text: 'In one short line: who are you and what do you run for me?'});
if (!send.ok) { console.log('A7 FAIL send:', JSON.stringify(send).slice(0,120)); process.exit(1); }
console.log('A7 restart OK, message sent to Chief');
" --input-type=module 2>&1 || RC=1
ok=3
for i in $(seq 1 40); do
  OUT=$(probe --wait-request "$BEFORE"); ok=$?
  [ "$ok" -eq 0 ] && break
  sleep 3
done
[ "$ok" -eq 0 ] || { echo "A7 FAIL: 重启后 Chief 120 秒内没有新的模型请求: $OUT"; RC=1; }
sleep 2 # 等这一步的 system/message 落盘
OUT=$(probe --chief-native); RC7=$?
case "$OUT" in "chief-native=ok "*) echo "A7.2 after restart: $OUT";; *) echo "A7 FAIL: 重启后 Chief 不是原生的（插件接管了它）: $OUT"; RC=1;; esac
[ "$RC7" -ne 3 ] || { echo "A7 FAIL: 读不到重启后的请求"; RC=1; }
# A3+A4 证据（文件层，作者级断言——纠错轮 Codex 审查 #1：关键词命中≠Chief 在首条 user 前开场；marker 存在≠worker 写）
# 判据单一真源在 scripts/fresh_boot_evidence.py（4b922fde 复测 #5：反例回归测试在 scripts/tests/）
kill_own # 终局证据在引擎停掉后读
EVID=$(DSBOT_TRIAL="$TRIAL" python3 "$REPO/scripts/fresh_boot_evidence.py")
echo "evidence: $EVID"
OUT=$(probe --no-echo); RC6=$?
echo "A6 final: $OUT"
[ "$RC6" -eq 0 ] || { echo "A6 FAIL: 重启后那轮里插件往 Chief 会话投了东西，或记账不对（见上面 problems）"; RC=1; }
# A9 插件没有自建主会话（K-040，2026-12-09）：引擎每次起来后的头一两秒 DS-Bot 还没建 Chief，旧插件趁这段建了一个没人用的
# 兜底会话。判据在 fresh_boot_evidence.py --fallback-residue（会话库 + 工作区登记）。
OUT=$(probe --fallback-residue); RC9=$?
echo "A9 final: $OUT"
[ "$RC9" -eq 0 ] || { echo "A9 FAIL: 插件在 DS-Bot 的会话库 / 工作区登记里留下了自己建的编排会话（撤销后也还在；见上面 paths）"; RC=1; }
# A10 插件声明了桌面入口（AC-3「插件看得见」的静态那一半；界面那一半见 plugin-visibility-check.sh）。
# 没有它，DS-Bot 的窗口根本不知道这个插件有界面——第 28 轮之前就是这样：面板写好了、从来没被加载过。
A10="$(node --input-type=module -e '
  const fs = await import("node:fs"), path = await import("node:path");
  const dir = process.argv[1];
  try {
    const pkg = JSON.parse(fs.readFileSync(path.join(dir, "package.json"), "utf8"));
    const ui = pkg.dsBot && pkg.dsBot.ui;
    const entry = ui && typeof ui.entry === "string" ? ui.entry : "";
    if (!entry) { console.log("no dsBot.ui.entry in package.json"); process.exit(3); }
    const file = path.join(dir, entry);
    if (!fs.existsSync(file)) { console.log("dsBot.ui.entry points at a missing file: " + entry); process.exit(4); }
    const src = fs.readFileSync(file, "utf8");
    if (!/export\s*\{[^}]*\bapply\b|export\s+(async\s+)?function\s+apply|exports\.apply\s*=/.test(src)) { console.log("entry does not export apply: " + entry); process.exit(5); }
    console.log("A10 OK: dsBot.ui = " + JSON.stringify(ui) + "; " + entry + " exports apply (" + fs.statSync(file).size + " bytes)");
  } catch (e) { console.log("A10 FAIL: " + (e && e.message)); process.exit(6); }
' "$FRESH/.ds-bot/superagent-src" 2>&1)"; RC10=$?
case "$RC10" in 0) echo "$A10";; *) echo "A10 FAIL: 插件没有声明桌面入口（$A10）——DS-Bot 的窗口里不会出现 SuperAgent 的条目"; RC=1;; esac
# A3 只有 PASS 算过。SKIP 的四种成因——主 bot 身份没解析到 / 没有主 bot 的会话文件 /
# kickoff relay 投了但 Chief 没在首条人类消息前开口 / 连 kickoff relay 都没有——都不是通过。
# 旧版放行 kickoff-not-released（理由：无 UI 流程里未释放）已被 r21 证伪：纯 API 流程选了模型，
# 开场就会投递释放。A2.7 已经等过开场，到这里还不是 PASS 就是真有问题。
case "$EVID" in *A3=PASS*) ;; *)
  echo "A3 NOT PASS: $EVID"
  echo "  -> A3 判据没有给出 PASS（成因见 A3-reason）。不是通过，不要当通过。"
  RC=1;;
esac
# 判据自己崩了时 EVID 是空串：上面已经按 NOT PASS 记了，这里指一下怎么看报错。
[ -n "$EVID" ] || echo "  (evidence 行是空的：判据自己崩了。手动跑 DSBOT_TRIAL=$TRIAL python3 $REPO/scripts/fresh_boot_evidence.py 看报错)"
if ! echo "$EVID" | grep -q 'A4-worker=PASS'; then
  RC=1
  # K-019：结果文件在而认不出是谁写的——先保留现场（下一次运行会重建 home），再逐会话说清是哪一种情况，不要直接重跑。
  SCENE_BASE="$TRIAL/a4-fail-scenes/$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$TRIAL/a4-fail-scenes" 2>/dev/null || true
  cp -a "$FRESH/.ds-bot/sessions" "$SCENE_BASE-sessions" 2>/dev/null || true
  cp "$FRESH/.ds-bot/bot/state.json" "$SCENE_BASE-state.json" 2>/dev/null || true
  echo "A4-worker 不是 PASS：现场保留在 $SCENE_BASE-sessions"
  echo "逐会话诊断（reason 的含义见 scripts/fresh_boot_evidence.py 的 a4_trace）："
  probe --a4-trace | sed 's/^/  /'
  echo "  -> 一条 counted 都没有时：not-recognized = 判据漏认了写入方式；orchestration-in-session 出现在 main=true 的会话 = Chief 自己动了手，出现在 worker 会话 = worker 顺手调了团队工具（判据过严）。"
fi
echo "$EVID" | grep -q 'A4-chief=PASS' || RC=1
if [ "$KEEP" = "--keep" ]; then
  # 保留环境供走查：引擎重新起来（上面的终局证据是停着读的），地址在 $ENGINE_URLF
  rm -f "$FRESH/.ds-bot/bot/state.lock"
  spawn_engine
  engine_wait 45 && echo "kept: engine pid=$BOOT_PID（地址在 $ENGINE_URLF）"
fi
echo "RESULT: $([ "$RC" = 0 ] && echo PASS || echo FAIL) on DS-Bot $APP_V（repo $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)；试验目录 $TRIAL）"
exit $RC
