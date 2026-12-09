#!/usr/bin/env bash
# stored-key-walk.sh —— 「不带环境变量、在 DS-Bot 设置里粘 key」这条路的可重放判据（p10 第 27 轮，K-049）。
#
# 为什么要有它：两种给 key 的办法里，只有「带环境变量」那种有判据（fresh-boot.sh、ac1-walk.sh、main-path-walk.sh、demo-run.sh）；
# 新手最省事的那种——启动后在 DS-Bot 自己的 Settings → Models → LiteLLM (local) 里粘进去——第 23 轮是人手经调试接口点界面走通的，
# 再回归只能靠人。这里把它写成脚本：照根 README「一键开始」的顺序走（① 首启并退出 → ③ 安装 → ④ 启动后粘 key、选模型 →
# 建成员、建群、派活、拿结果 → 完全退出再启动（key 还在）→ 撤销接入、重新接入）。
#
# 用法：scripts/stored-key-walk.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> [调试端口]
#   隔离 home 必须不存在或没有 .ds-bot（这份判据就是「全新安装」）；不要指向真实的 ~/.ds-bot。
#   环境变量：GATEWAY=127.0.0.1:4001；DSH_LITELLM_API_KEY 或 DSBOT_KEYFILE（只用来核对转发、和往 DS-Bot 的输入框里打字；不进 DS-Bot 进程的环境）。
#
# 判据（全部满足才是 PASS；结论行与退出码由 scripts/lib/verdict.sh 出）：
#   S1 全新的 home：不带 DSH_LITELLM_API_KEY 首启，首屏「I don't have a model yet」；完全退出后建出 profile 骨架
#   S2 安装（provision.sh --app-dir，网关地址经转发）
#   S3 启动（引擎环境里没有 DSH_LITELLM_API_KEY）：首屏还是「I don't have a model yet」+ Open settings to set up a custom model
#   S4 在 DS-Bot 设置里粘 key：Open settings → Models → LiteLLM (local) → API key 里打 key、回车 → 「Key set」；回到聊天后首屏变成「Pick a model for me first」
#   S5 点首屏「LiteLLM (local)」分组里的模型按钮 → Chief 开场
#   S6 主路径：建成员 Recorder-A → 建群（Chief + Recorder-A）→ 群里 @Chief 派活 → 文件落盘在 <home>/DS Bot/、内容对得上 → Chief 回话、空下来
#   S7 验证命令（终端里不带 key）：health-check.sh 就绪；model-check.sh 读 DS-Bot 设置里存的那条 → rc=0
#   S8 完全退出再启动：不用再粘 key，Chief 直接可用（回 PONG）
#   S9 撤销接入（uninstall.sh）→ 再启动：profile 里没有 litellm provider、没有 key，界面上没有 LiteLLM (local) 的模型按钮；
#      Chief、成员、会话都还在（撤销只还原 profile，不动使用者的 Bot 和凭据——0.4.7 实测 Chief 仍能回话）
#   S10 重新接入：provision.sh → 启动 → Chief 直接可用（它选过的模型还在；给 Chief 发一句回 PONG）
#   收尾：应用 0、引擎 0、state.lock 不在、转发已退出
# 最后一行 RESULT: PASS（或 FAIL (n) / INCOMPLETE / ABORTED / REFUSED）on DS-Bot <版本>（repo …；试验目录 …）。
# 退出码：0 通过；1 有判据不过或必需的检查没结论；2 用法不对；3 没 key；4 没跑完。
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/.." && pwd)}"
. "$REPO/scripts/lib/verdict.sh"; verdict_init "设置里粘 key"
T=""; H=""; CDP=""; PP=4032; DISP=""; XVFB_PIDFILE=""; CTL=""   # 收尾函数在拒绝路径上也会被调到：先给空值
usage() { cat >&2 <<'EOF'
用法：scripts/stored-key-walk.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> [调试端口]
  隔离 home 必须不存在或没有 .ds-bot：这份判据走的就是全新安装。不要指向真实的 ~/.ds-bot。
  环境变量：GATEWAY=127.0.0.1:4001；DSH_LITELLM_API_KEY 或 DSBOT_KEYFILE。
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
if [ -e "$H/.ds-bot" ]; then v_refuse 2 "隔离 home 里已经有 .ds-bot（$H）：这份判据走的是全新安装，换一个空的目录"; fi
case "${3:-}" in ''|*[!0-9]*) [ -z "${3:-}" ] || { usage; v_refuse 2 "调试端口不是数字：$3"; };; esac
for c in curl python3 node Xvfb; do command -v "$c" >/dev/null 2>&1 || v_refuse 2 "找不到 $c（node 要 22 以上；Xvfb：apt install xvfb）"; done
row() { printf '%s %s\n' "$(date +%H:%M:%S)" "$*"; }
ok()  { if [ "$#" = 2 ]; then v_ok "$1" "$2"; else v_ok - "$*"; fi; }
bad() { if [ "$#" = 2 ]; then v_fail "$1" "$2"; else v_fail - "$*"; fi; }
jget() { python3 -c 'import sys,json
try:
    print(json.load(sys.stdin)[sys.argv[1]])
except Exception:
    print("-")' "$1"; }
apps() { pgrep -u "$(id -u)" -f "^$H/.*(squashfs-root|appimage_extracted_[0-9a-f]+)/dsbot( |$)" 2>/dev/null | wc -l; }
engines() { pgrep -u "$(id -u)" -f "^$H/.*resources/app/src/host[.]mjs" 2>/dev/null | wc -l; }
shot() { if command -v xwd >/dev/null 2>&1 && command -v ffmpeg >/dev/null 2>&1; then DISPLAY="$DISP" xwd -root -silent -out "$T/sk-x.xwd" 2>/dev/null && ffmpeg -loglevel error -y -i "$T/sk-x.xwd" -frames:v 1 "$SHOTS/$1" 2>/dev/null; rm -f "$T/sk-x.xwd"; fi; }
XVFB_PIDFILE="$T/sk-xvfb.pid"; rm -f "$XVFB_PIDFILE"
SHOTS="$T/sk-shots"; mkdir -p "$SHOTS"
cleanup() {   # 由 verdict.sh 的 EXIT trap 调一次：关界面、等退出、关转发、清掉自己起的 Xvfb；不判对错、不 exit
  local X
  if [ -n "$CDP" ]; then timeout 20 node "$CLOSE_JS" "$CDP" >/dev/null 2>&1; fi
  for _ in $(seq 1 20); do [ "$(apps)" = 0 ] && [ "$(engines)" = 0 ] && break; sleep 1; done
  if [ -n "$CTL" ] && [ -f "$CTL" ]; then echo quit > "$CTL"; sleep 1; fi
  if [ -n "$XVFB_PIDFILE" ] && [ -f "$XVFB_PIDFILE" ]; then X=$(cat "$XVFB_PIDFILE"); case "$(ps -o cmd= -p "$X" 2>/dev/null)" in "Xvfb $DISP "*) python3 "$REPO/scripts/bot-reap" "$X" >/dev/null 2>&1;; esac; fi
  rm -f "$XVFB_PIDFILE" "$H/.ds-bot/bot/state.lock" 2>/dev/null
}
verdict_cleanup cleanup
V_SAY=row
TOOLS="$REPO/work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts"
MP="$REPO/work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/mp-hands.mjs"
CLOSE_JS="$REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/close-browser.mjs"
[ -r "$TOOLS/fault-probe.mjs" ] && [ -r "$TOOLS/gateway-proxy.mjs" ] && [ -r "$MP" ] && [ -r "$CLOSE_JS" ] || v_refuse 2 "找不到 $TOOLS/fault-probe.mjs、gateway-proxy.mjs、$MP 或 $CLOSE_JS（这份判据和证据目录里的探针、转发、手、退出脚本是一对的）——HIVEBOT_REPO 指对了吗？"
GATEWAY="${GATEWAY:-127.0.0.1:4001}"
MSG='Reply with exactly the word PONG and nothing else. Do not use any tools.'
CTL="$T/sk-proxy.ctl"; rm -f "$T/sk-proxy.pid"
proxy_start() { echo up > "$CTL"; (cd "$T" && setsid nohup node "$TOOLS/gateway-proxy.mjs" "$PP" "$GATEWAY" "$CTL" > "$T/sk-proxy.log" 2>&1 < /dev/null & echo $! > "$T/sk-proxy.pid"); sleep 1; }
proxy_stop() { if [ -f "$T/sk-proxy.pid" ]; then echo quit > "$CTL"; for _ in $(seq 1 20); do kill -0 "$(cat "$T/sk-proxy.pid")" 2>/dev/null || break; sleep 0.5; done; fi; rm -f "$T/sk-proxy.pid"; sleep 0.5; }
proxy_left() { cat "$T/sk-proxy.pid" 2>/dev/null || echo 无; }
# 取 key（只用来核对转发、和往 DS-Bot 的输入框里打字；不放进 DS-Bot 进程的环境，也不打印）。优先环境变量，其次 DSBOT_KEYFILE 里的 LITELLM_MASTER_KEY。
KEYFILE="${DSBOT_KEYFILE:-$REPO/app/ui/.env}"
if [ -z "${DSH_LITELLM_API_KEY:-}" ]; then
  DSH_LITELLM_API_KEY="$(python3 -c 'import re,sys;print(re.search(r"^LITELLM_MASTER_KEY[ ]*=(.*)$",open(sys.argv[1]).read(),re.M).group(1).strip().strip(chr(34)+chr(39)))' "$KEYFILE" 2>/dev/null)" || true
