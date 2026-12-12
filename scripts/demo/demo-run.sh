#!/usr/bin/env bash
# demo-run.sh —— Linux x64 上的计时版演示（照 docs/product/DEMO-SCRIPT.md 走），一条命令从头到尾，没有人工步骤。
# 每一步都是真操作：真的 clone 仓库、真的装、真的在图形界面里建成员建群派活、真的拿文件、真的撤销；界面上该人点的地方由 CDP 代替人手。
# 用法：DSH_LITELLM_API_KEY=<你自己的 key> bash scripts/demo/demo-run.sh <运行目录> <已下载的 DS-Bot AppImage（验证过的版本）> [遍数=1]
#   key 只进进程环境，不落文件、不打印（不读仓库里的任何 .env）。AppImage 由使用者自己从上游下载（AC-1 的口径：下载不计时）。
#   每一遍用一个全新的 home；仓库只 clone 一次、三遍共用。
#   仓库从哪里 clone：默认是公开仓库 https://github.com/CrepuscularIRIS/Hivebot。要测的是某一个提交时，设 DEMO_CLONE_URL=<本地检出的路径或别的地址>——
#   结论行里的 repo 是 clone 到的那个提交；不设的话测到的是公开仓库当时的主干，不一定是你手上这一份（第 35 轮，验收子代理指出）。
#   输出里怎么称呼这个地址见 scripts/lib/clone-source.sh（本地的路径、带着用户名或令牌的地址不写——以前这一行原样写地址）；
#   clone 失败而地址不进输出时，不收 git 的报错（里面带着地址），改收一句；地址可以写、可报错里出现了带着用户名、令牌、查询串或片段的地址
#   （服务器把它重定向过去的，K-085），也不收。
# 退出码：0 每一遍都通过；1 跑完了、有判据不过；2 用法或前提不成立（包括这台机器上已经有 DS-Bot 在运行、调试口被占用）；3 缺 key 或缺文件；4 中途没跑完（不能当通过）。取不到等窗口的库（scripts/lib/wait-window.sh）时，安装实走那一页起不来，
#         经判定库的出口报 RESULT: ABORTED、退出码 4——什么都没起，不会当通过（不是 2：模拟机里那份脚本的退出码被出口统一接管了）。
# 全过程写 <运行目录>/demo.log（屏幕上也看得到）；每遍的安装 / 健康检查 / 撤销的原始输出在 steps/，主路径的输出和截图在 run-N/main-path/。最后一行 RESULT: PASS|FAIL|ABORTED|REFUSED on DS-Bot <版本> × <遍数>（repo <短 sha>；<os>；…）——由 scripts/lib/verdict.sh 出（第 21 轮起）。
# 每一遍结束打一行 TIMES [n]（各步用时，秒）；没通过的那一遍不删 home（现场保留，日志里写了路径）。
# 「没有人工干预」= 这个脚本自己不接收任何输入：开头没人点「继续」、中间没人点按钮；出错了就停并报出来，不等人救。
# 已知限制：在 Xvfb 里跑（没有托盘和窗口管理器），退出用调试接口代替托盘菜单；真桌面上的演示口径见 DEMO-SCRIPT.md。
set -u
SELF_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$SELF_DIR/../.." && pwd)"
RUN="${1:-}"
APPIMAGE="${2:-}"
. "$REPO/scripts/lib/verdict.sh" || { printf '找不到 %s/scripts/lib/verdict.sh：判定脚本没法给结论，按「前提不成立」退出（退出码 2）。HIVEBOT_REPO 指对了吗？\n' "$REPO" >&2; exit 2; }
verdict_init "演示"   # 用法、前提不成立时的拒绝也要有 RESULT 行和非零退出码
if [ $# -lt 2 ]; then printf '用法：DSH_LITELLM_API_KEY=<你自己的 key> bash scripts/demo/demo-run.sh <运行目录> <DS-Bot AppImage> [遍数=1]\n' >&2; v_refuse 2 "参数不够：要 <运行目录> <AppImage> [遍数]"; fi

N="${3:-1}"
[ -f "$APPIMAGE" ] || { v_refuse 3 "缺文件：找不到 AppImage：$APPIMAGE（请从上游下载后把路径传进来）"; }
case "$N" in ''|*[!0-9]*) v_refuse 2 "用法：遍数是 1 到 10 的整数（收到 '$N'）";; esac
[ "$N" -ge 1 ] && [ "$N" -le 10 ] || { v_refuse 2 "用法：遍数是 1 到 10 的整数（收到 '$N'）"; }
[ -n "${DSH_LITELLM_API_KEY:-}" ] || { v_refuse 3 "缺 key：请 DSH_LITELLM_API_KEY=<你自己的 key> 放进环境变量再跑（不读仓库里的任何文件）"; }
command -v curl >/dev/null && command -v git >/dev/null && command -v Xvfb >/dev/null && command -v xwd >/dev/null && command -v bc >/dev/null \
  || { v_refuse 2 "缺工具：需要 curl git Xvfb xwd ffmpeg bc（Ubuntu：sudo apt install git xvfb x11-apps ffmpeg bc）"; }
