#!/usr/bin/env bash
# goal-0acebfbf R15: 四段健康读数（起—连—发—收）
# 两种找引擎的方式：
#   · 开发试验（fresh-boot.sh 的 /tmp/dsbot-trial）：<trial>/engine.url 是 scripts/engine-host.mjs 写的带 token 的地址——四段全查，含绑定一致性。
#   · 桌面安装（没有 engine.url）：DS-Bot 0.4.x 从 <home>/.config/DS Bot/host-port.json 读端口；0.3.x 从主进程日志的 dsh web 行读。
#     两者的 token 都拿不到（日志里是 <hidden>），进不了 /api/bot，只查到 SuperAgent 编排面：DSBOT_HOME=<DS-Bot 运行时的 home> scripts/health-check.sh
# [0/5 版本]：装插件时记下的 DS-Bot 版本（安装器写的 .hivebot-install.json）对上正在运行的版本；不一致只在 RESULT 后面提醒。
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TRIAL="${DSBOT_TRIAL:-/tmp/dsbot-trial}"
DSBOT_HOME="${DSBOT_HOME:-$HOME}"
# 引擎数只数监听选中端口的进程。按全机数会把别的数据目录的引擎也算进来（2026-12-08 走查 N11）；机器上没有 ss 时退回全机数并标明。
engine_listeners() {
  local n
  if [ -z "$PORT" ]; then echo 0; return; fi
  if command -v ss >/dev/null 2>&1; then
    ss -ltnpH "sport = :$PORT" 2>/dev/null | grep -oE 'pid=[0-9]+' | sort -u | wc -l
  else
    n=$(ps aux | grep 'resources/app/src/host.mjs' | grep -v grep | awk '{print $2}' | wc -l)
    echo "$n 全机"
  fi
}
# 端口候选依次是：开发试验的 engine.url（带 token）→ DS-Bot 0.4.x 的 host-port.json（桌面版不再往日志里打印地址）
# → 0.3.x 日志里的 dsh web 行。取第一个能连上的；都连不上就原样报未就绪。
CANDIDATES=()
U=$(head -n 1 "$TRIAL/engine.url" 2>/dev/null); [ -n "$U" ] && CANDIDATES+=("$U")
P=$(grep -oE '"port"[[:space:]]*:[[:space:]]*[0-9]+' "$DSBOT_HOME/.config/DS Bot/host-port.json" 2>/dev/null | grep -oE '[0-9]+' | head -n 1)
[ -n "$P" ] && CANDIDATES+=("http://127.0.0.1:$P/")
U=$(grep 'dsh web' "$DSBOT_HOME/.config/DS Bot/logs/main.log" 2>/dev/null | tail -n 1 | grep -oE 'http[^ ]+'); [ -n "$U" ] && CANDIDATES+=("$U")
URL=""; PORT=""; CODE=000
for U in "${CANDIDATES[@]}"; do
  P=$(echo "$U" | grep -oE ':[0-9]+' | head -n 1 | tr -d ':')
  CODE=$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 "http://127.0.0.1:$P/" 2>/dev/null)
  if [ "$CODE" != 000 ]; then URL="$U"; PORT="$P"; break; fi
done
TOKEN=$(echo "$URL" | grep -oE 'token=[^ ]+' | cut -d= -f2-)
# [0/5 版本]：装插件时记下的 DS-Bot 版本（安装器写的 <home>/.ds-bot/profiles/ds-bot/.hivebot-install.json）对上现在监听
# 这个端口的引擎的版本（引擎命令行里那份 resources/app/package.json）。只提醒、不改退出码——实测 0.4.7 上装好的目录
# 换 0.3.8 引擎启动读数仍然全绿，但出了问题这是第一条线索。两个函数只用 grep / sed（目标机不一定装了 node）。
recorded_version() {
  sed -n 's/.*"dsBotVersion":[[:space:]]*"\([^"]*\)".*/\1/p' "$DSBOT_HOME/.ds-bot/profiles/ds-bot/.hivebot-install.json" 2>/dev/null | head -n 1
  return 0
}
running_version() {
  local pid d
  command -v ss >/dev/null 2>&1 || return 0
  [ -d /proc/self ] || return 0
  for pid in $(ss -ltnpH "sport = :$PORT" 2>/dev/null | grep -oE 'pid=[0-9]+' | cut -d= -f2 | sort -u); do
    [ -r "/proc/$pid/cmdline" ] || continue
    # 截出来的是 resources 的上一级；版本文件在它下面的 resources/app/package.json。
    d="$(tr '\0' '\n' < "/proc/$pid/cmdline" | sed -n 's#^\(.*\)/resources/app/src/host\.mjs$#\1#p' | head -n 1)"
    [ -n "$d" ] || continue
    grep -oE '"version"[[:space:]]*:[[:space:]]*"[^"]*"' "$d/resources/app/package.json" 2>/dev/null | head -n 1 | sed 's/.*"\([^"]*\)"$/\1/'
    return 0
  done
  return 0
}
VERSION_NOTE=""
REC_VER="$(recorded_version)"; RUN_VER="$(running_version)"
if [ -z "$REC_VER" ]; then
  echo "[0/5 版本] 没有安装记录（没装插件，或是旧安装器装的）；现在运行的 DS-Bot ${RUN_VER:-版本读不到}"
