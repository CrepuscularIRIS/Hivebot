#!/usr/bin/env bash
# fault-injection.sh —— 三种模型故障（网关停、key 错、断网）在 DS-Bot 图形界面上的反馈与恢复（AC-5；p10 第 26 轮，2026-12-09）。
# 用法：scripts/fault-injection.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> [调试端口]
#   隔离 home 是空的也行：脚本先让桌面壳自己首启一次（建出 profile 骨架和团队工作区），退出后装插件、给 Chief 选模型。
#   试验目录 = DS-Bot AppImage 用 --appimage-extract 解出来的目录所在的目录（scripts/fresh-boot.sh 用的也是这种目录）。
#   隔离 home 是空的也行：脚本自己装插件（--base-url 指向转发）、给 Chief 选模型。不要指向真实的 ~/.ds-bot。
#   调试端口省略时找空闲的。同一个 home 可以反复跑。
# 环境变量：F3=1 加做「断网」（约 7 分钟）；GATEWAY（默认 127.0.0.1:4001）；DSH_LITELLM_API_KEY 没设时读 DSBOT_KEYFILE
#   （默认 <仓库>/app/ui/.env）里的 LITELLM_MASTER_KEY。key 只给应用进程（环境变量），不落文件、不打印。
# 做法：真正的网关不动。本脚本在 127.0.0.1:4031 上起一个可开关的转发（只做字节转发）到 GATEWAY——
#   「网关停」= 关掉监听并断开已有连接；「断网」= 接受连接但永不应答。
# 判据（全部满足才是 PASS；结论行与退出码由 scripts/lib/verdict.sh 出）：
#   G0 对照：一切正常时 Chief 回 PONG（不通过就中止，后面的读数没有意义）
#   F1 网关停：停转发后发一句话，60 秒内界面出现「Could not reach the model service.」，Chief 停下来、没有回答，卡片上有 Retry；
#            恢复转发后点 Retry，60 秒内回 PONG（不用重启）
#   F2 key 错：带错误的 key 重启，发一句话，30 秒内出现「refused this request」卡片；换回正确的 key 重启后点 Retry，60 秒内回 PONG
#   F3 断网（可选）：换成不应答，发一句话，量到「Retried (1/5)」的秒数（上游默认每等 5 分钟判一次超时）；路由恢复后不点任何东西，2 分钟内自动回 PONG
#   收尾：应用、引擎和转发都退干净，state.lock 不在
# 同一个 home 可以反复跑：界面文字按「出现次数比发消息前多」来认新反馈，旧卡片不会被当成新的。
# 退出码：0 通过；1 有判据不过或必需的检查没结论；2 用法不对；3 没 key；4 没跑完。最后一行 RESULT: … on DS-Bot <版本>（repo …；试验目录 …）。
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/.." && pwd)}"
. "$REPO/scripts/lib/verdict.sh"; verdict_init "故障注入"
T=""; H=""; CDP=""; PP=4031; DISP=""; XVFB_PIDFILE=""   # 收尾函数在拒绝路径上也会被调到：先给空值
. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || v_refuse 2 "取不到 $REPO/scripts/lib/xvfb.sh，或者里面没有 xvfb_reap_pidfile 函数（文件是空的，或者不是这一份）：清不了自己起的 Xvfb，不起界面。"
usage() { cat >&2 <<'EOF'
用法：scripts/fault-injection.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> [调试端口]
  隔离 home 是空的也行：脚本自己装插件、给 Chief 选模型。不要指向真实的 ~/.ds-bot。
  环境变量：F3=1 加做「断网」（约 7 分钟）；GATEWAY=127.0.0.1:4001；DSH_LITELLM_API_KEY 或 DSBOT_KEYFILE。
EOF
}
APP_V="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["version"])' "${1:-}/squashfs-root/resources/app/package.json" 2>/dev/null)"
verdict_label "DS-Bot ${APP_V:-读不到}（repo $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)；试验目录 ${1:-?}）"
[ "$#" = 2 ] || [ "$#" = 3 ] || { usage; v_refuse 2 "参数个数不对：要 <试验目录> <隔离 home> [调试端口]"; }
T="$(cd "$1" 2>/dev/null && pwd)" || { usage; v_refuse 2 "试验目录不存在：$1"; }
APP_V="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["version"])' "$T/squashfs-root/resources/app/package.json" 2>/dev/null)"
verdict_label "DS-Bot ${APP_V:-读不到}（repo $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)；试验目录 $T）"
[ -f "$T/squashfs-root/resources/app/package.json" ] || { usage; v_refuse 2 "试验目录里没有 squashfs-root（<AppImage> --appimage-extract 的解包目录）：$T"; }
case "$2" in /*) ;; *) usage; v_refuse 2 "隔离 home 要写绝对路径：$2";; esac
H="${2%/}"
[ ! -e "$H" ] || [ -w "$H" ] || v_refuse 2 "隔离 home 写不进去：$H"
case "${3:-}" in ''|*[!0-9]*) [ -z "${3:-}" ] || { usage; v_refuse 2 "调试端口不是数字：$3"; };; esac
command -v curl >/dev/null 2>&1 || v_refuse 2 "找不到 curl"
command -v python3 >/dev/null 2>&1 || v_refuse 2 "找不到 python3"
command -v node >/dev/null 2>&1 || v_refuse 2 "找不到 node（探针和转发要用；PATH 上要有 node 22 以上）"
command -v Xvfb >/dev/null 2>&1 || v_refuse 2 "找不到 Xvfb（apt install xvfb）"
row() { printf '%s %s\n' "$(date +%H:%M:%S)" "$*"; }
ok()  { if [ "$#" = 2 ]; then v_ok "$1" "$2"; else v_ok - "$*"; fi; }
bad() { if [ "$#" = 2 ]; then v_fail "$1" "$2"; else v_fail - "$*"; fi; }
# 探针自带超时；外层这个 timeout 只是兜底——等类的命令要等好几分钟（断网 330 秒），不能用 60 秒把它掐掉（第 9 轮踩到）。
PROBE() { local to=60; case "$1" in wait-*) to=420 ;; esac; timeout "$to" node "$TOOLS/fault-probe.mjs" "$CDP" "$@" 2>/dev/null; }
jget() { python3 -c 'import sys,json
try:
    print(json.load(sys.stdin)[sys.argv[1]])
except Exception:
    print("-")' "$1"; }
apps() { pgrep -u "$(id -u)" -f "^$H/.*(squashfs-root|appimage_extracted_[0-9a-f]+)/dsbot( |$)" 2>/dev/null | wc -l; }
# 截图用 X11 整屏：页面卡住时经调试接口截的图会挂住。没有 xwd/ffmpeg 就不截。
shot() { if command -v xwd >/dev/null 2>&1 && command -v ffmpeg >/dev/null 2>&1; then DISPLAY="$DISP" xwd -root -silent -out "$T/fi-x.xwd" 2>/dev/null && ffmpeg -loglevel error -y -i "$T/fi-x.xwd" -frames:v 1 "$SHOTS/$1" 2>/dev/null; rm -f "$T/fi-x.xwd"; fi; }
engines() { pgrep -u "$(id -u)" -f "^$H/.*resources/app/src/host[.]mjs" 2>/dev/null | wc -l; }
XVFB_PIDFILE="$T/fi-xvfb.pid"; rm -f "$XVFB_PIDFILE"
SHOTS="$T/fi-shots"; mkdir -p "$SHOTS"
cleanup() {   # 由 verdict.sh 的 EXIT trap 调一次：关界面、等退出、关转发、清掉自己起的 Xvfb；不判对错、不 exit
  local X
  if [ -n "$CDP" ]; then timeout 20 node "$CLOSE_JS" "$CDP" >/dev/null 2>&1; fi
  for _ in $(seq 1 20); do [ "$(apps)" = 0 ] && break; sleep 1; done
  if [ -n "$T" ] && [ -f "$CTL" ]; then echo quit > "$CTL"; sleep 1; fi
  xvfb_reap_pidfile "$XVFB_PIDFILE" "$DISP" "$REPO"   # 和各份判据同一个清法（scripts/lib/xvfb.sh）：只清启动器记下的那一个，清不掉会出声（第 32 轮只读审查 A7）
  rm -f "$XVFB_PIDFILE" "$H/.ds-bot/bot/state.lock" 2>/dev/null
}
verdict_cleanup cleanup
V_SAY=row
GATEWAY="${GATEWAY:-127.0.0.1:4001}"
F3ON="${F3:-0}"
MSG='Reply with exactly the word PONG and nothing else. Do not use any tools.'
CTL="$T/fi-proxy.ctl"; rm -f "$T/fi-proxy.pid"
# 转发：状态写在控制文件里（up / down / hole / quit），它自己退出。
proxy_start() { echo up > "$CTL"; (cd "$T" && setsid nohup node "$TOOLS/gateway-proxy.mjs" "$PP" "$GATEWAY" "$CTL" > "$T/fi-proxy.log" 2>&1 < /dev/null & echo $! > "$T/fi-proxy.pid"); sleep 1; }
proxy_mode() { echo "$1" > "$CTL"; sleep 1; }
proxy_code() { curl -s -o /dev/null -w '%{http_code}' --max-time 4 "http://127.0.0.1:$PP/v1/models"; }
proxy_stop() { if [ -f "$T/fi-proxy.pid" ]; then echo quit > "$CTL"; for _ in $(seq 1 20); do kill -0 "$(cat "$T/fi-proxy.pid")" 2>/dev/null || break; sleep 0.5; done; fi; rm -f "$T/fi-proxy.pid"; sleep 0.5; }
proxy_left() { cat "$T/fi-proxy.pid" 2>/dev/null || echo 无; }

# 取 key（只给应用进程的环境，不打印）。优先环境变量，其次 DSBOT_KEYFILE 里的 LITELLM_MASTER_KEY。
KEYFILE="${DSBOT_KEYFILE:-$REPO/app/ui/.env}"
if [ -z "${DSH_LITELLM_API_KEY:-}" ]; then
  DSH_LITELLM_API_KEY="$(python3 -c 'import re,sys;print(re.search(r"^LITELLM_MASTER_KEY[ ]*=(.*)$",open(sys.argv[1]).read(),re.M).group(1).strip().strip(chr(34)+chr(39)))' "$KEYFILE" 2>/dev/null)" || true
fi
[ -n "${DSH_LITELLM_API_KEY:-}" ] || v_refuse 3 "没有网关 key：环境里没有 DSH_LITELLM_API_KEY，$KEYFILE 里也没有 LITELLM_MASTER_KEY"
K="$DSH_LITELLM_API_KEY"

TOOLS="$REPO/work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts"
CLOSE_JS="$REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/close-browser.mjs"
[ -r "$TOOLS/fault-probe.mjs" ] && [ -r "$TOOLS/gateway-proxy.mjs" ] && [ -r "$CLOSE_JS" ] || v_refuse 2 "找不到 $TOOLS/fault-probe.mjs 或 $CLOSE_JS（这个脚本和证据目录里的探针、转发、退出脚本是一对的）——HIVEBOT_REPO 指对了吗？"

# 显示号从 :91 起找一个没在用的；调试端口：参数给了就用它，否则找空闲的。
used="$(pgrep -af '^Xvfb :9[1-8] ' 2>/dev/null | awk '{print $3}' | tr -d ':' | tr '\n' ' ')"
for n in 91 92 93 94 95 96 97 98; do case " $used " in *" $n "*) ;; *) DISP=":$n"; break;; esac; done
[ -n "$DISP" ] || v_refuse 2 "显示号 :91 到 :98 都被占了，先关掉别的测试"
(cd "$REPO" && setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 >/dev/null 2>&1 &)   # 在仓库根目录下起：清 Xvfb 的那个库函数只肯清工作目录在白名单里的进程（第 32 轮整改复查 N6）
sleep 1; pgrep -f "^Xvfb $DISP " | head -n 1 > "$XVFB_PIDFILE"
CDP="${3:-$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1]);s.close()')}"
# 起界面：不带 DSH_HOME / DSH_PROFILE（否则引擎会写进真实的 ~/.dsh——2026-12-08 事故）。数据目录用 DS_BOT_HOME 明确指定：
# DS-Bot 平时记的是 <userData>/locations.json 里的绝对路径，只改 HOME 的话，一个复制出来的 home 会照着这份记录写回原来那个 home。
mkdir -p "$H/tmp" "$H/run"
wait_page() {   # 等团队窗口页（地址以 http://127.0.0.1 开头）；80 秒内没出现就带着应用日志的末尾中止（带 token 的地址打码）
  local i n
  for i in $(seq 1 160); do
    n=$(curl -s --max-time 2 "http://127.0.0.1:$CDP/json/list" 2>/dev/null | python3 -c 'import json,sys
try:
    print(sum(1 for p in json.load(sys.stdin) if p.get("type") == "page" and str(p.get("url", "")).startswith("http://127.0.0.1")))
except Exception:
    print(0)' 2>/dev/null)
    [ "${n:-0}" != 0 ] && return 0; sleep 0.5; done
  v_abort "80 秒内团队窗口页没出现（应用日志 $1 的末尾，带 token 的地址已打码）：$(grep -v dbus "$T/$1" | tail -n 4 | sed -E 's/token=[A-Za-z0-9_-]+/token=<隐藏>/g' | tr '\n' ' ' | cut -c1-500)"
}
launch() { # $1 = 这次启动用的 key；$2 = 日志名
  (cd "$T" && env -u ELECTRON_RUN_AS_NODE -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DS_BOT_HOME="$H/.ds-bot" DS_BOT_WORKSPACE="$H/DS Bot" HOME="$H" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS="unix:path=$H/run/no-bus" DISPLAY="$DISP" DSH_LITELLM_API_KEY="$1" setsid nohup ./squashfs-root/AppRun --remote-debugging-port="$CDP" --no-sandbox > "$T/$2.log" 2>&1 < /dev/null &)
  wait_page "$2"
  PROBE dismiss >/dev/null 2>&1 || true
}
# close_app：等同托盘菜单的 Quit DS Bot（Browser.close），然后等应用和引擎都退净；没退净就中止——
# 留着一个引擎在跑时去装插件，provision.sh 的守卫会拒绝（这是对的，不是它的错）。
close_app() {
  local i n e
  PROBE close >/dev/null 2>&1
  for i in $(seq 1 40); do n=$(apps); e=$(engines); [ "$n" = 0 ] && [ "$e" = 0 ] && return 0; sleep 1; done
  v_abort "退出 DS-Bot 后 40 秒内没退净（应用 $(apps)、引擎 $(engines)）——先查清楚再跑，不能带着一个在跑的引擎往下走"
}
turn_of() { PROBE state | jget turn; }
reply_is_pong() { [ "$1" != timeout ] && [ "$(echo "$1" | jget prev)" = PONG ]; }

row "base: DS-Bot ${APP_V:-读不到}，home=$H，网关 $GATEWAY 经 127.0.0.1:$PP，显示 $DISP，调试端口 $CDP"
if [ "$(apps)" != 0 ] || [ "$(engines)" != 0 ]; then v_abort "这个 home 上已经有 DS-Bot 在跑（应用 $(apps)、引擎 $(engines)）——先完全退出它，再来跑故障注入"; fi

proxy_start; [ "$(proxy_code)" != 000 ] || v_abort "转发没起来（127.0.0.1:$PP 连不上；网关 $GATEWAY 在吗？）"
# 空的隔离 home：先让桌面壳自己首启一次（真实用户就是这么来的：它建出 profile 骨架和团队工作区），完全退出后装插件，
# 再启动并给 Chief 选模型。已经有安装记录的 home 直接用（比如 fresh-boot.sh 跑完的 home-fresh）。
FIRST_RUN=0
if [ ! -f "$H/.ds-bot/profiles/ds-bot/.hivebot-install.json" ]; then
  FIRST_RUN=1; mkdir -p "$H"
  if [ ! -f "$H/.ds-bot/profiles/ds-bot/cordis.patch.yml" ]; then
    row "首启：空的隔离 home 先让桌面壳自己起一次（建出 profile 骨架和团队工作区），然后完全退出"
    launch "$K" gui-first-run
    close_app
    [ -f "$H/.ds-bot/profiles/ds-bot/cordis.patch.yml" ] || v_abort "桌面壳首启后没有 profile 骨架（看 $T/gui-first-run.log）"
    rm -f "$H/.ds-bot/bot/state.lock" 2>/dev/null
  fi
  row "provision：隔离 home 里还没有插件，现在装（--base-url http://127.0.0.1:$PP/v1）"
  (cd "$REPO" && bash scripts/dsbot-provision/provision.sh "$H" --app-dir "$T/squashfs-root" --base-url "http://127.0.0.1:$PP/v1" > "$T/fi-provision.log" 2>&1) || v_abort "隔离 home 上装插件失败（最后几行见 $T/fi-provision.log）：$(tail -n 3 "$T/fi-provision.log" | tr '\n' ' ' | cut -c1-300)"
fi
launch "$K" gui-g0
if [ "$FIRST_RUN" = 1 ]; then
  MODEL="$(sed -n 's/^ *model: *//p' "$H/.ds-bot/profiles/ds-bot/cordis.patch.yml" | head -n 1 | tr -d '"')"
  CHIEF="$(PROBE pick-model "$MODEL" 60000)"
  case "$CHIEF" in session-*|chief*) ;; *) v_abort "60 秒内没等到 Chief 出现、没能给它选模型（$CHIEF）";; esac
  row "已给 Chief（$CHIEF）选模型 $MODEL"