mkdir -p "$RUN"
RUN="$(cd "$RUN" && pwd)"
LOG="$RUN/demo.log"
DISP="${DISP:-:96}"
PORT="${CDP_PORT:-9336}"
OK_RUNS=0; PASS_SUMMARY=""; BAD_RUNS=0; DSBOT_V=""; REPO_SHA=""; CLONE_DIR=""; STEPS=""; XVFB_MINE=0; CLONE_HOME=""
T_ALL="$(date +%s.%N)"
now() { date +%s.%N; }
since() { echo "$(now) - $1" | bc -l | cut -c1-5; }
mark() { printf '[%s T+%ss] %s\n' "$(date +%T)" "$(since "$T_ALL")" "$*" | tee -a "$LOG"; }
ok()   { v_ok - "$*"; }
note() { v_note "$*"; }
bad()  { v_fail - "$*"; }
# 认应用进程看命令行的开头（/…/squashfs-root/dsbot）。以前按「命令行里含有这几个字」找：跑测试的外壳、计时器的命令行里带着这段字时，会被数成没退干净的应用（第 21 轮收尾时查到）
app_pids() { pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null | tr '\n' ' '; }
. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || { echo "demo-run.sh：取不到 scripts/lib/engine-pids.sh，或者里面没有 engine_pids 函数。HIVEBOT_REPO 指对了吗？" >&2; exit 2; }
wait_gone() { local i; for i in $(seq 1 80); do [ -z "$(app_pids)" ] && [ -z "$(engine_pids)" ] && return 0; sleep 0.5; done; return 1; }
# 收尾（由 verdict.sh 的 EXIT trap 调一次）：清掉自己起的应用和 Xvfb。这里不判对错、不 exit。
cleanup() {
  [ -n "$(app_pids)" ] && python3 "$REPO/scripts/bot-reap" $(app_pids) >/dev/null 2>&1
  wait_gone >/dev/null 2>&1
  if [ "${XVFB_MINE:-0}" = 1 ]; then X="$(pgrep -u "$(id -u)" -f "^Xvfb $DISP( |$)")"; [ -n "$X" ] && python3 "$REPO/scripts/bot-reap" $X >/dev/null 2>&1; fi
  return 0
}
V_SAY=mark; verdict_cleanup cleanup   # 从这里起输出带时刻并写 demo.log；退出时清掉自己起的应用和 Xvfb

