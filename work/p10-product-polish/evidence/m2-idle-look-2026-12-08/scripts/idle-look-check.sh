#!/usr/bin/env bash
# 「Bot 等后台任务时界面上像不像卡住」判据（PLAN 附录 B 的 M3 待复核项）：
# worker 在跑一件慢活（先 sleep 再写文件）时，状态接口 /api/bot state 的 activity 报空闲（第 10 轮顺带发现）。
# 核对这时界面上到底显示什么——用户会不会以为卡住了。
# 用法：idle-look-check.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> <显示号，如 :96> <CDP 端口> <截图目录>
#   home 要已装仓库构建的插件，并且已有 Chief 和一个 worker Bot（fresh-boot.sh 跑完的 home-fresh 就是）。
#   不要指向真实的 ~/.dsh、~/.ds-bot：脚本把 HOME、DS_BOT_HOME 都指到这个 home，key 只进进程环境、不落文件。
# 判据：
#   L1 worker 接到慢活并开始干（新 turn），结果文件还没出现
#   L2 worker 的慢活进行中（结果文件还没出现）读到界面；状态接口的 activity 那时报什么如实记录，不当前提
#   L3 这时侧栏里 worker 那一行、或它的会话页上有可见的「正在干活」指示
#   L4 这时 Chief 的侧栏和会话页显示什么（观察项：它把活派出去了，自己这一轮已结束）
#   L5 活干完：结果文件落盘；侧栏的「On it…」消失；worker 会话页回到空闲的样子
#   收尾：应用退出后引擎 0、没有 state.lock；启动器替这份判据起的 Xvfb 已清，显示号上原来就有的不动（第 32 轮，K-058）
# 退出码：0 = 全过；1 = 有判据不过（含图形界面没起来、worker 不空闲）；2 = 判据没跑完（最后一行 RESULT: ABORTED）。
set -u
TRIAL="$1"; H="$2"; DISP="$3"; CDP="$4"; SHOTS="$5"
for v in TRIAL H SHOTS; do case "${!v}" in /*) ;; *) printf -v "$v" "%s/%s" "$(pwd)" "${!v}" ;; esac; done
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"   # 默认是这份脚本所在的仓库（以前写死开发机的主工作区，跑别的检出时会悄悄用错）
source "$REPO/scripts/dsbot-provision/runtime.sh"
. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || { echo "idle-look-check.sh：取不到 $REPO/scripts/lib/xvfb.sh，或者里面没有 xvfb_reap_pidfile 函数（文件是空的，或者不是这一份），什么都没起（退出码 2）。" >&2; exit 2; }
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
row() { printf "%s\n" "$*"; }
ok()  { row "  $1 OK: $2"; }
bad() { row "  $1 FAIL: $2"; FAILS=$((FAILS + 1)); }
engines() { runtime_engine_pids_on "$H" | wc -l; }
app_count() { pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null | wc -l; }   # 看命令行开头；命令里带着这几个字的别的进程不算（第 29 轮返修）
jget() { python3 -c 'import json,sys; v=json.load(sys.stdin); print(eval(sys.argv[1]))' "$2" 2>/dev/null; }
hc() { date -d @$(( $1 / 1000 )) +%H:%M:%S; }
jf() { printf '%s' "$J" | jget - "$1"; }
shot() { DISPLAY="$DISP" xwd -root -silent -out "$SHOTS/$1.xwd" 2>/dev/null && ffmpeg -loglevel error -y -i "$SHOTS/$1.xwd" -frames:v 1 "$SHOTS/$1.png" 2>/dev/null; rm -f "$SHOTS/$1.xwd"; }
cleanup() {
  timeout 20 node "$HERE/close-browser.mjs" "$CDP" >/dev/null 2>&1
  for _ in $(seq 1 20); do [ "$(app_count)" = 0 ] && break; sleep 1; done
  xvfb_reap_pidfile "$SHOTS/xvfb.pid" "$DISP" "$REPO"   # 启动器起了 Xvfb 才会往里写进程号（K-058）
  row "after-close: app=$(app_count) engines=$(engines) lock=$(ls "$H/.ds-bot/bot/state.lock" 2>/dev/null | wc -l)"
  if [ "$DONE" != 1 ]; then
    row "RESULT: ABORTED on DS-Bot $APP_V（试验目录 $TRIAL）——判据没有跑完，只到上面最后一行为止；这一行不能当通过"
    exit 2
  fi
  if [ "$FAILS" = 0 ]; then row "RESULT: PASS on DS-Bot $APP_V（repo $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)；试验目录 $TRIAL）"; else row "RESULT: FAIL ($FAILS) on DS-Bot $APP_V（试验目录 $TRIAL）"; exit 1; fi
}
mkdir -p "$SHOTS"
trap cleanup EXIT   # 先挂收尾再起界面：起不来时也要关应用、清 Xvfb
rm -f "$SHOTS/xvfb.pid"   # 上一次跑剩下的进程号先删掉
XVFB_PIDFILE="$SHOTS/xvfb.pid" bash "$HERE/gui-up.sh" "$TRIAL" "$H" "$DISP" "$CDP" "$SHOTS/gui.log" > "$SHOTS/gui-up.out" 2>&1 || { row "L0 FAIL: 图形界面没起来：$(tail -n 8 "$SHOTS/gui-up.out" | tr '\n' ' ' | cut -c1-400)"; exit 1; }
row "L0 gui up (cdp $CDP); dialogs: $($PROBE dismiss)"
R=$($PROBE ready 60000)
case "$R" in '{"chief"'*) ;; *) bad L0 "团队窗口里读不到 state: $R"; DONE=1; exit 1;; esac
CH=$(printf '%s' "$R" | jget - 'v["chief"]'); WK=$(printf '%s' "$R" | jget - 'v["worker"] or ""')
WT=$(printf '%s' "$R" | jget - 'v["workerTurn"][-1] if v["workerTurn"] else 0'); WN=$(printf '%s' "$R" | jget - 'v["workerName"]')
[ -n "$WK" ] || { bad L0 "这个 home 里没有 worker Bot（先跑一遍 fresh-boot.sh）"; DONE=1; exit 1; }
row "chief=$CH worker=$WK（$WN，last turn $WT）"
# 「在干活」不看侧栏第二行的字（有待回答的提问时那一行一直显示提问，还带会走的计时；没提问时又会在「On it…」和具体状态之间切换），
# 而是看 ds-bot 自己的标记：侧栏按钮 aria-label 里的「Working」、状态行里以「…」结尾的那一行（探针 idle-look 命令里有说明，出处 client.js 的 BotRow）。
B0=""; for _ in $(seq 1 30); do B0=$($PROBE busy "$WK"); N0=$($PROBE paused-count); [ "$N0" = 0 ] && [ "$B0" = false ] && break; sleep 2; done   # 应用刚起来时 Chief 常在收拾上一轮留下的暂停委派：最多等 60 秒
if [ "$N0" != 0 ] || [ "$B0" != false ]; then bad L0 "worker 现在不是空闲的（侧栏在干活=$B0，暂停的委派 $N0 条）——这个 home 里它还有没做完的活。先让它把上一轮收完（work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/settle-home.sh），或者换一个 worker 空闲的 home 再跑"; DONE=1; exit 1; fi
row "  派活前侧栏：$($PROBE idle-look "$WK" "$CH" 0 | jget - '" | ".join(str(v["worker"]) + " " + v[x] for x in ("workerLine", "chiefLine"))')"
WS="$H/.ds-bot/bot/workspace"; [ -d "$WS" ] || WS="$H/DS Bot"
TAG="idle-look-$(date +%s)"; FILE="$WS/$TAG.txt"
# L1、L2：派慢活，然后立刻启动探针第 1 段（它只看界面：等侧栏里 worker 被标成在干活，再等 10 秒，切到 worker 的会话页读界面后返回）。
# 点名现有的 worker，写明不要新建或改名 Bot（否则 Chief 会花 85 秒去建）。
$PROBE send "$CH" "Delegate this to your existing worker Bot named $WN with your team tools - do not do it yourself, and do not create or rename any Bot: first run the shell command sleep 40, then create a file $TAG.txt containing the word done in the team workspace." >/dev/null
T0=$(date +%s)
J=$($PROBE idle-look "$WK" "$CH" 1 30000 10000)
hc() { date -d @$(( $1 / 1000 )) +%H:%M:%S; }
jf() { printf '%s' "$J" | jget - "$1"; }
case "$J" in *'"done":true'*) ;; *) bad L1 "30 秒内侧栏里 worker 没有被标成在干活，或探针出错（用时 $(( $(date +%s) - T0 )) 秒）：$(printf '%s' "$J" | cut -c1-400)"; shot 01-no-window; DONE=1; exit 1;; esac
ok L1 "$(hc "$(jf 'v["tOn"]')") 侧栏里 worker 被标成在干活；这一行写着：$(jf 'v["workerLine"]' | tr -d '[]"' | cut -c1-120)"
AT=$(jf 'v["at"]')          # 探针等完、开始读页面的那一刻（epoch 毫秒）
# 读页面时活必须还没干完：结果文件不存在，或它的 mtime 晚于读页面的时刻
if [ -e "$FILE" ] && [ "$(stat -c %Y "$FILE")" -lt $((AT / 1000)) ]; then bad L2 "读页面时（$(hc "$AT")）结果文件已经存在（mtime $(date -r "$FILE" +%H:%M:%S)）——没读到等待中的界面"; DONE=1; exit 1; fi
ok L2 "$(hc "$AT") 读页面，这时结果文件还没出现"
row "  等待中途读一次 state：用时 $(jf 'v["stateMid"]["ms"]') 毫秒；activity worker/Chief = $(jf 'v["stateMid"]["actW"]')/$(jf 'v["stateMid"]["actC"]')"
row "  worker 页（$(hc "$(jf 'v["workerAt"]')")，侧栏 $(jf 'v["workerLine"]' | tr -d '[]"' | cut -c1-70)）: $(jf 'json.dumps(v["worker"], ensure_ascii=False)')"
# 判据 L3：worker 等后台任务时，侧栏那一行或它的会话页上要有「在干活」的可见指示
SIDEHOW="侧栏标着在干活，这一行写着：$(jf 'v["workerLine"]' | tr -d '[]"' | cut -c1-90)"
case "$(jf 'json.dumps(v["worker"], ensure_ascii=False)')" in *'"stop": ["'*|*'"label": "'*) PAGEHOW="会话页有 stop 按钮或带计时的工作状态行";; *) PAGEHOW="会话页没有 stop 按钮、也没有 Working 类字样";; esac
if printf '%s' "$J" | grep -q '"done":true'; then ok L3 "worker 在等后台任务：$SIDEHOW；$PAGEHOW"; else bad L3 "worker 在等后台任务，但侧栏和会话页都没有「在干活」的指示"; fi
shot 02-worker-page   # 探针把页面停在了 worker 的会话页
TS=$(date +%s)
# 判据 L4（观察）：Chief 把活派出去了、自己这一轮已结束，看它的侧栏和会话页此时显示什么
CV=$($PROBE uistate "$CH" "Chief")
row "  chief  页（$(date +%H:%M:%S)）: $CV"
case "$CV" in *'"busy":true'*) CHIEFHOW="会话页有 stop 按钮或 Working 类字样";; *) CHIEFHOW="会话页是空闲的样子（没有 stop 按钮、没有 Working 类字样）";; esac
row "  L4 观察: Chief 侧栏 $(jf 'v["chiefLine"]' | tr -d '[]"' | cut -c1-60)；$CHIEFHOW"
shot 03-chief-page
# 截图时活应该也还没干完（不作为判据，只记录）
row "  $(date +%H:%M:%S) 截完两张图；结果文件$([ -e "$FILE" ] && echo "已存在（mtime $(date -r "$FILE" +%H:%M:%S)）" || echo "还没出现")"
# 探针第 2 段：每 0.3 秒看一次侧栏，直到 worker 不再被标成在干活
J2=$($PROBE idle-look "$WK" "$CH" 2 30000 10000 90000)
j2() { printf '%s' "$J2" | jget - "$1"; }
case "$J2" in *'"done":true'*) ;; *) row "  （第 2 段没等到侧栏变闲：$(printf '%s' "$J2" | cut -c1-200)）";; esac
row "  侧栏在干活标记的时间序列（相对第 2 段起点秒 = worker ‖ Chief）: $(j2 '" | ".join(str(x[0] // 1000) + "s " + x[1] for x in v["series"])')"
row "  worker 不再被标成在干活于 $(j2 'v["tOff"] and __import__("datetime").datetime.fromtimestamp(v["tOff"]/1000).strftime("%H:%M:%S") or "（没等到）"')；最后一次读 state：用时 $(j2 'v["state"]["ms"]') 毫秒，activity worker/Chief = $(j2 'v["state"]["actW"]')/$(j2 'v["state"]["actC"]')；页面求值延迟最大 $(j2 'v["lat"]["max"]') 毫秒；干完后侧栏：$(j2 'v["workerLine"]')"
# L5：活干完——结果文件落盘；侧栏里 worker 不再标着在干活，worker 会话页回到空闲的样子
for _ in $(seq 1 60); do [ -e "$FILE" ] && break; sleep 2; done
if [ -e "$FILE" ] && grep -qi done "$FILE"; then ok L5 "结果文件落盘（$(date -r "$FILE" +%H:%M:%S)）：$(tr -d '\n' < "$FILE" | cut -c1-20)"; else bad L5 "120 秒内结果文件没落盘（$FILE）"; fi
WNOW=""; for _ in $(seq 1 30); do WNOW=$($PROBE busy "$WK"); [ "$WNOW" = false ] && break; sleep 2; done
N=$($PROBE navdump)
case "$WNOW" in false) ok L5 "活干完后侧栏里 worker 不再标着在干活：$($PROBE idle-look "$WK" "$CH" 0 | jget - 'v["workerLine"]')";; *) bad L5 "活干完后侧栏里 worker 仍标着在干活（busy=$WNOW）";; esac
V=$($PROBE uistate "$WK" "$WN")
case "$V" in *'"busy":true'*) bad L5 "活干完了 worker 会话页仍有在干活的指示: $V";; *) ok L5 "活干完后 worker 会话页回到空闲";; esac
shot 04-idle-after
row "chief: $($PROBE chief)"
DONE=1
if [ "$FAILS" = 0 ]; then exit 0; else exit 1; fi