fi

# G0 对照
# 等整个 home 安静，不只是 Chief 空闲：worker 可能还在收上一份活，它的回报会占掉对照消息后面那一轮（第 32 轮实测，K-060）。
I=$(PROBE wait-quiet 240000)
case "$I" in quiet*|*'->quiet '*) ok "G0" "空下来了：Chief 和别的 Bot 都没有在进行的一轮（$I）" ;; *) bad "G0" "240 秒内没有空下来（$I）" ;; esac
CHIEF=$(PROBE state | jget chief); T0=$(turn_of)
PROBE send "$CHIEF" "$MSG" >/dev/null
R=$(PROBE wait-reply "$T0" 60000)
if reply_is_pong "$R"; then ok "G0" "对照：正常时 Chief 回 PONG（$(echo "$R" | jget secs) 秒）"
else bad "G0" "对照没通过（$R），后面的读数没有意义，停在这里"; shot 00-control-failed.png; v_abort "对照组没通过"; fi

# F1 网关停
proxy_mode down
code=$(proxy_code)
if [ "$code" = 000 ]; then ok "F1a" "网关停：代理端口连接被拒（已有的长连接也断了）"; else bad "F1a" "转发没停掉（http $code）"; fi
T1=$(turn_of); N1=$(PROBE count-text 'Could not reach the model service')
PROBE send "$CHIEF" "$MSG" >/dev/null
W=$(PROBE wait-text-count 'Could not reach the model service' "$N1" 60000)
case "$W" in found*) ok "F1b" "界面出现「Could not reach the model service.」：$W" ;; *) bad "F1b" "60 秒内没有出现新的「Could not reach the model service.」（$W）" ;; esac
PROBE wait-idle 90000 >/dev/null
S=$(PROBE state)
if [ "$(echo "$S" | jget act)" = "-" ] && [ "$(echo "$S" | jget turn)" -gt "$T1" ] && [ "$(echo "$S" | jget prev)" != PONG ]; then ok "F1c" "Chief 停下来等用户，没有假装回答"; else bad "F1c" "Chief 的状态不对：$S"; fi
if PROBE tail 1500 | grep -q 'Retry'; then ok "F1d" "卡片上有 Retry 和 Technical details"; else bad "F1d" "卡片上没有 Retry"; fi
shot 01-gateway-down.png
proxy_mode up
[ "$(proxy_code)" != 000 ] || bad "F1e" "转发没恢复"
PROBE click-last Retry >/dev/null
R=$(PROBE wait-reply "$T1" 60000)
if reply_is_pong "$R"; then ok "F1f" "恢复转发后点 Retry：$(echo "$R" | jget secs) 秒回 PONG，不用重启"; else bad "F1f" "点 Retry 后 60 秒内没有回 PONG（$R）"; fi
shot 02-gateway-back-retry.png