os="$(. /etc/os-release 2>/dev/null; echo "${PRETTY_NAME:-$(uname -s)}")"
# ---------- 公共：clone 一次、各遍共用 ----------
mark "D0 准备：工具齐了；模拟一台干净机器（全新的 HOME、PATH 里只有系统目录、不继承 DSH_* 变量、没有 DBus、自己的 Xvfb）"
command -v python3 >/dev/null && command -v sha256sum >/dev/null || { v_refuse 2 "缺工具：这个脚本自己还要 python3 sha256sum（测试员的仪器，不属于模拟机）"; }
# 测试员的仪器（node、ffmpeg）用运行这个脚本的机器上的；PATH 里找不到时按常见位置找一遍。它们不属于模拟机。
NODE_BIN="${NODE:-$(command -v node || true)}"
[ -n "$NODE_BIN" ] || for c in /usr/local/bin/node /snap/bin/node "$HOME/.local/bin/node"; do [ -x "$c" ] && { NODE_BIN="$c"; break; }; done
[ -n "$NODE_BIN" ] || { v_refuse 2 "缺工具：找不到 node（给 NODE=<路径>）"; }
FFMPEG_BIN="${FFMPEG:-$(command -v ffmpeg || true)}"
[ -n "$FFMPEG_BIN" ] || { v_refuse 2 "缺工具：找不到 ffmpeg（给 FFMPEG=<路径>）"; }
# AppImage 的文件名（APP）和它的 sha256（APP_SHA）由 ac1-lib.sh 按第 2 个参数的文件名给出，不写死版本。
# 开头先确认这台机器上没有别的 DS-Bot、两个调试口都没被占。脚本靠进程名和端口找自己起的那个——连错了就是别人的
# （第 19 轮踩过：9222 被本机一个 Chrome 占着，探针连到了别人的页面）。被拒绝时什么都不启动。
[ -z "$(app_pids)$(engine_pids)" ] || { v_refuse 2 "前提不成立：这台机器上已经有 DS-Bot 在运行。先完全退出它再跑——脚本靠进程名认自己起的那个，分不清别人的。"; }
for p in "$PORT" "$((PORT + 1))"; do
  if (echo > "/dev/tcp/127.0.0.1/$p") 2>/dev/null; then v_refuse 2 "前提不成立：端口 $p 已经被占用（主路径判据用的是 CDP_PORT 和它的下一个口）。换一个再跑：CDP_PORT=<别的口>"; fi
done
# ac1-lib.sh 是「模拟一台干净机器 + 计时 + 测试员的手（cdp.mjs、截图）」的公共函数。它会把 DISP / CDP_PORT / NODE 设成默认值，
# 所以 source 的时候先把本脚本的值传进去；它的 mark / ok / bad 写 walk.log，source 之后换成下面这一套（写 demo.log）。
MY_DISP="$DISP"   # 先把自己的显示号存下来（ac1-lib 会改 DISP）
# 先把这几个变量设成本脚本的值，再 source：ac1-lib 里写的都是 "${VAR:-默认}"，已有的值不会被改。
# （写成 VAR=... . file 时 VAR 只对那一条命令有效，source 进来的函数看不到。）
CDP_PORT="$PORT"; NODE="$NODE_BIN"; FFMPEG="$FFMPEG_BIN"; AC1="$RUN"
. "$REPO/work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh"
DISP="$MY_DISP"   # ac1-lib 把 DISP 设成了它的默认值（:95）；改回本脚本的（Xvfb 就起在这个显示号上）
[ "$CDP_PORT" = "$PORT" ] && [ "$NODE" = "$NODE_BIN" ] || v_refuse 4 "内部错误：ac1-lib 改掉了 CDP_PORT / NODE（$CDP_PORT / $NODE）"
[ -n "$APP_SHA" ] || v_refuse 3 "不认识这个 AppImage 的文件名（$APP）：验证过的版本我才记得 sha256——换用教程「准备」一节里那个版本"
SIM_HOME="$RUN/home0"; STEPS="$RUN/steps"; LOG="$RUN/demo.log"
mkdir -p "$STEPS" "$RUN/shots"
mark() { printf '[%s T+%ss] %s\n' "$(date +%T)" "$(since "$T_ALL")" "$*" | tee -a "$LOG"; }
ok()   { v_ok - "$*"; }
note() { v_note "$*"; }
bad()  { v_fail - "$*"; }
# 「用户终端」：干净环境、不读配置文件、工作目录是 clone 下来的仓库。第一个参数是命令串（单引号原样写），其余是它的位置参数——
# 路径一律走参数（命令串里用 "$1" "$2" 引用），不往命令串里拼引号。
user() {
  local cmd="$1"; shift
  env -i HOME="$CLONE_HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 DISPLAY="$DISP" TMPDIR="$CLONE_HOME/tmp" \
      XDG_RUNTIME_DIR="$CLONE_HOME/run" DBUS_SESSION_BUS_ADDRESS="unix:path=$CLONE_HOME/run/no-bus" \
      ${DSH_LITELLM_API_KEY+DSH_LITELLM_API_KEY="$DSH_LITELLM_API_KEY"} bash --noprofile --norc -c "$cmd" hivebot-demo "$@"
}
# uo <输出文件> <命令串> [参数…]：在「用户终端」里执行，原始输出写进文件
uo() { local f="$1"; shift; user "$@" > "$f"; }
XVFB_MINE=0
pgrep -u "$(id -u)" -f "^Xvfb $DISP( |$)" >/dev/null || { XVFB_MINE=1; setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 >/dev/null 2>&1 & sleep 1; }