fi
[ -n "${DSH_LITELLM_API_KEY:-}" ] || v_refuse 3 "没有网关 key：环境里没有 DSH_LITELLM_API_KEY，$KEYFILE 里也没有 LITELLM_MASTER_KEY"
K="$DSH_LITELLM_API_KEY"
umask 077; printf '%s\n' "$K" > "$T/sk-key"; umask 022   # 探针从这个文件读 key（不进命令行）
# 模型名：装的时候写进模型路由的那个。取安装器的默认（和真实用户不带 --model 时一样）：glm-5.3-flash。
MODEL=glm-5.3-flash
PROBE() { local to=90; case "$1" in wait-*) to=420 ;; esac; timeout "$to" node "$TOOLS/fault-probe.mjs" "$CDP" "$@" 2>/dev/null; }
HANDS() { timeout 300 node "$MP" "$CDP" "$@" 2>/dev/null; }
# 显示号从 :91 起找一个没在用的；调试端口：参数给了就用它，否则找空闲的。
used="$(pgrep -af '^Xvfb :9[1-8] ' 2>/dev/null | awk '{print $3}' | tr -d ':' | tr '\n' ' ')"
for n in 91 92 93 94 95 96 97 98; do case " $used " in *" $n "*) ;; *) DISP=":$n"; break;; esac; done
[ -n "$DISP" ] || v_refuse 2 "显示号 :91 到 :98 都被占了，先关掉别的测试"
setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 >/dev/null 2>&1 &
sleep 1; pgrep -f "^Xvfb $DISP " | head -n 1 > "$XVFB_PIDFILE"
CDP="${3:-$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1]);s.close()')}"
mkdir -p "$H/tmp" "$H/run"
wait_page() {   # 等团队窗口页（只认 type=page 且地址以 http://127.0.0.1 开头）；80 秒内没出现就中止（日志里的 token 打码）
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
launch() { # $1 = 日志名。不带 DSH_LITELLM_API_KEY（这份判据走的就是不带环境变量的路）；也不带 DSH_HOME / DSH_PROFILE。
  (cd "$T" && env -i HOME="$H" PATH="$PATH" LANG=C.UTF-8 DISPLAY="$DISP" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" XDG_SESSION_TYPE=x11 DBUS_SESSION_BUS_ADDRESS="unix:path=$H/run/no-bus" DS_BOT_HOME="$H/.ds-bot" DS_BOT_WORKSPACE="$H/DS Bot" setsid nohup "$T/squashfs-root/AppRun" --remote-debugging-port="$CDP" > "$T/$1" 2>&1 < /dev/null &)
  wait_page "$1"
  PROBE dismiss >/dev/null 2>&1 || true
}
close_app() {
  local i
  PROBE close >/dev/null 2>&1
  for i in $(seq 1 40); do [ "$(apps)" = 0 ] && [ "$(engines)" = 0 ] && return 0; sleep 1; done
  v_abort "退出 DS-Bot 后 40 秒内没退净（应用 $(apps)、引擎 $(engines)）"
}
envkey() { local p n=0; for p in $(pgrep -u "$(id -u)" -f "^$H/.*resources/app/src/host[.]mjs"); do n=$((n + $(tr '\0' '\n' < "/proc/$p/environ" | grep -c '^DSH_LITELLM_API_KEY='))); done; echo "$n"; }   # 引擎环境里有这个变量的进程数
first_screen() { PROBE first-screen "${1:-20000}"; }   # no-model / pick / ready / other:<前 60 字>

row "base: DS-Bot ${APP_V:-读不到}，home=$H，网关 $GATEWAY 经 127.0.0.1:$PP，显示 $DISP，调试端口 $CDP，模型 $MODEL"
proxy_start; [ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 4 "http://127.0.0.1:$PP/v1/models")" != 000 ] || v_abort "转发没起来（127.0.0.1:$PP 连不上；网关 $GATEWAY 在吗？）"
if [ "$(apps)" != 0 ] || [ "$(engines)" != 0 ]; then v_abort "这个 home 上已经有 DS-Bot 在跑（应用 $(apps)、引擎 $(engines)）"; fi

# S1 全新的 home：不带 key 首启、退出
launch gui-s1
N="$(envkey)"; FS="$(first_screen)"
if [ "$N" = 0 ] && [ "$FS" = no-model ]; then ok "S1" "不带 DSH_LITELLM_API_KEY 首启：首屏「I don't have a model yet」；引擎环境里有这个变量的进程数 0"; else bad "S1" "首屏=$FS，引擎环境里有 key 的进程数=$N"; fi
shot 01-first-launch-no-env-key.png
close_app
[ -f "$H/.ds-bot/profiles/ds-bot/cordis.patch.yml" ] || v_abort "桌面壳首启后没有 profile 骨架（看 $T/gui-s1.log）"
rm -f "$H/.ds-bot/bot/state.lock" 2>/dev/null

# S2 安装
if (cd "$REPO" && env -u DSH_LITELLM_API_KEY bash scripts/dsbot-provision/provision.sh "$H" --app-dir "$T/squashfs-root" --base-url "http://127.0.0.1:$PP/v1" --model "$MODEL" > "$T/sk-provision.log" 2>&1); then ok "S2" "provision rc=0（--model $MODEL，网关经转发）"; else bad "S2" "provision 失败：$(tail -n 2 "$T/sk-provision.log" | tr '\n' ' ' | cut -c1-200)"; v_abort "全新 home 上装不了插件，后面走不下去"; fi

# S3 启动（环境里没有 key）
launch gui-s3
N="$(envkey)"; FS="$(first_screen)"
if [ "$N" = 0 ] && [ "$FS" = no-model ]; then ok "S3" "装好插件、不带 key 启动：首屏仍是「I don't have a model yet」+ Open settings to set up a custom model"; else bad "S3" "首屏=$FS，引擎环境里有 key 的进程数=$N"; fi

# S4 在 DS-Bot 设置里粘 key
R="$(PROBE set-key "$T/sk-key" 30000)"
shot 02-after-set-key.png
if echo "$R" | grep -q '"saved":true' && echo "$R" | grep -q '"first":true'; then ok "S4" "设置里粘 key：Key set；回到聊天后首屏变成「Pick a model for me first」（$(echo "$R" | jget secs) 秒）"; else bad "S4" "粘 key 没走通：$R"; v_abort "key 没存进去，后面的步骤没有意义"; fi
CRED="$H/.ds-bot/.credentials.yaml"
if [ -r "$CRED" ] && grep -q 'DSH_LITELLM_API_KEY' "$CRED" && ! grep -qF "$K" "$T/gui-s3.log"; then ok "S4b" "key 存进了 DS-Bot 自己的凭据文件（.credentials.yaml，0.4.7 是明文，权限 $(stat -c %a "$CRED")）；应用日志里没有 key"; else bad "S4b" "凭据文件里没有 DSH_LITELLM_API_KEY，或应用日志里出现了 key"; fi

# S5 点模型按钮 → 开场
HANDS ready 60000 >/dev/null 2>&1 || true
R="$(PROBE pick-model "$MODEL" 60000)"
FS="$(first_screen 60000)"
if [ "$FS" = ready ]; then ok "S5" "点首屏的模型按钮（$MODEL · LiteLLM (local)）后 Chief 开场"; else bad "S5" "没等到开场：$FS"; v_abort "Chief 没开场"; fi
shot 03-chief-opening.png

# S6 主路径
BOT=Recorder-A; MARKER=classroom-A.txt; EXPECT=HIVEBOT-A-OK
HANDS dismiss >/dev/null 2>&1 || true
R="$(HANDS newbot "$BOT" 记录验收结果 30000)"
case "$R" in *'"ok":true'*) ok "S6a" "建成员 $BOT（$(echo "$R" | jget createMs) 毫秒；职责存进了状态）";; *) bad "S6a" "建成员没走完：$(echo "$R" | jget why)";; esac
R="$(HANDS newgroup Chief "$BOT" 30000)"
case "$R" in *'"ok":true'*) ok "S6b" "建群 Chief + $BOT（$(echo "$R" | jget groupMs) 毫秒）";; *) bad "S6b" "建群没走完：$(echo "$R" | jget why)";; esac
sleep 3
R="$(HANDS send Chief "请派 $BOT 在团队工作区创建 $MARKER，文件只写一行 $EXPECT。完成后请 $BOT 在本群回复文件名。" 20000)"
case "$R" in *'"ok":true'*) ok "S6c" "群里 @Chief 派活";; *) bad "S6c" "派活没发出去：$(echo "$R" | jget why)";; esac
T0=$(date +%s)
for i in $(seq 1 90); do [ -f "$H/DS Bot/$MARKER" ] && break; sleep 2; done
if [ -f "$H/DS Bot/$MARKER" ]; then ok "S6d" "文件落盘（$(( $(date +%s) - T0 )) 秒）：DS Bot/$MARKER = $(head -c 60 "$H/DS Bot/$MARKER" | tr '\n' ' ')"; else bad "S6d" "180 秒内文件没落盘（$H/DS Bot/$MARKER）"; fi
[ "$(cat "$H/DS Bot/$MARKER" 2>/dev/null)" = "$EXPECT" ] && ok "S6e" "文件内容对（$EXPECT）" || bad "S6e" "文件内容不对：$(head -c 80 "$H/DS Bot/$MARKER" 2>/dev/null)"
R="$(HANDS settle 240000)"
case "$R" in *'"ok":true'*) ok "S6f" "Chief 回话、侧栏空下来（$(echo "$R" | jget settledMs) 毫秒）";; *) bad "S6f" "240 秒内没有空下来：$R";; esac
HANDS page 3000 > "$T/sk-page-s6.txt" 2>/dev/null || true
grep -q "$MARKER" "$T/sk-page-s6.txt" && ok "S6g" "群聊文字里看得到文件名 $MARKER" || bad "S6g" "群聊文字里找不到文件名（$T/sk-page-s6.txt）"
shot 04-group-result.png

