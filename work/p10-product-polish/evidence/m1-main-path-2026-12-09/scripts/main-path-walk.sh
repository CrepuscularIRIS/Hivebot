#!/usr/bin/env bash
# main-path-walk.sh —— AC-1 主路径段的判据：照文档在图形界面里走「建成员 → 建群 → 提及 Chief 派活 → 拿到结果」，带判据和计时。
# 照的是 work/p10-product-polish/classroom/START-HERE.md 第 2 节写的四件事（PR #29，提交 f8f503b6）：
#   新建成员 Recorder-A、职责「记录验收结果」；建一个含 Chief 和它的群；在群里用成员选择器提及 Chief，发演示数据 A；
#   到团队工作区核对文件、群内回报人和文件名。界面上具体怎么点按 DS-Bot 0.4.7 实际的样子（见本目录 README「界面怎么走」）。
# 前提：这个 home 已经照安装教程走完第 1 到 5 步（ac1-walk.sh 走完的就是这样的 home：已接入、给 Chief 选过模型、出过开场）。
# 用法：DSH_LITELLM_API_KEY=… bash main-path-walk.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> <显示号> <CDP 端口> <输出目录>
#   可选：BOT（成员名，默认 Recorder-A）  DUTY（职责，默认「记录验收结果」）  MARKER（结果文件名，默认 classroom-A.txt）
#         EXPECT（文件内容，默认 HIVEBOT-A-OK）  HIVEBOT_REPO  NODE  FFMPEG  DSBOT_EXPECT_BASE（换基线时放行）
# key 只进应用进程的环境，不落文件、不打印。
# 结论行与退出码由 scripts/lib/verdict.sh 出（第 21 轮起）：0 通过；1 有判据不过或必需的检查没结论；2 用法不对；3 没 key；4 没跑完。
# 最后一行 RESULT: PASS|FAIL (n)|INCOMPLETE|ABORTED|REFUSED on DS-Bot <版本>（repo <短 sha>；试验目录 …；home …），前一行 TIMES。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"
# 参数在 verdict_init 之后才读：参数个数不对时要说「用法」，不能是 unbound variable
BOT="${BOT:-Recorder-A}"; DUTY="${DUTY:-记录验收结果}"; MARKER="${MARKER:-classroom-A.txt}"; EXPECT="${EXPECT:-HIVEBOT-A-OK}"
FFMPEG="${FFMPEG:-ffmpeg}"
XVFB_MINE=0; APP_UP=0
T0="$(date +%s.%N)"
now() { date +%s.%N; }
since() { echo "$(now) - $1" | bc -l | cut -c1-5; }
mark() { printf '[%s T+%ss] %s\n' "$(date +%H:%M:%S)" "$(since "$T0")" "$*"; }
ok()   { v_ok - "$*"; }
note() { v_note "$*"; }
bad()  { v_fail - "$*"; }
hands() { "$NODE" "$HERE/mp-hands.mjs" "$PORT" "$@" 2>/dev/null; }
jget() { python3 -c 'import json,sys
try:
    v = json.load(sys.stdin)
except ValueError:
    print("_invalid_"); raise SystemExit(1)
try:
    print(eval(sys.argv[1], {"v": v, "len": len, "str": str, "int": int, "float": float}))
except Exception:
    print("_error_"); raise SystemExit(1)' "$1"; }
shot() { xwd -root -silent -display "$DISP" | "$FFMPEG" -loglevel error -y -i - -frames:v 1 "$OUT/shots/$1"; }
# 认应用进程看命令行的开头（/…/squashfs-root/dsbot）。以前按「命令行里含有这几个字」找：跑测试的外壳、计时器的命令行里带着这段字时，会被数成没退干净的应用（第 21 轮收尾时查到）
app_pids() { pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null | tr '\n' ' '; }
# engine_pids 从 scripts/lib/engine-pids.sh 取（在判定库之后加载，见下面）：判定库找不到时要先报判定库，第 21 轮的守卫认这一句
wait_gone() { local i; for i in $(seq 1 80); do [ -z "$(app_pids)" ] && [ -z "$(engine_pids)" ] && return 0; sleep 0.5; done; return 1; }
# 收尾（由 verdict.sh 的 EXIT trap 调一次）：关应用、等进程退净、清掉自己起的 Xvfb。这里不判对错、不 exit。
cleanup() {
  # 只在这个脚本起过应用之后才等它退（第 37 轮，K-074）：参数不对、前提不成立被拒的时候什么都没起，不等。
  #   以前这里等的是全机器当前用户的应用和引擎（最多 40 秒）——别的套件同时在跑时白等一遍，还报「没退干净」。
  if [ "$APP_UP" = 1 ]; then
    [ -n "$(app_pids)" ] && hands close >/dev/null 2>&1
    wait_gone || printf '  NOTE 收尾：还有应用或引擎进程没退干净（app: %s | engine: %s）\n' "$(app_pids)" "$(engine_pids)" >&2
  fi
  if [ "$XVFB_MINE" = 1 ]; then X="$(pgrep -u "$(id -u)" -f "^Xvfb $DISP( |$)")"; [ -n "$X" ] && python3 "$REPO/scripts/bot-reap" $X >/dev/null 2>&1; fi
  return 0
}
. "$REPO/scripts/lib/verdict.sh" || { printf '找不到 %s/scripts/lib/verdict.sh：判定脚本没法给结论，按「前提不成立」退出（退出码 2）。HIVEBOT_REPO 指对了吗？\n' "$REPO" >&2; exit 2; }
. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || { echo "main-path-walk.sh：取不到 scripts/lib/engine-pids.sh，或者里面没有 engine_pids 函数。HIVEBOT_REPO 指对了吗？" >&2; exit 2; }
V_SAY=mark; verdict_init "主路径"; verdict_cleanup cleanup
# 参数在 verdict_init 之后才读：参数个数不对时，下面这一行用得上 $1 吗？用不上——先判个数，再赋值。
if [ $# != 5 ]; then
  printf '用法：DSH_LITELLM_API_KEY=… bash main-path-walk.sh <试验目录> <隔离 home> <显示号> <CDP 端口> <输出目录>\n' >&2
  v_refuse 2 "参数要 5 个，收到 $# 个"
fi
TRIAL="$1"; H="$2"; DISP="$3"; PORT="$4"; OUT="$5"
NODE="${NODE:-$TRIAL/squashfs-root/resources/primary-runtime/dependencies/node/bin/node}"
[ -n "${DSH_LITELLM_API_KEY:-}" ] || { printf '没有 DSH_LITELLM_API_KEY：从你自己的网关取一个 key 放进环境变量再跑（不读任何文件）。\n' >&2; v_refuse 3 "没有 key"; }
mkdir -p "$OUT/shots"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR ELECTRON_RUN_AS_NODE
export HIVEBOT_REPO="$REPO"
REPO_SHA="$(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)"
. "$REPO/scripts/dsbot-provision/runtime.sh"
mark "P0 守卫：被测的 DS-Bot 版本"
APP_V="$(dsbot_version "$TRIAL/squashfs-root/resources/app")"
BASE_V="$(grep -vE '^[[:space:]]*(#|$)' "$REPO/scripts/dsbot-provision/verified-versions.txt" | tail -n 1)"
mark "base: DS-Bot $APP_V（基线 $BASE_V；试验目录 $TRIAL；repo $REPO_SHA）"
if [ -z "$APP_V" ] || [ "$APP_V" != "${DSBOT_EXPECT_BASE:-$BASE_V}" ]; then
  v_refuse 1 "这份判据只认 DS-Bot $BASE_V，试验目录里的是 '$APP_V'（$TRIAL/squashfs-root）——换了版本的结论不作数。要放行：DSBOT_EXPECT_BASE=<版本>"
fi
mark "P0.2 前提：这个 home 已接入、给 Chief 选过模型、现在没在运行"
verdict_label "DS-Bot $APP_V（repo $REPO_SHA；试验目录 $TRIAL；home $H）"
[ -f "$H/.ds-bot/profiles/ds-bot/.hivebot-install.json" ] || bad "这个 home 没有安装记录（$H/.ds-bot/profiles/ds-bot/.hivebot-install.json）——先照教程走第 1 到 5 步（m1-clean-install-2026-12-09/scripts/ac1-walk.sh）"
[ -e "$H/.ds-bot/bot/state.lock" ] && bad "$H/.ds-bot/bot/state.lock 还在——这个 home 上有应用在跑，先完全退出"
[ -n "$(app_pids)$(engine_pids)" ] && bad "机器上还有 DS-Bot 的应用或引擎进程在跑（app: $(app_pids)| engine: $(engine_pids)）——先完全退出"
if [ -f "$H/.ds-bot/bot/state.json" ] && python3 -c 'import json,sys
names=[b.get("name") for b in (json.load(open(sys.argv[1])).get("bots") or {}).values()]
raise SystemExit(0 if sys.argv[2] in names else 1)' "$H/.ds-bot/bot/state.json" "$BOT"; then
  bad "这个 home 里已经有叫 $BOT 的成员——换一个全新的 home 再跑"
fi
[ -e "$H/DS Bot/$MARKER" ] && bad "团队工作区里已经有 $MARKER——换一个全新的 home 再跑"
if [ "$V_FAILS" -gt 0 ]; then v_refuse 2 "前提不成立（见上面的 FAIL）"; fi
mark "P1 启动（教程第 4 步：从带着 key 的同一个终端启动 DS-Bot）"

pgrep -u "$(id -u)" -f "^Xvfb $DISP( |$)" >/dev/null || { XVFB_MINE=1; setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 >/dev/null 2>&1 & sleep 1; }
mkdir -p "$H/tmp" "$H/run"
( cd "$TRIAL" && env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DS_BOT_HOME="$H/.ds-bot" DS_BOT_WORKSPACE="$H/DS Bot" HOME="$H" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS="unix:path=$H/run/no-bus" DISPLAY="$DISP" DSH_LITELLM_API_KEY="$DSH_LITELLM_API_KEY" setsid nohup ./squashfs-root/AppRun --remote-debugging-port="$PORT" --no-sandbox > "$OUT/gui.log" 2>&1 < /dev/null & )
APP_UP=1
R="$(hands ready 60000)"
if [ "$(printf '%s' "$R" | jget 'v.get("ok")')" = True ]; then
  # 端口被别的程序占着时应用起得来但没有调试口（2026-12-09 踩到：9222 被本机一个 Chrome 占着）
  OWN="$(ss -ltnp 2>/dev/null | grep "127.0.0.1:$PORT " | grep -c dsbot)"
  [ "$OWN" = 1 ] || note "调试端口 $PORT 上的监听进程不像这次启动的应用，请核对 ss -ltnp"
fi
if [ "$(printf '%s' "$R" | jget 'v.get("ok")')" != True ]; then v_fail - "60 秒内没等到团队窗口页（看 $OUT/gui.log）"; v_note "界面没起来，后面的步骤没法走"; v_abort "图形界面 60 秒内没起来"; fi
[ "$(printf '%s' "$R" | jget 'v.get("pick")')" = True ] && bad "首屏是「Pick a model for me first」——这个 home 还没给 Chief 选模型，先照教程第 4 步点一次"
[ "$(printf '%s' "$R" | jget 'v.get("privacy")')" = True ] && note "首启隐私框还在（这个 home 的图形界面是第一次启动）"
sleep 6   # 更新框是启动几秒后才弹出来的（2026-12-09 实测：启动后 1 秒内点 Not now 扑空）
D="$(hands dismiss)"; note "对话框：Not now=$(printf '%s' "$D" | jget 'v.get("notNow")') Turn all off=$(printf '%s' "$D" | jget 'v.get("turnAllOff")')"
UPD="$(hands page 600 | grep -c 'is out')"
[ "$UPD" = 0 ] || bad "更新对话框还开着（DS Bot x.y.z is out）——先点 Not now"
L=0
for _ in $(seq 1 40); do L="$(hands page 400 | wc -m)"; [ "$L" -gt 200 ] && break; sleep 1; done
[ "$L" -gt 200 ] || bad "Chief 的开场不在页面上（文字只有 $L 个字符）"
shot 01-chief-opening.png
if [ "$V_FAILS" -gt 0 ]; then v_done; exit 1; fi
mark "P2 建成员：New… → Create new Bot → 名字填 $BOT → Create → 在它的设置里把职责填进 Instructions"
T2="$(now)"; R="$(hands newbot "$BOT" "$DUTY" 30000)"
if [ "$(printf '%s' "$R" | jget 'v.get("ok")')" = True ]; then
  ok "建好了：点 Create 后 $(( $(printf '%s' "$R" | jget 'int(v.get("sidebarMs"))') / 100 ))/10 秒侧栏出现 $BOT；职责保存提示 $(( $(printf '%s' "$R" | jget 'int(v.get("dutyMs"))') / 1000 )) 秒后出现；这一步共 $(since "$T2") 秒"
else bad "建成员没走完：$(printf '%s' "$R" | jget 'v.get("why") or v.get("error")')"; fi
D2="$(since "$T2")"
python3 -c 'import json,sys
b=[x for x in (json.load(open(sys.argv[1])).get("bots") or {}).values() if x.get("name")==sys.argv[2]]
raise SystemExit(0 if b and b[0].get("instructions")==sys.argv[3] else 1)' "$H/.ds-bot/bot/state.json" "$BOT" "$DUTY" \
  && ok "落盘核对：state.json 里 $BOT 的 instructions 就是「$DUTY」" || bad "落盘核对不过：state.json 里 $BOT 的 instructions 不是「$DUTY」"
shot 02-new-bot.png
if [ "$V_FAILS" -gt 0 ]; then v_done; exit 1; fi
mark "P3 建群：New… → Create group chat → 选 Chief 和 $BOT → Create group chat（输入框留空）"
T3="$(now)"; R="$(hands newgroup Chief "$BOT" 30000)"
if [ "$(printf '%s' "$R" | jget 'v.get("ok")')" = True ]; then
  # 群名取窗口标题（mp-hands 等到标题就是新群为止，K-068）。等不到时 title 是空的：记一条不过——走查在下一个检查点就停，
  # 不会带着猜的群名去找证据（第 37 轮，K-072：这里原来还留着一行基线的默认群名，和说明对不上）
  GROUP="$(printf '%s' "$R" | jget 'v.get("title") or ""')"
  if [ -n "$GROUP" ]; then ok "建好了：群「$GROUP」；这一步 $(since "$T3") 秒"
  else bad "建群后窗口标题没有切到新群（等到最后读到的是「$(printf '%s' "$R" | jget 'v.get("titleSeen") or ""')」）；走查到这里就停，不带着猜的群名去找证据"; fi
else bad "建群没走完：$(printf '%s' "$R" | jget 'v.get("why") or v.get("error")')"; GROUP=""; fi
D3="$(since "$T3")"
sleep 2
hands page 3000 > "$OUT/page-after-newgroup.txt"
JUNK="$(grep -cxE '[@ ]*' "$OUT/page-after-newgroup.txt")"
[ "$JUNK" = 0 ] || bad "建群时输入框里的草稿被当成消息发进了群里（空行或只有一个 @ 的行：$JUNK 条）"
shot 03-group.png
if [ "$V_FAILS" -gt 0 ]; then v_done; exit 1; fi
mark "P4 在群里用成员选择器提及 Chief，发演示数据 A"
TASK="请派 $BOT 在团队工作区创建 $MARKER，文件只写一行 $EXPECT。完成后请 $BOT 在本群回复文件名。"
T_SEND="$(now)"; R="$(hands send Chief "$TASK" 15000)"
if [ "$(printf '%s' "$R" | jget 'v.get("ok")')" = True ]; then
  ok "发出去了：成员选择器 $(( $(printf '%s' "$R" | jget 'int(v.get("pickerMs"))') )) 毫秒里出现 Chief；等发送键回来 $(( $(printf '%s' "$R" | jget 'int(v.get("sendBtnMs"))') / 100 ))/10 秒（有人在回话时它是「Stop generating」）；输入框里是「$(printf '%s' "$R" | jget 'v.get("value")' | cut -c1-24)…」"
else bad "没发出去：$(printf '%s' "$R" | jget 'v.get("why") or v.get("error")')"; v_done; exit 1; fi
mark "P5 等结果：团队工作区里的 $MARKER"
T_FILE=""
for _ in $(seq 1 150); do [ -f "$H/DS Bot/$MARKER" ] && { T_FILE="$(now)"; break; }; sleep 2; done
if [ -n "$T_FILE" ]; then
  ok "文件落盘：发出后 $(since "$T_SEND") 秒（$H/DS Bot/$MARKER）"
  GOT="$(cat "$H/DS Bot/$MARKER")"
  [ "$GOT" = "$EXPECT" ] && ok "文件内容就是「$EXPECT」（$(wc -c < "$H/DS Bot/$MARKER") 字节）" || bad "文件内容不对：拿到「$GOT」，应为「$EXPECT」"
else bad "5 分钟内团队工作区里没有 $MARKER（$H/DS Bot/）"; fi
S="$(hands settle 240000)"
T_QUIET="$(now)"
if [ "$(printf '%s' "$S" | jget 'v.get("ok")')" = True ]; then ok "群里安静了：发出后 $(since "$T_SEND") 秒时已连着 8 秒没人在干活"; else bad "4 分钟内群一直没有安静下来（还有 Stop generating 或侧栏的 Working）"; fi
hands page 8000 > "$OUT/page-after.txt"
SEEN="$(grep -o "$MARKER" "$OUT/page-after.txt" | wc -l)"
[ "$SEEN" -ge 3 ] && ok "页面上 $MARKER 出现 $SEEN 次（我发的那句、成员的回复、Chief 的收尾）" || bad "页面上 $MARKER 只出现 $SEEN 次（应不少于 3 次：我发的、成员回复、Chief 收尾）"
ERRS="$(grep -ciE 'refused this request|something went wrong|No connected db|ECONNREFUSED|rate limit' "$OUT/page-after.txt")"
case "$(hands page 6000)" in *"Waiting for your answer"*) note "$BOT 开场那一轮用 ask_user 提了问题，侧栏一直标着 Waiting for your answer（K-039，归 DS-Bot；这次不回答，它照样接了群里的活）";; *) note "$BOT 开场那一轮提了一个问题（见 02-new-bot.png），这次没人回答，它照样接了群里的活";; esac
[ "$ERRS" = 0 ] && ok "页面上没有报错字样" || bad "页面上有 $ERRS 行报错字样（见 $OUT/page-after.txt）"
shot 04-result.png
mark "P6 会话文件里的证据（mp_evidence.py）"
python3 "$HERE/mp_evidence.py" "$H" "$MARKER" "$BOT" "$GROUP" > "$OUT/mp-evidence.txt" 2>&1; MP_RC=$?
while IFS= read -r line; do case "$line" in *'=FAIL  '*) bad "会话证据：$line";; esac; done < "$OUT/mp-evidence.txt"
v_rc mp "$MP_RC" "会话证据脚本没有正常结束（退出码 $MP_RC），见 $OUT/mp-evidence.txt"
if [ "$MP_RC" = 0 ]; then ok "八项全过（writer / delegated / reported / wrapup / plugin / native / human / toolerr）"; fi
cat "$OUT/mp-evidence.txt"
mark "收尾：退出应用（Browser.close，等同托盘菜单的 Quit DS Bot）"
hands close >/dev/null 2>&1
if wait_gone; then ok "应用和引擎都退干净了"; [ -e "$H/.ds-bot/bot/state.lock" ] && bad "$H/.ds-bot/bot/state.lock 还在"; else bad "40 秒内应用或引擎没退干净"; fi
if [ -n "$T_FILE" ]; then
  mark "TIMES 建成员=$D2秒 建群=$D3秒 发出到文件落盘=$(echo "$T_FILE - $T_SEND" | bc -l | cut -c1-5)秒 发出到群里安静=$(echo "$T_QUIET - $T_SEND" | bc -l | cut -c1-5)秒 从启动到拿结果共 $(since "$T0")秒"
else mark "TIMES 建成员=$D2秒 建群=$D3秒 发出到文件落盘=没落盘 发出到判失败=$(echo "$T_QUIET - $T_SEND" | bc -l | cut -c1-5)秒"; fi
v_done