DEMO_CLONE_URL="${DEMO_CLONE_URL:-https://github.com/CrepuscularIRIS/Hivebot}"   # 要测某个提交时指到本地的检出
CLONE_KIND="$(clone_kind "$DEMO_CLONE_URL")"   # 输出里只写这个，不写地址本身（三份脚本共用的那一份判断在 scripts/lib/clone-source.sh）
mark "D1 取仓库：git clone（$CLONE_KIND；各遍共用）"
T=$(now)
CLONE_HOME="$RUN/home0"; rm -rf "$CLONE_HOME"; mkdir -p "$CLONE_HOME/tmp" "$CLONE_HOME/run"
cp "$APPIMAGE" "$CLONE_HOME/$APP"
user 'cd "$1" && git clone -q "$2" Hivebot && cd Hivebot && git log --format=%h -1' "$CLONE_HOME" "$DEMO_CLONE_URL" > "$STEPS/00-clone.txt" 2>&1; rc=$?   # 报错也收进文件：下面那行要引它
[ "$rc" = 0 ] || { [ "$CLONE_KIND" = "$DEMO_CLONE_URL" ] && clone_stderr_safe "$STEPS/00-clone.txt"; } || clone_failed_note "$rc" "$CLONE_KIND" > "$STEPS/00-clone.txt"   # 失败了，而地址不进输出：git 的报错里带着地址，不收，改收一句
CLONE_S=$(since "$T")
REPO_SHA="$(tail -n 1 "$STEPS/00-clone.txt" 2>/dev/null)"
if [ "$rc" = 0 ] && [ -n "$REPO_SHA" ]; then ok "clone 好了（$CLONE_S 秒；提交 $REPO_SHA）"; else bad "clone 失败 rc=$rc：$(tail -n 2 "$STEPS/00-clone.txt" | tr '\n' ' ' | cut -c1-160)"; v_abort "准备阶段失败，后面的步骤没法走"; fi
CLONE_DIR="$CLONE_HOME/Hivebot"
# 每一遍的安装、主路径判据、健康检查、撤销都从刚 clone 的那份仓库里跑（不在开发机的工作区里跑）
WALK="$CLONE_DIR/work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh"
[ -f "$WALK" ] || { bad "clone 下来的仓库里没有主路径判据（$WALK）"; v_abort "准备阶段失败，后面的步骤没法走"; }
# 照教程：在下载目录里核对 sha256（期望值取教程里写的那个）
# sha256 由 ac1-lib.sh 按文件名给出（和教程「准备」一节里的值一致）。教程里写的那个只拿来对一下：不一样就记一笔（教程换了版本，
# 或者你给的是另一个验证过的版本）——W1 按你给的这个文件核对。
README_SHA="$(grep -oE '[0-9a-f]{64}' "$CLONE_DIR/scripts/dsbot-provision/README.md" | head -n 1)"
[ -n "$README_SHA" ] || mark "  NOTE 教程里读不到 AppImage 的 sha256（不影响 W1：它按文件名核对的那个）"
[ "$README_SHA" = "$APP_SHA" ] || mark "  NOTE 教程「准备」里写的 sha256（${README_SHA:0:12}…）和你给的 AppImage 的（${APP_SHA:0:12}…）不是同一个版本"
uo "$STEPS/01-appimage.txt" 'cd "$1" && chmod +x "./$2" && echo "$3  $2" | sha256sum -c' "$CLONE_HOME" "$APP" "$APP_SHA"; rc=$?
if [ "$rc" = 0 ] && grep -q ': OK' "$STEPS/01-appimage.txt"; then ok "在下载目录里核对 sha256 对得上"; else bad "sha256 对不上 rc=$rc：$(tail -n 2 "$STEPS/01-appimage.txt" | tr '\n' ' ' | cut -c1-160)"; v_abort "准备阶段失败，后面的步骤没法走"; fi