elif [ "$REC_VER" = unknown ]; then
  echo "[0/5 版本] 装插件时没读到 DS-Bot 的版本；现在运行的 DS-Bot ${RUN_VER:-版本读不到}"
elif [ -z "$RUN_VER" ]; then
  echo "[0/5 版本] 装插件时 DS-Bot $REC_VER；现在运行的版本读不到（没装 ss，或引擎不是这台机器上的进程）"
elif [ "$REC_VER" = "$RUN_VER" ]; then
  echo "[0/5 版本] 装插件时 DS-Bot $REC_VER，现在运行的也是 $RUN_VER"
else
  echo "[0/5 版本] **不一致**：装插件时 DS-Bot $REC_VER，现在运行的是 $RUN_VER——出问题先换回 $REC_VER，或在现在这个版本上重跑安装器"
  VERSION_NOTE="（注意：现在运行的 DS-Bot 是 $RUN_VER，装插件时是 $REC_VER——版本不一致，见上面 [0/5 版本]）"
fi
# [更新]（p10 第 23 轮，2026-12-09）：DS-Bot 自己的自动更新会把 AppImage 换成没验证过的版本（直接运行 AppImage 时，
# 第一次启动后自动下载、退出时换上）。只提醒，不改退出码。读法见 scripts/lib/dsbot_update.sh；库文件不在就不出这一行。
if [ -r "$HERE/lib/dsbot_update.sh" ]; then
  . "$HERE/lib/dsbot_update.sh"
  UPDATE_AUTO="$(dsbot_update_auto "$DSBOT_HOME")"; UPDATE_PENDING="$(dsbot_update_pending "$DSBOT_HOME")"
  if [ -n "$UPDATE_PENDING" ]; then
    if [ "$UPDATE_AUTO" = off ]; then
      echo "[更新] DS-Bot 已下载 DS-Bot $UPDATE_PENDING；Automatic updates 已关，退出时不替换"
    else
      echo "[更新] **注意** DS-Bot 已下载 DS-Bot $UPDATE_PENDING，下次退出 DS-Bot 时会自动换上${REC_VER:+（装插件时是 $REC_VER）}——想留在验证过的版本：退出前在 Settings → About DS Bot 里关掉 Automatic updates"
    fi
  elif [ "$UPDATE_AUTO" = on ]; then
    echo "[更新] Automatic updates 开着（直接运行 AppImage 时会自动下载新版本、退出时换上；解包启动只弹更新框）"
  else
    echo "[更新] Automatic updates 已关"
  fi