# S7 验证命令（终端里不带 key）
if (cd "$REPO" && env -u DSH_LITELLM_API_KEY DSBOT_HOME="$H" DSBOT_TRIAL="$T" bash scripts/health-check.sh > "$T/sk-health.txt" 2>&1); then ok "S7a" "health-check（终端里没有 key）rc=0：$(grep -m1 'RESULT' "$T/sk-health.txt")"; else bad "S7a" "health-check rc≠0：$(grep -m1 'RESULT' "$T/sk-health.txt")"; fi
if (cd "$REPO" && env -u DSH_LITELLM_API_KEY DSBOT_HOME="$H" bash scripts/model-check.sh > "$T/sk-model.txt" 2>&1); then ok "S7b" "model-check（终端里没有 key）rc=0：$(grep -m1 '用的是' "$T/sk-model.txt" | cut -c1-70)"; else bad "S7b" "model-check rc≠0：$(tail -n 1 "$T/sk-model.txt" | cut -c1-140)"; fi

# S8 完全退出再启动
close_app
launch gui-s8
I="$(PROBE wait-idle 120000)"
case "$I" in idle*|busy*"->"idle*) ok "S8a" "重启后 Chief 空下来了（$I）";; *) bad "S8a" "重启后 Chief 没空下来（$I）";; esac
CHIEF="$(PROBE state | jget chief)"; T1="$(PROBE state | jget turn)"
PROBE send "$CHIEF" "$MSG" >/dev/null
R="$(PROBE wait-reply "$T1" 60000)"
if [ "$R" != timeout ] && [ "$(echo "$R" | jget prev)" = PONG ]; then ok "S8b" "不用再粘 key：重启后给 Chief 发一句，$(echo "$R" | jget secs) 秒回 PONG"; else bad "S8b" "重启后 Chief 没回 PONG（$R）"; fi