for n in $(seq 1 "$N"); do
  R="$RUN/run-$n"; rm -rf "$R"; mkdir -p "$R"
  PASS_FAILS0=$V_FAILS; rc=0
  mark "===== 第 $n 遍 ====="
  T_PASS=$(now)
  H="$R/home"; rm -rf "$H"; mkdir -p "$H/tmp" "$H/run"
  CLONE_HOME="$H"   # 「用户终端」每一遍换一个新的 HOME（干净机器上的新用户）
  ln -s "$CLONE_DIR" "$H/Hivebot"
  ln -s "$RUN/home0/$APP" "$H/$APP"
  # 启动：教程第 1、4 步的 "$APPIMAGE"（缺 FUSE 时是 squashfs-root/AppRun）。启动器路径走参数。
  LAUNCHER="$H/$APP"
  launch() { ( cd "$H/Hivebot" && user 'setsid nohup "$1" --remote-debugging-port=$2 > "$3" 2>&1 < /dev/null & sleep 1; echo launched' "$LAUNCHER" "$PORT" "$R/launch.txt" ) >/dev/null; }
  # ---------- 教程第 1 步 ----------
  mark "S1 [$n] 首启 DS-Bot 一次，然后完全退出（教程第 1 步）"
  T=$(now)
  launch
  # 有意的宽条件：这一步判的是「AppImage 到底起没起」（装了 FUSE 的机器直接运行那条路），启动窗口出来就算；团队窗口页在下面用 wait_window 等。
  UP=0; if wait_any_page "$PORT" 8; then UP=1; fi
  if [ "$UP" != 1 ]; then
    note "AppImage 直接启动没出窗口（$(grep -m1 -v '^$' "$R/launch.txt" 2>/dev/null | cut -c1-90)）——按教程排障：在下载目录里解包一次，之后用 squashfs-root/AppRun 启动"
    T2=$(now)
    uo "$STEPS/extract-$n.txt" 'cd "$1" && "./$2" --appimage-extract > /dev/null 2>&1; echo "extract rc=$?"' "$H" "$APP"
    note "解包 $(since "$T2") 秒（$(du -sh "$H/squashfs-root" 2>/dev/null | cut -f1)）"
    LAUNCHER="$H/squashfs-root/AppRun"
    launch
    if wait_any_page "$PORT" 60; then UP=1; fi   # 解包后第一次启动慢，多等一会儿
  fi
  [ "$UP" = 1 ] || { bad "[$n] 应用起不来（看 $R/launch.txt）"; STOPPED=1; break; }
  S1_S=$(since "$T")
  # 团队窗口页要两秒多以后才出现：等到它再往下（以前是固定 sleep 6）。等不到也照常往下试，由后面的步骤判不过。
  if wait_window "$PORT" 60; then sleep 1; else note "[$n] 启动后 60 秒内没等到团队窗口页（调试口 $PORT）"; fi
  # 和人工版同一个顺序：首启就把隐私框点成 Turn all off（K-021：匿名统计默认是开的）
  PV=0; for i in $(seq 1 10); do hands text - 3000 | grep -q 'Turn all off' && { PV=1; break; }; sleep 1; done
  if [ "$PV" = 1 ]; then
    hands click - 'Turn all off' >/dev/null 2>&1 || true; sleep 1
    if hands text - 3000 | grep -q 'Turn all off'; then bad "[$n] 首启的隐私框点了 Turn all off 之后还在"; else ok "[$n] 首启的隐私框：点了 Turn all off，对话框关了（K-021）"; fi
  else note "[$n] 首启没看到隐私框"; fi
  if hands close >/dev/null 2>&1; wait_gone; then
    ok "[$n] 首启后完全退出（Browser.close 之后 40 秒内应用和引擎都退干净；这一步 $S1_S 秒）"
  else bad "[$n] 首启后没有完全退出：app=$(app_pids)engines=$(engine_pids)——后面的安装会被「DS-Bot 正在运行」挡住，这一遍到此为止"; STOPPED=1; break; fi
  [ -e "$H/.ds-bot/bot/state.lock" ] && bad "[$n] 退出后 state.lock 还在"
  [ -e "$H/.ds-bot/profiles/ds-bot/package.json" ] || bad "[$n] 首启后 profile 骨架没建出来"
  # ---------- 教程第 2 步 ----------
  mark "S2 [$n] 网关 key：这个进程的环境里已经有 DSH_LITELLM_API_KEY（教程第 2 步方法 B；不打印）"
  # ---------- 教程第 3 步 ----------
  mark "S3 [$n] 安装：scripts/dsbot-provision/provision.sh \"$H\" --appimage \"$H/$APP\"（教程第 3 步）"
  T=$(now)
  uo "$STEPS/provision-$n.txt" 'cd "$1/Hivebot" && scripts/dsbot-provision/provision.sh "$1" --appimage "$2"' "$H" "$H/$APP"; rc=$?
  S3_S=$(since "$T")
  APP_V="$(sed -n 's/^  version: DS-Bot \([^ （]*\).*/\1/p' "$STEPS/provision-$n.txt" | head -n 1)"
  if [ "$rc" = 0 ] && grep -q 'version: DS-Bot .*（验证过）' "$STEPS/provision-$n.txt" && grep -q '^  plugin:' "$STEPS/provision-$n.txt"; then
    ok "[$n] 安装成功（$S3_S 秒；$(grep -q 'building superagent' "$STEPS/provision-$n.txt" && echo 含构建插件 || echo 不用构建)）"
  else bad "[$n] 安装失败 rc=$rc：$(tail -n 3 "$STEPS/provision-$n.txt" | tr '\n' ' ' | cut -c1-200)"; STOPPED=1; break; fi
  DSBOT_V="$APP_V"
  # ---------- 教程第 4 步：启动、选模型、开场 ----------
  mark "S4 [$n] 启动（带着 key 的同一个终端），给 Chief 选模型，等开场"
  T=$(now); T3="$T"
  launch
  wait_pages && ok "[$n] 启动到窗口页 $(since "$T3") 秒" || { bad "[$n] 60 秒内没有窗口页"; STOPPED=1; break; }
  sleep 6
  hands click - 'Not now' >/dev/null 2>&1 || true
  hands click - 'Turn all off' >/dev/null 2>&1 || true
  MODEL_SEEN=0; for i in $(seq 1 30); do hands text - 3000 | grep -q 'glm-5.3-flash' && { MODEL_SEEN=1; break; }; sleep 1; done
  [ "$MODEL_SEEN" = 1 ] && ok "[$n] 首屏有模型按钮 glm-5.3-flash（key 传到了）" || bad "[$n] 首屏没有模型按钮：$(hands text - 600 | tr '\n' '/' | cut -c1-200)"
  T=$(now)
  hands click - 'glm-5.3-flash' >/dev/null 2>&1
  OPEN=""; for i in $(seq 1 120); do TXT="$(hands text - 4000)"; if ! printf "%s" "$TXT" | grep -q 'Pick a model for me first' && [ "$(printf "%s" "$TXT" | wc -m)" -gt 200 ]; then OPEN=$(since "$T"); break; fi; sleep 0.5; done
  [ -n "$OPEN" ] && ok "[$n] 点了模型之后 $OPEN 秒出开场" || { bad "[$n] 60 秒内没出开场"; STOPPED=1; break; }
  shot "chief-opening-$n.png"
  SELF="$(user 'n=0; for p in $(pgrep -f "resources/app/src/host[.]mjs"); do if grep -zaq "^DSH_LITELLM_API_KEY=" /proc/"$p"/environ; then n=$((n+1)); fi; done; echo "$n"' | tr -d '[:space:]')"
  [ "$SELF" = 1 ] && ok "[$n] 教程第 2 步的自检：引擎环境里有 key（读数 $SELF）" || bad "[$n] 教程第 2 步的自检读数是「$SELF」（应为 1）"
  # ---------- 教程第 5、8 步 ----------
  mark "S5 [$n] 健康检查和模型检查（教程第 5、8 步）"
  T=$(now)
  uo "$STEPS/health-$n.txt" 'cd "$1/Hivebot" && DSBOT_HOME="$1" scripts/health-check.sh' "$H"; rc=$?
  RES="$(grep '^RESULT:' "$STEPS/health-$n.txt" | tail -n 1)"
  if [ "$rc" = 0 ] && printf "%s" "$RES" | grep -q 'SuperAgent 就绪'; then ok "[$n] $RES（$(since "$T") 秒）"; else bad "[$n] health-check rc=$rc：$RES"; fi
  uo "$STEPS/model-$n.txt" 'cd "$1/Hivebot" && scripts/model-check.sh' "$H"; rc=$?
  RES="$(grep '^RESULT:' "$STEPS/model-$n.txt" | tail -n 1)"
  if [ "$rc" = 0 ]; then ok "[$n] $RES"; else bad "[$n] model-check rc=$rc：$RES"; fi
  S5_S=$(since "$T")
  if hands close >/dev/null 2>&1; wait_gone; then ok "[$n] 健康检查之后应用退出干净（主路径判据要自己起界面）"
  else bad "[$n] 健康检查之后应用没有完全退出：app=$(app_pids)engines=$(engine_pids)——主路径判据的前提不成立，这一遍到此为止"; STOPPED=1; break; fi
  # ---------- 主路径（教程第 5b 节） ----------
  mark "S6 [$n] 主路径：建成员 → 建群 → 提及 Chief 派活 → 拿到结果（教程第 5b 节）"
  T=$(now); MP="$R/main-path"
  if env DSH_LITELLM_API_KEY="$DSH_LITELLM_API_KEY" HIVEBOT_REPO="$CLONE_DIR" NODE="$NODE_BIN" bash "$WALK" "$H" "$H" "$DISP" "$((PORT + 1))" "$MP" > "$R/main-path.txt" 2>&1; then
    ok "[$n] 主路径走通（$(since "$T") 秒）"
  else
    # 用进程替换喂给循环，不接管道：接管道时循环跑在子 shell 里，bad 加的计数留不到外面，结论行的 FAIL (N) 会少算（第 35 轮，验收子代理指出）
    while IFS= read -r l; do bad "[$n] 主路径：$l"; done < <(sed -n 's/^.*  FAIL /  FAIL /p' "$R/main-path.txt")
    bad "[$n] 主路径没走通（看 $R/main-path.txt）"
  fi
  S6_S=$(since "$T")
  grep -E 'TIMES' "$R/main-path.txt" | sed "s/^/  ..   /" >> "$LOG"
  # ---------- 撤销（回滚演示） ----------
  mark "S7 [$n] 撤销接入（回滚演示）：scripts/dsbot-provision/uninstall.sh"
  T=$(now)
  uo "$STEPS/uninstall-$n.txt" 'cd "$1/Hivebot" && scripts/dsbot-provision/uninstall.sh "$1" --appimage "$2"' "$H" "$H/$APP"; rc=$?
  if [ "$rc" = 0 ] && [ ! -e "$H/.ds-bot/profiles/ds-bot/node_modules/dsh-superagent" ] && [ ! -e "$H/.ds-bot/profiles/ds-bot/.hivebot-install.json" ]; then
    ok "[$n] 撤销成功（$(since "$T") 秒）：插件目录和安装记录都没了"
  else bad "[$n] 撤销失败 rc=$rc：$(tail -n 3 "$STEPS/uninstall-$n.txt" | tr '\n' ' ' | cut -c1-200)"; fi
  S7_S=$(since "$T")
  # state.json 是紧凑写法（"name":"Recorder-A"，冒号后面没有空格），不能按带空格的文字去 grep——用 JSON 解析。
  if python3 -c 'import json,sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
