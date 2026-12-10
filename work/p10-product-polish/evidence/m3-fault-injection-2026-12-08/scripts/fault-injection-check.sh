#!/usr/bin/env bash
# 第 26 轮（2026-12-09）起这份判据由仓库的 scripts/fault-injection.sh 接替（接到判定库上：前提不成立时不假通过，空的隔离 home 也能跑）。
# 这里留作当时实走用的原样脚本；探针 fault-probe.mjs、转发 gateway-proxy.mjs 仍由新脚本使用。
# fault-injection-check.sh —— 三种模型故障（网关停、key 错、断网）在 DS-Bot 图形界面上的反馈与恢复（AC-5）。
# 用法：fault-injection-check.sh <试验目录> <隔离 home> <显示号> <CDP 端口> <代理端口> <截图目录>
#   同一个 home 上一次只能跑这一份判据（别的判据同时在上面起界面，两边都会等不到团队窗口页）；显示号、CDP 端口、代理端口不要和别的判据撞。
#   试验目录里有 squashfs-root（DS-Bot 0.4.7 解包）。
#   隔离 home 已经装好插件，安装时 --base-url 指向 http://127.0.0.1:<代理端口>/v1，Chief 已选模型
#   （做法：先跑 scripts/fresh-boot.sh 建出 home，再用这个地址重跑一次 scripts/dsbot-provision/provision.sh）。
#   环境变量：F3=1 加做「断网」（约 7 分钟）；GATEWAY（默认 127.0.0.1:4001）；
#             DSBOT_KEYFILE（默认 <仓库>/app/ui/.env）：本脚本读出其中的 LITELLM_MASTER_KEY，经环境变量 DSH_LITELLM_API_KEY 交给 gui-up.sh
#             （它优先用环境变量；文件里读不到，比如这份检出里没有 app/ui/.env，就沿用调用方环境里的 key）。
# 做法：真正的网关不动。本脚本在 <代理端口> 上起一个可开关的转发（gateway-proxy.mjs，只用 node）到 GATEWAY——
#   「网关停」= 关掉监听并断开已有连接（新连接被拒）；「断网」= 接受连接但永不应答（相当于数据包被丢弃）。
# 判据：
#   G0 对照：一切正常时 Chief 回 PONG（不通过就停，后面的读数没有意义）。
#   F1 网关停：停转发后发一句话，60 秒内界面出现「Could not reach the model service.」，Chief 停下来、没有回答，卡片上有 Retry；
#             恢复转发后点 Retry，60 秒内回 PONG（不用重启）。
#   F2 key 错：带错误的 key 重启，发一句话，30 秒内出现「refused this request」卡片；换回正确的 key 重启后点 Retry，60 秒内回 PONG。
#   F3 断网（可选）：换成不应答，发一句话，量到「Retried (1/5)」的秒数（上游默认每等 5 分钟判一次超时）；
#             路由恢复后不点任何东西，2 分钟内自动回 PONG。
# 前置：curl、Xvfb、xwd、ffmpeg（截图）、PATH 上的 node 22 以上。
# 同一个 home 可以反复跑：界面文字按「出现次数比发消息前多」来认新反馈，旧卡片不会被当成新的。
#   收尾：应用和转发都退干净，state.lock 不在；启动器替这份判据起的 Xvfb 已清，显示号上原来就有的不动（第 32 轮，K-058）。中途被打断（Ctrl-C、kill、终端关掉）也一样，退出码 143（第 32 轮只读审查 A2）；启动器还没返回时被打断也算。收尾只认这个 home 的应用（进程环境里 DS_BOT_HOME 指向它）和自己记下的转发，别人的不碰（第 32 轮整改复查 N1）；只给脚本自己发信号时要等启动器自己返回才收尾。
# 最后一行 RESULT: PASS 或 FAIL (n)，退出码同；图形界面没起来时最后一行是 RESULT: ABORTED、退出码 4；开头的拒绝（已经有 DS-Bot 在跑等）退出码 1。key 只进应用进程的环境；本脚本的输出里没有 key，也没有带 token 的地址。
set -u
T="$(cd "$1" && pwd)" || exit 2
[ -d "$2" ] || { echo "用法: fault-injection-check.sh <试验目录> <隔离 home> <显示号> <CDP 端口> <代理端口> <截图目录>——隔离 home 目录不存在：$2" >&2; exit 2; }   # 以前目录不存在时带着空的 H 照样往下跑
H="$(cd "$2" && pwd)"; DISP="$3"; CDP="$4"; PP="$5"
mkdir -p "$6"; SHOTS="$(cd "$6" && pwd)"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../.." && pwd)"
. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || { echo "fault-injection-check.sh：取不到 $REPO/scripts/lib/xvfb.sh，或者里面没有 xvfb_reap_pidfile 函数（文件是空的，或者不是这一份），什么都没起（退出码 2）" >&2; exit 2; }
XVF="$T/fi-xvfb.pid"; rm -f "$XVF"   # 启动器第一次起 Xvfb 时往里写进程号（之后几次见到显示号上有了就不再起）；上一次跑剩下的先删掉
trap on_exit EXIT   # 从一开始就挂：只收自己起的应用（my_pids）和自己记下的转发，再清 Xvfb——开头拒绝「已经有一个 DS-Bot 在跑」时别人的应用不会碰（on_exit 在下面定义）
trap 'exit 143' INT TERM HUP   # 被打断也走 on_exit：应用是 setsid 起的、收不到这些信号，不在这里关就留下来了（第 32 轮只读审查 A2）
GATEWAY="$(printenv GATEWAY || echo 127.0.0.1:4001)"
F3ON="$(printenv F3 || echo 0)"
MSG='Reply with exactly the word PONG and nothing else. Do not use any tools.'
PASS=0; FAIL=0
say() { printf '%s %s\n' "$(date +%H:%M:%S)" "$*"; }
ok() { PASS=$((PASS+1)); say "OK   $*"; }
bad() { FAIL=$((FAIL+1)); say "FAIL $*"; }
# 探针自带超时；外层这个 timeout 只是兜底——等类的命令要等好几分钟（断网 330 秒），不能用 60 秒把它掐掉（第 9 轮踩到）。
PROBE() { local to=60; case "$1" in wait-*) to=420 ;; esac; timeout "$to" node "$HERE/fault-probe.mjs" "$CDP" "$@" 2>/dev/null; }
jget() { python3 -c 'import sys,json
try:
    print(json.load(sys.stdin)[sys.argv[1]])
except Exception:
    print("-")' "$1"; }
# 这个 home 上的应用和引擎：进程环境里 DS_BOT_HOME 或 DSH_HOME 指向它的那些（别的一律不碰）——和启动器、安顿脚本同一个口径（第 32 轮整改复查 N1）
my_pids() {
  local p
  for p in $(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null) $(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' 2>/dev/null); do
    tr '\0' '\n' < "/proc/$p/environ" 2>/dev/null | grep -qxF -e "DS_BOT_HOME=$H/.ds-bot" -e "DSH_HOME=$H/.ds-bot" && printf '%s ' "$p"
  done
}

app_count() { pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null | wc -l; }   # 看命令行开头；命令里带着这几个字的别的进程不算（第 29 轮返修）
shot() { DISPLAY="$DISP" xwd -root -silent -out "$T/fi-x.xwd" 2>/dev/null && ffmpeg -loglevel error -y -i "$T/fi-x.xwd" -frames:v 1 "$SHOTS/$1"; rm -f "$T/fi-x.xwd"; }
# 后台进程单独成一条简单命令再取 $!：和 cd 写成 && 列表时会多 fork 一层，记下的 pid 立刻就退出了（第 9 轮踩到）。
# 转发是一个 node 进程，状态写在控制文件里（up / down / hole / quit）；它自己退出，不用杀。日志在 <试验目录>/fi-proxy.log。
CTL="$T/fi-proxy.ctl"
proxy_start() { echo up > "$CTL"; setsid nohup node "$HERE/gateway-proxy.mjs" "$PP" "$GATEWAY" "$CTL" > "$T/fi-proxy.log" 2>&1 & echo $! > "$T/fi-proxy.pid"; sleep 1; }
proxy_mode() { echo "$1" > "$CTL"; sleep 1; }
proxy_stop() { if [ -f "$T/fi-proxy.pid" ]; then echo quit > "$CTL"; for _ in $(seq 1 20); do kill -0 "$(cat "$T/fi-proxy.pid")" 2>/dev/null || break; sleep 0.5; done; fi; rm -f "$T/fi-proxy.pid"; sleep 0.5; }
proxy_code() { curl -s -o /dev/null -w '%{http_code}' --max-time 4 "http://127.0.0.1:$PP/v1/models"; }
proxy_left() { cat "$T/fi-proxy.pid" 2>/dev/null || echo 无; }
launch() { # $1 = 取 key 的文件；$2 = 日志名
  # key 经环境变量交给 gui-up.sh（它优先用环境变量）：F2 要的就是换成一个错的 key。只改 DSBOT_KEYFILE 会被环境里已有的 key 盖住（第 29 轮返修）。
  # 文件里读不到（比如这份检出里没有 app/ui/.env）就沿用调用方环境里的 key。
  local k; k="$(sed -n 's/^LITELLM_MASTER_KEY[ ]*=\(.*\)$/\1/p' "$1" 2>/dev/null | head -n 1 | tr -d "\"' \t")"
  (cd "$REPO" && XVFB_PIDFILE="$XVF" DSH_LITELLM_API_KEY="${k:-${DSH_LITELLM_API_KEY:-}}" DSBOT_KEYFILE="$1" bash "$HERE/gui-up.sh" "$T" "$H" "$DISP" "$CDP" "$T/$2.log" > "$T/$2.out" 2>&1) || { printf 'FAIL: 图形界面没起来（退出码 %s）：%s\n' "$?" "$(tail -n 6 "$T/$2.out" | tr '\n' ' ' | cut -c1-300)" >&2; proxy_stop; echo "RESULT: ABORTED（图形界面没起来，见上一行；后面的步骤没有跑）"; exit 4; }   # 起不来也要把转发关掉（第 29 轮返修：以前这里直接退出，转发留在端口上）
  PROBE dismiss >/dev/null
}
close_app() {   # 先走探针（经团队窗口页发 Browser.close）。那一页还没有时探针报 no page、什么都关不掉——启动器还在等团队窗口页时被打断就是这样：
                # 自己起的应用还在，就改走浏览器级的 close-browser.mjs（界面核对那份收尾用的就是它）
  PROBE close >/dev/null 2>&1
  [ -z "$(my_pids)" ] || node "$REPO/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/close-browser.mjs" "$CDP" >/dev/null 2>&1
  for _ in $(seq 1 20); do [ -z "$(my_pids)" ] && break; sleep 1; done; }
on_exit() {   # 哪条路退出都走这里（挂上 trap 之后，启动器还没返回时被打断也算）。自己起的应用还在、或者自己记下的转发还在，就先收掉，再清 Xvfb；
  # 正常收尾（close_app; proxy_stop）之后两样都没了，这里就只清 Xvfb
  if [ -n "$(my_pids)" ] || [ -f "$T/fi-proxy.pid" ]; then close_app; proxy_stop; fi
  xvfb_reap_pidfile "$XVF" "$DISP" "$REPO"
}
turn_of() { PROBE state | jget turn; }
reply_is_pong() { [ "$1" != timeout ] && [ "$(echo "$1" | jget prev)" = PONG ]; }
say "base: DS-Bot $(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["version"])' "$T/squashfs-root/resources/app/package.json"), home=$H, gateway=$GATEWAY via 127.0.0.1:$PP"
if [ "$(app_count)" != 0 ]; then say "FAIL 已经有一个 DS-Bot 在跑，先退出它"; echo "RESULT: FAIL (1)"; exit 1; fi
GOOD="$(printenv DSBOT_KEYFILE || echo "$REPO/app/ui/.env")"
# G0 对照
proxy_start
[ "$(proxy_code)" != 000 ] || { bad "G0 代理端口 $PP 不通"; echo "RESULT: FAIL (1)"; proxy_stop; exit 1; }
launch "$GOOD" gui-g0
# fresh-boot 刚跑完的 home 上，Chief 往往还在答上一句（A7 留下的），这时发的话会排队。先等它空下来。
# 只等 Chief 不够（第 32 轮实测，K-060）：worker 可能还在收上一份活，Chief 刚空下来、它的回报就到了，Chief 紧接着再开一轮；
# 探针每秒读一次、引擎忙时读得更慢，会把那一轮当成对对照消息的回答。所以要等整个 home 安静（wait-quiet）。
I=$(PROBE wait-quiet 240000)
# 探针的输出有两种：一开始就安静是「quiet <秒>」；先忙后静是「busy(谁:状态,…)->quiet <秒>」。两种都是安静了——第 29 轮验收时
# fresh-boot 刚建好的 home 上 Chief 正在收尾，输出是后一种，旧写法只认前一种，把通过判成了不过。
case "$I" in quiet*|*'->quiet '*) ok "G0 空下来了：Chief 和别的 Bot 都没有在进行的一轮（$I）" ;; *) bad "G0 240 秒内没有空下来（$I）" ;; esac
CHIEF=$(PROBE state | jget chief); T0=$(turn_of)
PROBE send "$CHIEF" "$MSG" >/dev/null
R=$(PROBE wait-reply "$T0" 60000)
if reply_is_pong "$R"; then ok "G0 对照：正常时 Chief 回 PONG（$(echo "$R" | jget secs) 秒）"
else bad "G0 对照没通过（$R），后面的读数没有意义，停在这里"; shot 00-control-failed.png; close_app; proxy_stop; echo "RESULT: FAIL ($FAIL)"; exit 1; fi
# F1 网关停
proxy_mode down
code=$(proxy_code)
if [ "$code" = 000 ]; then ok "F1a 网关停：代理端口连接被拒（已有的长连接也断了）"; else bad "F1a 转发没停掉（http $code）"; fi
T1=$(turn_of); N1=$(PROBE count-text 'Could not reach the model service')
PROBE send "$CHIEF" "$MSG" >/dev/null
W=$(PROBE wait-text-count 'Could not reach the model service' "$N1" 60000)
case "$W" in found*) ok "F1b 界面出现「Could not reach the model service.」：$W" ;; *) bad "F1b 60 秒内没有出现新的「Could not reach the model service.」（$W）" ;; esac
PROBE wait-idle 90000 >/dev/null
S=$(PROBE state)
if [ "$(echo "$S" | jget act)" = "-" ] && [ "$(echo "$S" | jget turn)" -gt "$T1" ] && [ "$(echo "$S" | jget prev)" != PONG ]; then ok "F1c Chief 停下来等用户，没有假装回答"; else bad "F1c Chief 的状态不对：$S"; fi
if PROBE tail 1500 | grep -q 'Retry'; then ok "F1d 卡片上有 Retry 和 Technical details"; else bad "F1d 卡片上没有 Retry"; fi
shot 01-gateway-down.png
proxy_mode up
[ "$(proxy_code)" != 000 ] || bad "F1e 转发没恢复"
PROBE click-last Retry >/dev/null
R=$(PROBE wait-reply "$T1" 60000)
if reply_is_pong "$R"; then ok "F1f 恢复转发后点 Retry：$(echo "$R" | jget secs) 秒回 PONG，不用重启"; else bad "F1f 点 Retry 后 60 秒内没有回 PONG（$R）"; fi
shot 02-gateway-back-retry.png
# F2 key 错
printf '%s=%s\n' LITELLM_MASTER_KEY sk-wrong-key-for-fault-injection > "$T/fi-bad.env"
close_app
launch "$T/fi-bad.env" gui-f2
CHIEF=$(PROBE state | jget chief); T2=$(turn_of)
N2=$(PROBE count-text 'refused this request')
PROBE send "$CHIEF" "$MSG" >/dev/null
W=$(PROBE wait-text-count 'refused this request' "$N2" 30000)
case "$W" in found*) ok "F2a 带错误的 key：$W 出现新的「…refused this request」卡片" ;; *) bad "F2a 30 秒内没有出现新的「refused this request」（$W）" ;; esac
# 界面文字里侧栏在最后，错误卡片在它前面：取末尾 1500 字里最后一个像 key 问题的行。
LINE=$(PROBE tail 1500 | grep -iE 'No connected db\.|http 40[13]|Authentication|Invalid (token|api)|unauthorized' | tail -n 1 | cut -c1-120)
if [ -n "$LINE" ]; then ok "F2b 卡片文字：「$LINE」（网关对错误 key 的原话）"; else bad "F2b 卡片文字里认不出是 key 的问题（Technical details 里应有 401 或 No connected db.）"; fi
shot 03-wrong-key.png
close_app
launch "$GOOD" gui-f2b
PROBE click-last Retry >/dev/null
R=$(PROBE wait-reply "$T2" 60000)
if reply_is_pong "$R"; then ok "F2c 换回正确的 key 重启后点 Retry：$(echo "$R" | jget secs) 秒回 PONG"; else bad "F2c 换回正确的 key 后 60 秒内没有回 PONG（$R）"; fi
# F3 断网（可选）
if [ "$F3ON" = 1 ]; then
  close_app; proxy_mode hole
  launch "$GOOD" gui-f3
  CHIEF=$(PROBE state | jget chief); T3=$(turn_of)
  N3=$(PROBE count-text 'Retried (1/5)')
  PROBE send "$CHIEF" "$MSG" >/dev/null
  W=$(PROBE wait-text-count 'Retried (1/5)' "$N3" 330000)
  case "$W" in found*) ok "F3a 断网：$W 才出现第一行重试提示（上游每等 5 分钟判一次超时，最多重试 5 次）" ;; *) bad "F3a 330 秒内没有出现新的重试提示（$W）" ;; esac
  shot 04-offline.png
  proxy_mode up
  R=$(PROBE wait-reply "$T3" 120000)
  if reply_is_pong "$R"; then ok "F3b 路由恢复后不点任何东西：$(echo "$R" | jget secs) 秒自动回 PONG"; else bad "F3b 路由恢复后 2 分钟内没有自动回 PONG（$R）"; fi
fi
# 收尾
close_app; proxy_stop
A=$(app_count); L=$(ls "$H/.ds-bot/bot/state.lock" 2>/dev/null | wc -l); PL=$(proxy_left)
if [ "$A" = 0 ] && [ "$L" = 0 ] && [ "$PL" = 无 ]; then ok "收尾：应用 0、转发已退出、state.lock 不在"; else bad "收尾没干净：应用 $A、lock $L、转发 pid $PL"; fi
if [ "$FAIL" = 0 ]; then echo "RESULT: PASS（$PASS 项通过）"; else echo "RESULT: FAIL（$FAIL 项失败，$PASS 项通过）"; fi
[ "$FAIL" = 0 ]