# S9 撤销接入
close_app
if (cd "$REPO" && env -u DSH_LITELLM_API_KEY bash scripts/dsbot-provision/uninstall.sh "$H" --app-dir "$T/squashfs-root" > "$T/sk-uninstall.log" 2>&1); then ok "S9a" "uninstall rc=0"; else bad "S9a" "uninstall 失败：$(tail -n 2 "$T/sk-uninstall.log" | tr '\n' ' ' | cut -c1-200)"; fi
launch gui-s9
if grep -qE '^ *litellm:' "$H/.ds-bot/profiles/ds-bot/cordis.patch.yml" 2>/dev/null; then bad "S9b" "撤销后 profile 里还有 litellm provider"; else ok "S9b" "撤销后 profile 里没有 litellm provider（patch 已还原）"; fi
if grep -qF "$(cat "$T/sk-key")" "$H/.ds-bot/profiles/ds-bot/cordis.patch.yml" 2>/dev/null; then bad "S9c" "profile 里写着 key"; else ok "S9c" "profile 里没有 key"; fi
if PROBE tail 4000 | grep -q 'LiteLLM (local)'; then bad "S9d" "撤销后界面上还有 LiteLLM (local) 的字样（模型按钮）"; else ok "S9d" "撤销后界面上没有 LiteLLM (local) 的模型按钮"; fi
shot 05-after-uninstall.png