fi
echo "[1/4 引擎] processes=$(engine_listeners)"
echo "[2/4 web] port=$PORT code=$CODE"
if [ "$CODE" != "401" ] && [ "$CODE" != "302" ]; then echo "RESULT: 引擎/web 未就绪"; exit 1; fi
if [ -z "$TOKEN" ] || [ "$TOKEN" = "<hidden>" ]; then
  # 桌面安装：没有 token（进不了 /api/bot），目标机也不一定装了 node——只用 curl + grep 读编排面。
  # 编排面只认请求头 x-orchestrator-request，不认 cookie（实测：带头 200，不带头 403）。
  BODY=$(curl -s -m 4 -H 'x-orchestrator-request: 1' -w '\n%{http_code}' "http://127.0.0.1:$PORT/orchestrator/api/state" 2>/dev/null)
  CODE=${BODY##*$'\n'}; JSON=${BODY%$'\n'*}
  echo "[3/4 面板] 跳过（桌面安装拿不到 token；Chief 在不在场看界面）"
  if [ "$CODE" != "200" ]; then
    echo "[4/4 SuperAgent] http=$CODE"
    if [ "$CODE" = "404" ]; then echo "RESULT: 路由 404 = 插件没激活"; else echo "RESULT: SuperAgent 未就绪"; fi
    exit 1
  fi
  MASTER=$(printf '%s' "$JSON" | grep -oE '"masterId":"[^"]+"' | head -n 1 | cut -d'"' -f4)
  if printf '%s' "$JSON" | grep -q '"state":"ready"' && [ -n "$MASTER" ]; then
    echo "[4/4 SuperAgent] http=200 orchestrator=ready masterId=${MASTER:8:8}"
    echo "RESULT: SuperAgent 就绪（绑定一致性未核对）${VERSION_NOTE}"
    exit 0
  fi
  echo "[4/4 SuperAgent] http=200 orchestrator=NOT-READY masterId=${MASTER:0:8}…"
  echo "RESULT: SuperAgent 未就绪"
  exit 1
fi
VERSION_NOTE="$VERSION_NOTE" node --input-type=module -e "
const note=process.env.VERSION_NOTE||'';
const BASE='http://127.0.0.1:$PORT';
const r1=await fetch(BASE+'/?token=$TOKEN',{redirect:'manual'});
const cookie=(r1.headers.get('set-cookie')||'').split(';')[0];
const call=(e,p)=>fetch(BASE+'/api/bot',{method:'POST',headers:{'content-type':'application/json',cookie},body:JSON.stringify({endpoint:e,payload:p})}).then(r=>r.json());
const st=await call('state',{since:0});
const chief=st.value?(st.value.mainBotIds||[])[0]:null;
console.log('[3/4 面板] chief='+(chief?'OK '+chief.slice(8,16):'MISSING'));
if(!chief){console.log('RESULT: Chief 不在');process.exit(1)}
// Chief 换过段（/new-part）后，插件的 masterId 跟的是它当前的会话段，不是 bot id——拿 bot 条目里的 sessionId 比。
const chiefSession=(Array.isArray(st.value.bots)?st.value.bots:Object.values(st.value.bots||{})).find(b=>b&&b.id===chief)?.sessionId||chief;
// p10（2026-12-08）：上面这一问才让 DS-Bot 生成 Chief，插件在 state.json 落盘后约 0.3 秒才绑上；立刻读会把这几百毫秒报成
// 「绑定漂移」。就绪、绑定一致、Chief 的权限读数三者齐了才算数，最多等 10 秒。
const readOrch=()=>fetch(BASE+'/orchestrator/api/state',{headers:{'x-orchestrator-request':'1',cookie,origin:BASE}}).then(r=>r.json()).catch(()=>null);
const live=o=>{const p=o&&o.permissions,m=p&&Array.isArray(p.sessions)?p.sessions.find(s=>s.role==='master'&&s.sessionId===o.masterId):null;return !!(o&&o.health&&o.health.runtime&&o.health.runtime.state==='ready'&&o.masterId===chiefSession&&m)};
let orch=await readOrch();
for(let i=0;i<20&&!live(orch);i++){await new Promise(r=>setTimeout(r,500));orch=await readOrch();}
const ready=orch&&orch.health&&orch.health.runtime&&orch.health.runtime.state==='ready';
// 纠错轮二（Codex 复测 #2）：绑定一致性读数——chief（ds-bot state）与 masterId（SuperAgent 绑定）
// 漂移=半切换（新段能回复但 watch/KV 留旧段），health 不能只报进程绿。
const bindConsistent = orch && chief && orch.masterId === chiefSession;
console.log('[4/4 SuperAgent] orchestrator='+(ready?'ready':'NOT-READY')+' masterId='+(orch?String(orch.masterId).slice(8,16):'-')+' bind='+(bindConsistent?'CONSISTENT':'**DRIFTED**'));
// p10：Chief 会话的实时权限，沙箱模式和审批策略成对读（插件经 /orchestrator/api/state 给出）。默认最小权限：应等于 profile 的默认这一对。
const perm=orch&&orch.permissions, mine=perm&&Array.isArray(perm.sessions)?perm.sessions.find(s=>s.role==='master'):null;
const same=!!(mine&&perm.default&&mine.sandbox===perm.default.sandbox&&mine.approval===perm.default.approval);
console.log('[5/5 权限] chief='+(mine?mine.sandbox+'/'+mine.approval:'无读数（插件版本旧）')+' default='+(perm&&perm.default?perm.default.sandbox+'/'+perm.default.approval:'-')+' '+(same?'OK':mine?'**NOT DEFAULT**':'**MISSING**'));
const okPerm=!!(same&&!(mine.sandbox==='danger-full-access'));
console.log((ready && bindConsistent && okPerm ?'RESULT: 全链健康':'RESULT: '+(ready?(bindConsistent?'Chief 会话权限不是 profile 默认（'+(mine?mine.sandbox+'/'+mine.approval:'无读数')+'）':'绑定漂移（masterId≠Chief 当前段）'):'SuperAgent 未就绪')) + note);
process.exit(ready && bindConsistent && okPerm ?0:1);
"