# F2 key 错（换回正确的 key 之后要再点一次 Retry：上一轮失败的那句话还停在那里）
printf '%s=%s\n' LITELLM_MASTER_KEY sk-wrong-key-for-fault-injection > "$T/fi-bad.env"
close_app
launch sk-wrong-key-for-fault-injection gui-f2
CHIEF=$(PROBE state | jget chief); T2=$(turn_of)
N2=$(PROBE count-text 'refused this request')
PROBE send "$CHIEF" "$MSG" >/dev/null
W=$(PROBE wait-text-count 'refused this request' "$N2" 30000)
case "$W" in found*) ok "F2a" "带错误的 key：$W 出现新的「…refused this request」卡片" ;; *) bad "F2a" "30 秒内没有出现新的「refused this request」（$W）" ;; esac
LINE=$(PROBE tail 1500 | grep -iE 'No connected db\.|http 40[13]|Authentication|Invalid (token|api)|unauthorized' | tail -n 1 | cut -c1-120)
if [ -n "$LINE" ]; then ok "F2b" "卡片文字：「$LINE」（网关对错误 key 的原话）"; else bad "F2b" "卡片文字里认不出是 key 的问题（Technical details 里应有 401 或 No connected db.）"; fi
shot 03-wrong-key.png
close_app
launch "$K" gui-f2b
PROBE click-last Retry >/dev/null
R=$(PROBE wait-reply "$T2" 60000)
if reply_is_pong "$R"; then ok "F2c" "换回正确的 key 重启后点 Retry：$(echo "$R" | jget secs) 秒回 PONG"; else bad "F2c" "换回正确的 key 后 60 秒内没有回 PONG（$R）"; fi

