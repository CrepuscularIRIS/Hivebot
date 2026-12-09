#!/usr/bin/env bash
# 崩溃恢复判据（AC-5 的「引擎崩溃后能恢复」）：在图形界面里把干活干到一半的引擎用 SIGKILL 杀掉，
# 核对界面给了什么反馈、人要点什么、点完之后活和状态是不是都回来了。2026-12-08 手工实测后写成脚本。
# 用法：crash-recovery-check.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> <显示号，如 :96> <CDP 端口> <截图目录>
#   home 要已装仓库构建的插件，并且已有 Chief 和一个 worker Bot（fresh-boot.sh 跑完的 home-fresh 就是）。
#   不要指向真实的 ~/.dsh、~/.ds-bot：脚本把 HOME、DS_BOT_HOME 都指到这个 home，key 只进进程环境、不落文件。
# 判据（全部满足才是 PASS）：
#   C1 worker 接到活并开始干（这时结果文件还没出现）
#   C2 引擎被杀后 15 秒内，启动窗口出现「The local engine stopped … Try again」
#   C3 点 Try again 后 60 秒内引擎回来，出现两种恢复形态之一：被打断的委派出现在「暂停的委派」里等人决定；
#      或者没有要人决定的委派，worker 自己开了新一轮接着干（两种都实测过，取决于引擎死的那一刻有没有工具调用正在进行）
#   C4 暂停的形态：它不会自己续跑，20 秒后仍在暂停；自己续跑的形态：这一条不适用
#   C5 结果文件落盘：暂停的形态是点卡片上的 Continue 之后，自己续跑的形态不用点；180 秒内
#   C6 插件：绑在 Chief 当前会话段上、编排面 ready、Chief 权限 = profile 默认、没被装饰、内部预设没泄露
#   C7 health-check.sh（桌面模式）报就绪
#   C8 Chief 忙的时候 new-part 被拒（Wait for the current turn…），空下来后可用
#   收尾：应用退出后引擎 0、没有 state.lock
set -u
TRIAL="$1"; H="$2"; DISP="$3"; CDP="$4"; SHOTS="$5"
# 路径一律转成绝对路径：gui-up.sh 起应用前会 cd 进试验目录，相对路径的日志会写不进去（2026-12-08 第一次跑就栽在这里）。
for v in TRIAL H SHOTS; do case "${!v}" in /*) ;; *) printf -v "$v" "%s/%s" "$(pwd)" "${!v}" ;; esac; done
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="${HIVEBOT_REPO:-/home/lingxufeng/bot}"
source "$REPO/scripts/dsbot-provision/runtime.sh"
# 基线守卫（同 fresh-boot.sh）：只认 verified-versions.txt 的最后一个版本，第一行输出写明被测的 DS-Bot 版本。
BASE_V="$(grep -vE '^[[:space:]]*(#|$)' "$VERIFIED_FILE" 2>/dev/null | tail -n 1)"
APP_V="$(dsbot_version "$TRIAL/squashfs-root/resources/app")"
EXPECT_V="${DSBOT_EXPECT_BASE:-$BASE_V}"
echo "base: DS-Bot ${APP_V:-读不到}（基线 ${BASE_V:-读不到}；试验目录 $TRIAL）"
if [ -z "$APP_V" ] || [ "$APP_V" != "$EXPECT_V" ]; then
  echo "FAIL: 这份判据要跑在 DS-Bot ${EXPECT_V:-读不到} 上，试验目录里的是 ${APP_V:-读不到}（$TRIAL/squashfs-root）——换了版本的结论不作数。换回基线的解包目录，或用 DSBOT_EXPECT_BASE=<版本> 放行（结论只对该版本成立）。"
  exit 1
fi
[ "$EXPECT_V" = "$BASE_V" ] || echo "注意：这次判据跑在 DS-Bot $APP_V 上，不是基线 $BASE_V（DSBOT_EXPECT_BASE 放行）——结论只对这个版本成立。"
PROBE="timeout 120 node $HERE/crash-probe.mjs $CDP"
FAILS=0
DONE=0   # 判据跑完才置 1：中途被中止时 cleanup 不能按 FAILS=0 打出 PASS
row() { printf '%s\n' "$*"; }
ok()  { row "  $1 OK: $2"; }
bad() { row "  $1 FAIL: $2"; FAILS=$((FAILS + 1)); }
engines() { runtime_engine_pids_on "$H" | wc -l; }
jget() { python3 -c 'import json,sys; v=json.load(sys.stdin); print(eval(sys.argv[1]))' "$2" 2>/dev/null; }
shot() { # 截图用 X11 整屏：引擎死后团队窗口的 CDP 截图会挂住。没有 xwd/ffmpeg 就不截。
  if command -v xwd >/dev/null 2>&1 && command -v ffmpeg >/dev/null 2>&1; then
    DISPLAY="$DISP" xwd -root -silent -out "$SHOTS/$1.xwd" 2>/dev/null && ffmpeg -loglevel error -y -i "$SHOTS/$1.xwd" -frames:v 1 "$SHOTS/$1.png" 2>/dev/null
    rm -f "$SHOTS/$1.xwd"
  fi
}
cleanup() {
  timeout 20 node "$HERE/close-browser.mjs" "$CDP" >/dev/null 2>&1
  for _ in $(seq 1 20); do [ "$(pgrep -f '[s]quashfs-root/dsbot' | wc -l)" = 0 ] && break; sleep 1; done
  row "after-close: app=$(pgrep -f '[s]quashfs-root/dsbot' | wc -l) engines=$(engines) lock=$(ls "$H/.ds-bot/bot/state.lock" 2>/dev/null | wc -l)"
  if [ "$DONE" != 1 ]; then
    row "RESULT: ABORTED on DS-Bot $APP_V（试验目录 $TRIAL）——判据没有跑完，只到上面最后一行为止；这一行不能当通过"
    exit 2
  fi
  if [ "$FAILS" = 0 ]; then row "RESULT: PASS on DS-Bot $APP_V（repo $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)；试验目录 $TRIAL）"; else row "RESULT: FAIL ($FAILS) on DS-Bot $APP_V（试验目录 $TRIAL）"; exit 1; fi
}
mkdir -p "$SHOTS"
bash "$HERE/gui-up.sh" "$TRIAL" "$H" "$DISP" "$CDP" "$SHOTS/gui.log" >/dev/null 2>&1 || { row "C0 FAIL: 图形界面没起来（看 $SHOTS/gui.log）"; DONE=1; exit 1; }
trap cleanup EXIT
row "C0 gui up (cdp $CDP); dialogs: $($PROBE dismiss)"
R=$($PROBE ready 60000)
case "$R" in '{"chief"'*) ;; *) bad C0 "团队窗口里读不到 state: $R"; DONE=1; exit 1;; esac
CH=$(printf '%s' "$R" | jget - 'v["chief"]'); WK=$(printf '%s' "$R" | jget - 'v["worker"] or ""')
WT=$(printf '%s' "$R" | jget - 'v["workerTurn"][-1] if v["workerTurn"] else 0'); WN=$(printf '%s' "$R" | jget - 'v["workerName"]')   # 数组最后一个才是最新的 turn 号
[ -n "$WK" ] || { bad C0 "这个 home 里没有 worker Bot（先跑一遍 fresh-boot.sh）"; DONE=1; exit 1; }
row "chief=$CH worker=$WK（$WN，last turn $WT）"
# 派活前 worker 应当是空闲的：它正在干活、或有暂停等人决定的委派时，重启后的读数说明不了问题——换个干净 home。
for _ in $(seq 1 30); do B0=$($PROBE busy "$WK"); N0=$($PROBE paused-count); [ "$N0" = 0 ] && [ "$B0" = false ] && break; sleep 2; done   # 应用刚起来时 Chief 常在收拾上一轮留下的暂停委派：最多等 60 秒
if [ "$N0" != 0 ] || [ "$B0" != false ]; then bad C0 "worker 现在不是空闲的（侧栏在干活=$B0，暂停的委派 $N0 条）——这个 home 里它还有没做完的活，用 fresh-boot.sh 刚建好的 home 再跑"; DONE=1; exit 1; fi
WS="$H/.ds-bot/bot/workspace"; [ -d "$WS" ] || WS="$H/DS Bot"
TAG="crash-$(date +%s)"; FILE="$WS/$TAG.txt"
# C1：派一件慢活，等 worker 开始干
# 点名现有的 worker（名字是 Chief 起的，每个 home 不一样：见过 FileOps 和 TEAM_TOOLS），并写明不要新建或改名 Bot。
$PROBE send "$CH" "Delegate this to your existing worker Bot named $WN with your team tools - do not do it yourself, and do not create or rename any Bot: first run the shell command sleep 45, then create a file $TAG.txt containing the word done in the team workspace." >/dev/null
T=$($PROBE worker-turn "$WK" "$WT" 90000)
[ "$T" != timeout ] || { bad C1 "90 秒内 worker 没有开始新的 turn"; DONE=1; exit 1; }
ok C1 "worker 开始干活（turn $WT → $T）"
sleep 8   # 让它先把 sleep 跑起来（任务里的 sleep 45 还剩 30 多秒）
[ -e "$FILE" ] && { bad C1 "结果文件提前出现了，杀引擎时活已经干完"; DONE=1; exit 1; }
shot 01-working
# C2：杀引擎，看启动窗口
PIDS=$(runtime_engine_pids_on "$H"); [ -n "$PIDS" ] || { bad C2 "找不到这个 home 的引擎进程"; DONE=1; exit 1; }
for p in $PIDS; do kill -9 "$p"; done; KILL=$(date +%s)
row "kill: SIGKILL $PIDS at $(date -d @"$KILL" +%H:%M:%S)"
F=$($PROBE failure-page 15000)
case "$F" in '{"seen":true'*) ok C2 "引擎停掉 $(( $(date +%s) - KILL )) 秒后启动窗口出现失败页";; *) bad C2 "15 秒内没看到失败页: $F"; DONE=1; exit 1;; esac
shot 02-engine-stopped
# C3：点 Try again，60 秒内出现两种恢复形态之一
$PROBE retry >/dev/null
P=$($PROBE recover "$WK" "$T" 60000)
case "$P" in
  '{"form":"paused"'*)
    ok C3 "Try again 后引擎回来（引擎进程 $(engines) 个），委派被暂停、等人决定: $P"; FORM=paused
    CARD=$($PROBE card 30000)   # 状态里有暂停的委派，不等于界面上看得到：等卡片出现再截图（新规则：界面结论要核对同一时刻的界面）
    case "$CARD" in '{"button"'*) row "  界面（等了 $(printf '%s' "$CARD" | jget - 'v["secs"]') 秒）：团队窗口里出现带 Continue 的卡片：$(printf '%s' "$CARD" | jget - 'v["card"]' | cut -c1-140)"; sleep 5; shot 03-paused-delegation;;   # 卡片在团队窗口的 DOM 里时，屏幕上可能还是启动画面的淡出（约 1.2 秒）：等 5 秒再截
      *) bad C3 "状态里有暂停的委派，但 30 秒内界面上没看到带 Continue 的卡片：$CARD";; esac;;
  '{"form":"auto"'*)
    ok C3 "Try again 后引擎回来（引擎进程 $(engines) 个），worker 自己开了新一轮，没有要人决定的委派: $P"; FORM=auto; sleep 6; shot 03-auto-resumed;;
  *) bad C3 "60 秒内既没有暂停的委派，worker 也没自己接着干: $P"; DONE=1; exit 1;;
esac
# C4：被暂停的委派不会自己续跑（自己续跑的形态下这一条不适用）
if [ "$FORM" = paused ]; then
  sleep 20
  N=$($PROBE paused-count)
  if [ "$N" -ge 1 ] 2>/dev/null; then ok C4 "20 秒后仍在暂停（$N 条），等人决定"; else bad C4 "没点 Continue 它就自己续跑了（paused=$N）"; fi
  $PROBE continue >/dev/null; HOW="点 Continue 后"
else
  row "  C4 不适用：这次没有要人决定的委派（worker 自己续跑）"; HOW="Try again 后"
fi
CONT=$(date +%s)
# C5：结果落盘（暂停的形态要点 Continue；自己续跑的形态不用点）
for _ in $(seq 1 90); do [ -e "$FILE" ] && break; sleep 2; done
if [ -e "$FILE" ] && grep -qi done "$FILE"; then ok C5 "$HOW $(( $(date +%s) - CONT )) 秒结果文件落盘：$(tr -d '\n' < "$FILE" | cut -c1-20)"
else bad C5 "180 秒内结果文件没落盘（$FILE；此时暂停的委派 $($PROBE paused-count) 条）"; fi
BEFORE=$($PROBE chief | jget - 'v["preview"]')
for _ in $(seq 1 20); do sleep 2; now=$($PROBE chief | jget - 'v["preview"]'); [ "$now" != "$BEFORE" ] && break; done   # 等 Chief 向用户汇报（最多 40 秒）
shot 04-recovered
row "chief: $($PROBE chief)"
# C6：插件
O=$($PROBE orch); CS=$($PROBE chief | jget - 'v["sessionId"]')
printf '%s' "$O" | grep -q "\"masterId\":\"$CS\"" && ok C6 "插件绑在 Chief 当前会话段上" || bad C6 "插件的 masterId 不是 Chief 当前会话段: $O"
printf '%s' "$O" | grep -q '"runtime":"ready"' && ok C6 "编排面 ready" || bad C6 "编排面不 ready: $O"
printf '%s' "$O" | grep -q '"master":"workspace-write/ask/decorated=false"' && ok C6 "Chief 权限 = profile 默认、没被装饰" || bad C6 "Chief 权限读数不对: $O"
printf '%s' "$O" | grep -q '"leaked":\[\]' && ok C6 "内部预设没泄露" || bad C6 "内部预设泄露: $O"
# C7：健康检查（桌面模式：拿不到 token，只查到编排面）
HC=$(DSBOT_HOME="$H" DSBOT_TRIAL="$TRIAL" timeout 60 bash "$REPO/scripts/health-check.sh" 2>&1 | grep -v 'token=' | tail -n 1)
case "$HC" in *就绪*) ok C7 "health-check: $HC";; *) bad C7 "health-check: $HC";; esac
# C8：new-part
CS=$($PROBE chief | jget - 'v["sessionId"]')
B=$($PROBE newpart-busy "$CH" "$CS")
case "$B" in
  busy=*bot/refused*) ok C8 "Chief 忙时 new-part 被拒：$B";;   # 原文含 "code":"bot/refused"   # 原文含 "code":"bot/refused"；never-refused 不含这串
  never-refused) row "  C8 WARN: 15 秒内没等到 Chief 忙起来，没验到「忙时被拒」这一支（空闲可用见下一行）";;
  *) bad C8 "Chief 忙时 new-part 的返回不对：$B";;
esac
I=$($PROBE newpart-idle "$CH" 60000)
case "$I" in '{"ok":true'*) ok C8 "Chief 空下来后 new-part 可用：$I";; *) bad C8 "Chief 空下来后 new-part 还是不可用：$I";; esac
DONE=1