# S10 重新接入
close_app
if (cd "$REPO" && env -u DSH_LITELLM_API_KEY bash scripts/dsbot-provision/provision.sh "$H" --app-dir "$T/squashfs-root" --base-url "http://127.0.0.1:$PP/v1" --model "$MODEL" > "$T/sk-provision2.log" 2>&1); then ok "S10a" "重新接入 provision rc=0"; else bad "S10a" "重新接入失败：$(tail -n 2 "$T/sk-provision2.log" | tr '\n' ' ' | cut -c1-200)"; v_abort "重新接入失败"; fi
launch gui-s10
I="$(PROBE wait-idle 120000)"; CHIEF="$(PROBE state | jget chief)"; T2="$(PROBE state | jget turn)"
PROBE send "$CHIEF" "$MSG" >/dev/null
R="$(PROBE wait-reply "$T2" 60000)"
if [ "$R" != timeout ] && [ "$(echo "$R" | jget prev)" = PONG ]; then ok "S10b" "重新接入后 Chief 直接可用：$(echo "$R" | jget secs) 秒回 PONG（key 和它选过的模型都还在）"; else bad "S10b" "重新接入后 Chief 没回 PONG（$R）"; fi
shot 06-after-reprovision.png

# 收尾
close_app; proxy_stop
A=$(apps); E=$(engines); L=$(ls "$H/.ds-bot/bot/state.lock" 2>/dev/null | wc -l); PL=$(proxy_left)
if [ "$A" = 0 ] && [ "$E" = 0 ] && [ "$L" = 0 ] && [ "$PL" = 无 ]; then ok "收尾" "应用 0、引擎 0、转发已退出、state.lock 不在"; else bad "收尾" "没干净：应用 $A、引擎 $E、lock $L、转发 pid $PL"; fi
row "key 的去向：这次用的转发进程（已退出）、$T/sk-key（600，现在删）、DS-Bot 自己的 $H/.ds-bot/.credentials.yaml（隔离 home 里；0.4.7 是明文）"
rm -f "$T/sk-key"
v_done