# F3 断网（可选）
if [ "$F3ON" = 1 ]; then
  close_app; proxy_mode hole
  launch "$K" gui-f3
  CHIEF=$(PROBE state | jget chief); T3=$(turn_of)
  N3=$(PROBE count-text 'Retried (1/5)')
  PROBE send "$CHIEF" "$MSG" >/dev/null
  W=$(PROBE wait-text-count 'Retried (1/5)' "$N3" 330000)
  case "$W" in found*) ok "F3a" "断网：$W 才出现第一行重试提示（上游每等 5 分钟判一次超时，最多重试 5 次）" ;; *) bad "F3a" "330 秒内没有出现新的重试提示（$W）" ;; esac
  shot 04-offline.png
  proxy_mode up
  R=$(PROBE wait-reply "$T3" 120000)
  if reply_is_pong "$R"; then ok "F3b" "路由恢复后不点任何东西：$(echo "$R" | jget secs) 秒自动回 PONG"; else bad "F3b" "路由恢复后 2 分钟内没有自动回 PONG（$R）"; fi
fi

# 收尾
close_app; proxy_stop
A=$(apps); E=$(engines); L=$(ls "$H/.ds-bot/bot/state.lock" 2>/dev/null | wc -l); PL=$(proxy_left)
if [ "$A" = 0 ] && [ "$E" = 0 ] && [ "$L" = 0 ] && [ "$PL" = 无 ]; then ok "收尾" "应用 0、引擎 0、转发已退出、state.lock 不在"; else bad "收尾" "没干净：应用 $A、引擎 $E、lock $L、转发 pid $PL"; fi
v_done