b = d.get("bots", {})
b = list(b.values()) if isinstance(b, dict) else b
raise SystemExit(0 if any(isinstance(x, dict) and x.get("name") == sys.argv[2] for x in b) else 1)' "$H/.ds-bot/bot/state.json" Recorder-A 2>/dev/null; then ok "[$n] 撤销保留了 DS-Bot 自己的会话和成员（Recorder-A 还在）"; else bad "[$n] 撤销后 state.json 里找不到 Recorder-A（撤销不该动 DS-Bot 的数据）"; fi
  [ -f "$H/DS Bot/classroom-A.txt" ] && ok "[$n] 撤销后团队工作区里的结果文件 classroom-A.txt 还在" || bad "[$n] 撤销后团队工作区里的 classroom-A.txt 不见了（撤销不该动 DS-Bot 的数据）"
  # ---------- 撤销后照常能用 ----------
  mark "S8 [$n] 撤销之后 DS-Bot 照常能启动（界面出来、Chief 还在）"
  T=$(now)
  launch
  # 撤销后的这一眼和人工版一样：更新框自己关掉再截图。不点的话，每次启动都会弹「DS Bot 0.4.9 is out.」挡在 Chief 的话前面
  # （前三次留证里第 2、3 遍的 5 号截图就是这样，见 README「更正」）。
  if wait_pages; then
    sleep 6; hands click - 'Not now' >/dev/null 2>&1 || true; hands click - 'Turn all off' >/dev/null 2>&1 || true; sleep 1
    TXT="$(hands text - 4000)"
    if printf "%s" "$TXT" | grep -q 'Chief'; then
      if printf "%s" "$TXT" | grep -q 'is out'; then note "[$n] 撤销后启动：更新框点完 Not now 还在（截图里会挡着 Chief 的话）"; fi
      ok "[$n] 撤销后启动正常（$(since "$T") 秒；页面上有 Chief）"
    else bad "[$n] 撤销后页面上没有 Chief：$(printf "%s" "$TXT" | tr '\n' '/' | cut -c1-200)"; fi
    shot "after-uninstall-$n.png"
  else bad "[$n] 撤销后 60 秒内没有窗口页"; fi
  if hands close >/dev/null 2>&1; wait_gone; then ok "[$n] 这一遍结束时应用和引擎都退干净了"
  else bad "[$n] 这一遍结束时没有完全退出：app=$(app_pids)engines=$(engine_pids)（收尾函数会再清一次）"; fi
  S8_S=$(since "$T")
  cp "$MP/shots/04-result.png" "$RUN/shots/result-$n.png" 2>/dev/null || true
  cp "$MP/shots/02-new-bot.png" "$RUN/shots/new-bot-$n.png" 2>/dev/null || true
  PASS_S=$(since "$T_PASS")
  # H-27：计时读数是空的或不是数字时，TIMES 那一行不能当读数用（第 18 轮：合计是空的照样打了 PASS）
  for tv in "$S1_S" "$S3_S" "$OPEN" "$S5_S" "$S6_S" "$S7_S" "$S8_S" "$PASS_S"; do case "$tv" in ''|*[!0-9.]*) bad "[$n] 计时读数「$tv」是空的或不是数字";; esac; done
  mark "TIMES [$n] 首启并退出=$S1_S 安装=$S3_S 选模型到开场=$OPEN 健康与模型检查=$S5_S 主路径=$S6_S 撤销=$S7_S 撤销后启动=$S8_S 这一遍合计=$PASS_S（单位：秒）"
  PASS_SUMMARY="$PASS_SUMMARY 第$n 遍=$PASS_S"
  if [ "$V_FAILS" = "$PASS_FAILS0" ]; then ok "[$n] 这一遍通过"; OK_RUNS=$((OK_RUNS + 1)); rm -rf "$H"
  else note "[$n] 这一遍有 $((V_FAILS - PASS_FAILS0)) 条不过；现场保留在 $H（看 $R/main-path.txt、$R/launch.txt、$STEPS/ 里带 -$n 的文件）"; BAD_RUNS=$((BAD_RUNS + 1)); fi
  sleep 3
done
if [ "${STOPPED:-0}" = 1 ]; then v_abort "有一遍中途没走完（见上面的 FAIL）"; fi
verdict_label "DS-Bot $DSBOT_V × $N（repo $REPO_SHA；$os；运行目录 $RUN）"
SUMMARY="$(printf '%s' "$PASS_SUMMARY" | sed 's/^ //')"; mark "TIMES clone=$CLONE_S 秒；各遍合计（秒）：$SUMMARY；从开始到结束 $(since "$T_ALL") 秒（不含下载 AppImage）"
if [ "$OK_RUNS" = "$N" ]; then
  v_note "每一遍都走完了（通过 $OK_RUNS 遍，没通过 $((N - OK_RUNS)) 遍）"
else
  bad "有 $((N - OK_RUNS)) 遍没通过（见上面带 [n] 的 FAIL 行）"
fi
v_done
