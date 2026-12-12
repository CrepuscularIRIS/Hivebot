#!/usr/bin/env bash
# AC-1 安装段的实走（Linux x64）：照 scripts/dsbot-provision/README.md 从「准备」走到第 5 步（外加第 8 步的 model-check），
# 逐条只跑 README 里写的命令，计时并断言。模拟一台干净机器：全新 HOME、PATH 里没有 node / pnpm、不继承 DSH_*、没有 DBus、自己的 Xvfb。
# 界面上的点击由 cdp.mjs 代替人手（只点 README 让点的按钮）；启动时多带的 --remote-debugging-port 是测试员的仪器，不是 README 的步骤。
# 退出这一步：带托盘的桌面上要点托盘菜单的 Quit DS Bot；Xvfb 里没有托盘，用 Browser.close 代替（同一个 app.quit()）。
# 用法：DSH_LITELLM_API_KEY=<你自己的 key> bash ac1-walk.sh <运行目录> <已下载的 DS-Bot AppImage（验证过的版本见 scripts/dsbot-provision/verified-versions.txt）>
#       AppImage 由使用者自己从上游下载，不计时；可选：HIVEBOT_REPO=<开发机上的仓库>（收尾时用它的 scripts/bot-reap 清 Xvfb）
#       仓库从哪里 clone：默认是公开仓库 https://github.com/CrepuscularIRIS/Hivebot（README「准备」一步写的地址）。要测某一个提交时设
#       AC1_CLONE_URL=<被测检出的路径>——除了 clone 的地址，其余命令和 README 相同。输出里写 clone 的来源（怎么称呼见 scripts/lib/clone-source.sh）：
#       本地检出（不写路径，可能是个人目录）；地址原样；带着用户名或令牌的、后面带着 ? 或 # 的地址不写（第 38 轮，K-075：以前写死公开地址，
#       合并前跑的清单测不到被测的提交）。clone 失败时 git 的报错里带着地址：地址不进输出的那几种，不收它的报错，改收一句；
#       地址本来可以写、可报错里出现了带着用户名、令牌、查询串或片段的地址（服务器把它重定向过去的，K-085），也不收。
# 退出码：0 全过；1 有判据不过；2 这份检出里没有等窗口的函数（scripts/lib/wait-window.sh），或者没有称呼 clone 地址的函数（scripts/lib/clone-source.sh），什么都没起；3 缺 key / 缺文件；4 起不来、被中止（不能当通过）。RESULT 行写明被测的 DS-Bot 版本和仓库提交。
set -u
export AC1="${1:?用法: ac1-walk.sh <运行目录> <已下载的 DS-Bot AppImage>}"
SRC="${2:?用法: ac1-walk.sh <运行目录> <已下载的 DS-Bot AppImage>}"
[ -f "$SRC" ] || { echo "FAIL: 找不到 AppImage：$SRC"; exit 3; }
[ -n "${DSH_LITELLM_API_KEY:-}" ] || { echo "FAIL: 缺 key——先 export DSH_LITELLM_API_KEY（README 第 2 步方法 B 的 read -rs）；不打印" >&2; exit 3; }   # 以前用 ${VAR:?}，实际退出码是 1，和头注释写的 3 不一致（第 29 轮验收指出）
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/ac1-lib.sh"
rm -rf "$SIM_HOME"; mkdir -p "$SIM_HOME/tmp" "$SIM_HOME/run"; rm -f "$LOG"
[ -n "$APP_SHA" ] || { echo "FAIL: 我不认识这个文件名（$APP）：验证过的版本我才知道 sha256（教程「准备」一节）" >&2; exit 3; }
cp "$SRC" "$SIM_HOME/$APP"
DONE=0
cleanup() {
  hands close >/dev/null 2>&1 || true; wait_gone >/dev/null 2>&1 || true
  if [ -n "${XVFB_PID:-}" ] && kill -0 "$XVFB_PID" 2>/dev/null; then
    if [ -x "${HIVEBOT_REPO:-/nonexistent}/scripts/bot-reap" ]; then python3 "$HIVEBOT_REPO/scripts/bot-reap" "$XVFB_PID" >/dev/null 2>&1 || kill "$XVFB_PID" 2>/dev/null || true
    else kill "$XVFB_PID" 2>/dev/null || true; fi
  fi
}
trap cleanup EXIT
pgrep -f "[X]vfb $DISP " >/dev/null || { setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 >/dev/null 2>&1 & sleep 1; }
XVFB_PID="$(pgrep -f "[X]vfb $DISP " | head -n 1)"
date +%s.%N > "$T0_FILE"
os="$(. /etc/os-release; echo "$PRETTY_NAME")"

AC1_CLONE_URL="${AC1_CLONE_URL:-https://github.com/CrepuscularIRIS/Hivebot}"   # 要测某个提交时指到本地的检出（K-075）；默认还是 README 里写的公开地址
CLONE_KIND="$(clone_kind "$AC1_CLONE_URL")"   # 输出里只写这个，不写地址本身（三份脚本共用的那一份判断在 scripts/lib/clone-source.sh）
mark "S0.1 准备：git clone（$os；clone 来源：$CLONE_KIND）"
T=$(now)
user 'cd "$HOME" && git clone "$1" Hivebot && cd Hivebot' _ "$AC1_CLONE_URL" > "$STEPS/00-clone.txt" 2>&1; rc=$?   # 目录名固定叫 Hivebot（clone 本地路径时默认名字不是它）；地址当参数传，带空格也不会被切碎
[ "$rc" = 0 ] || { [ "$CLONE_KIND" = "$AC1_CLONE_URL" ] && clone_stderr_safe "$STEPS/00-clone.txt"; } || clone_failed_note "$rc" "$CLONE_KIND" > "$STEPS/00-clone.txt"   # 失败了，而地址不进输出：git 的报错里带着地址（路径、查询串里的令牌），不收，改收一句
CLONE_S=$(since "$T")
[ "$rc" = 0 ] && pass "W1a git clone 成功（$CLONE_S 秒）" || bad "W1a git clone rc=$rc"
REPO_SHA="$(user 'cd "$HOME/Hivebot" && git log --format=%h -1' 2>/dev/null)"
T=$(now); mark 'S0.2 chmod +x，在下载目录里核对 sha256'
user 'cd "$HOME" && chmod +x "$HOME/'"$APP"'" && echo "'"$APP_SHA"'  '"$APP"'" | sha256sum -c' > "$STEPS/01-appimage.txt" 2>&1; rc=$?
if [ "$rc" = 0 ] && grep -q ': OK' "$STEPS/01-appimage.txt"; then pass 'W1b sha256 对得上'; else bad "W1b sha256 rc=$rc：$(tail -n 2 "$STEPS/01-appimage.txt" | tr '\n' ' ' | cut -c1-120)"; fi

mark 'S1.1 第 1 步："$APPIMAGE" 首启一次'
T=$(now)
user 'cd "$HOME/Hivebot" && setsid nohup "$HOME/'"$APP"'" --remote-debugging-port='"$CDP_PORT"' > "'"$STEPS"'/02a-launch-appimage.txt" 2>&1 < /dev/null & sleep 1; echo launched'
# 有意的宽条件：这一步判的是「AppImage 到底起没起」（装了 FUSE 的机器直接运行那条路）——启动窗口出来就算，不连探针；它不等于团队窗口页好了。
UP=0; HOW=直接运行; if wait_any_page "$CDP_PORT" 8; then UP=1; fi
LAUNCHER=''
if [ "$UP" = 1 ]; then
  LAUNCHER='$HOME/'"$APP"; pass 'W2a 直接启动 AppImage 就出了窗口（这台机器有 FUSE）'
else
  FIRST="$(grep -m1 -v '^$' "$STEPS/02a-launch-appimage.txt" | cut -c1-80)"
  note "AppImage 直接启动没出窗口，第一行输出：$FIRST"
  if grep -q 'require FUSE' "$STEPS/02a-launch-appimage.txt"; then
    mark 'S1.1b 按 README 排障「系统缺 FUSE」：在下载目录里解包一次，之后用 squashfs-root/AppRun 启动'
    T=$(now)
    user 'cd "$HOME" && "./'"$APP"'" --appimage-extract > /dev/null 2>&1; echo "extract rc=$?"' | tee "$STEPS/02b-extract.txt"
    note "解包用时 $(since "$T") 秒，占盘 $(du -sh "$SIM_HOME/squashfs-root" | cut -f1)"
    LAUNCHER='$HOME/squashfs-root/AppRun'; HOW=解包后
  else
    bad "W2a 启动失败，而且不是缺 FUSE：$(tail -n 4 "$STEPS/02a-launch-appimage.txt" | tr '\n' ' ' | cut -c1-200)"
  fi
fi
if [ -n "$LAUNCHER" ]; then
  if [ "$UP" != 1 ]; then
    T=$(now)
    user 'cd "$HOME/Hivebot" && setsid nohup "'"$LAUNCHER"'" --remote-debugging-port='"$CDP_PORT"' > "'"$STEPS"'/02c-launch-appimage.txt" 2>&1 < /dev/null & sleep 1; echo launched'
    wait_pages && UP=1 || UP=0
  fi
  if [ "$UP" = 1 ]; then
    if [ "$HOW" = 解包后 ]; then pass "W2b 首启后窗口出来了（解包后用 AppRun 启动到团队窗口页 $(since "$T") 秒）"
    else pass "W2b 首启后窗口出来了（直接运行 AppImage，$(since "$T") 秒后有窗口——这里量的是启动窗口出来，没等团队窗口页；量团队窗口页的是下面的 W5a）"; fi
    sleep 5
    r="$(hands click - 'Not now')"; case "$r" in *'clicked: Not now'*) note '更新对话框：点了 Not now（焦点原来在 Download 上）';; esac
    r="$(hands click - 'Turn all off')"; case "$r" in *'clicked: Turn all off'*) pass 'W2c 隐私框：点了 Turn all off（对话框自己关了）';; *) note "隐私框：$r";; esac
    sleep 1; shot 01-first-screen.png
    if hands text - 3000 | grep -q 'Pick a model and Chief can start'; then pass 'W2d 首屏是「还没有模型」的样子'; else note "首屏文字：$(hands text - 300 | tr '\n' '/' | cut -c1-160)"; fi
    hands eval - 'window.close(); "close requested"' >/dev/null 2>&1 || true
    sleep 3
    if [ -n "$(app_pids)" ]; then note '关窗口不等于退出：窗口关掉后应用和引擎都还在运行（上游设计：留在托盘里）'; else note '关窗口后应用就退出了'; fi
    mark 'S1.2 完全退出（托盘菜单 Quit DS Bot；这里用 Browser.close 代替）'
    hands close; wait_gone && pass 'W2e 退出后应用进程 0、引擎 0' || bad "W2e 退出后还有进程：app=[$(app_pids)] engine=[$(engine_pids)]"
    sleep 1
    user 'ls "$HOME/.ds-bot/profiles/ds-bot"/{package.json,pnpm-workspace.yaml,cordis.patch.yml}' > "$STEPS/02d-skeleton.txt" 2>&1; rc=$?
    if [ "$rc" = 0 ] && [ "$(wc -l < "$STEPS/02d-skeleton.txt")" = 3 ]; then pass 'W2f 第 1 步的 ls：profile 骨架三个文件都在'; else bad "W2f profile 骨架 rc=$rc：$(tr '\n' ' ' < "$STEPS/02d-skeleton.txt" | cut -c1-160)"; fi
    if [ -e "$SIM_HOME/.ds-bot/bot/state.lock" ]; then bad 'W2g 退出后 state.lock 还在'; else pass 'W2g 退出后没有 state.lock'; fi
  else
    bad "W2b 启动后 60 秒内没有窗口页：$(tail -n 3 "$STEPS"/02c-launch-appimage.txt 2>/dev/null | tr '\n' ' ' | cut -c1-200)"
  fi
fi
[ -n "$LAUNCHER" ] && [ "$UP" = 1 ] || { mark 'ABORTED：应用起不来，后面的步骤没法走'; DONE=1; exit 4; }

mark 'S2 第 2 步：key 用方法 B（同一个终端里 export；本脚本从环境继承，不打印）'

mark 'S3 第 3 步：provision.sh "$HOME" --appimage "$APPIMAGE"（首次安装含构建插件）'
T=$(now)
user 'cd "$HOME/Hivebot" && scripts/dsbot-provision/provision.sh "$HOME" --appimage "$HOME/'"$APP"'"' > "$STEPS/03-provision.txt" 2>&1; rc=$?
PROV_S=$(since "$T")
DSBOT_V="$(sed -n 's/^  version: DS-Bot \([^ （]*\).*/\1/p' "$STEPS/03-provision.txt" | head -n 1)"
if [ "$rc" = 0 ] && grep -q 'version: DS-Bot .*（验证过）' "$STEPS/03-provision.txt" && grep -q '^  plugin:' "$STEPS/03-provision.txt"; then
  if grep -q 'building superagent' "$STEPS/03-provision.txt"; then BUILT=含构建插件; else BUILT=不用构建; fi
  pass "W4 安装成功（$PROV_S 秒；$BUILT）"
else
  bad "W4 安装 rc=$rc：$(tail -n 3 "$STEPS/03-provision.txt" | tr '\n' ' ' | cut -c1-200)"
fi

mark 'S4 第 4 步：同一个终端启动，给 Chief 选模型'
T=$(now)
user 'cd "$HOME/Hivebot" && setsid nohup "'"$LAUNCHER"'" --remote-debugging-port='"$CDP_PORT"' > "'"$STEPS"'/04-launch.log" 2>&1 < /dev/null & sleep 1; echo launched'
if wait_pages; then pass "W5a 启动到窗口页 $(since "$T") 秒"; else bad 'W5a 60 秒内没有窗口页'; fi
sleep 4
SELF="$(user 'for p in $(pgrep -f "resources/app/src/host[.]mjs"); do tr "\0" "\n" < /proc/$p/environ | grep -c "^DSH_LITELLM_API_KEY="; done' 2>&1 | tr '\n' ' ')"
if [ "$SELF" = '1 ' ]; then pass 'W5b 第 2 步的自检：引擎输出 1（变量传到了）'; else bad "W5b 自检输出是「$SELF」（应为每个引擎一行 1）"; fi
hands click - 'Not now' >/dev/null 2>&1 || true; sleep 1
if hands text - 3000 | grep -q 'glm-5.3-flash'; then pass 'W6a 首屏有「LiteLLM (local)」分组和 glm-5.3-flash 按钮'; else bad "W6a 首屏没有模型按钮：$(hands text - 600 | tr '\n' '/' | cut -c1-200)"; fi
shot 02-first-screen-with-key.png
T=$(now)
r="$(hands click - 'glm-5.3-flash')"; case "$r" in *'clicked:'*) mark "  ..   点了 glm-5.3-flash，等开场";; *) bad "W6b 点不到 glm-5.3-flash：$r";; esac
OPEN_S=''
for i in $(seq 1 120); do
  TXT="$(hands text - 4000)"
  if ! printf '%s' "$TXT" | grep -q 'Pick a model for me first' && [ "$(printf '%s' "$TXT" | wc -m)" -gt 200 ]; then OPEN_S=$(since "$T"); break; fi
  sleep 0.5
done
if [ -n "$OPEN_S" ]; then pass "W6b 点了模型之后 $OPEN_S 秒出开场"; else bad 'W6b 60 秒内没出开场'; fi
sleep 2; shot 03-chief-opening.png
hands text - 3000 > "$STEPS/04-opening-text.txt"

mark 'S5 第 5 步：DSBOT_HOME="$HOME" scripts/health-check.sh'
user 'cd "$HOME/Hivebot" && DSBOT_HOME="$HOME" scripts/health-check.sh' > "$STEPS/05-health-check.txt" 2>&1; rc=$?
RES="$(grep '^RESULT:' "$STEPS/05-health-check.txt" | tail -n 1)"
if [ "$rc" = 0 ] && printf '%s' "$RES" | grep -q 'SuperAgent 就绪'; then pass "W7 $RES"; else bad "W7 health-check rc=$rc：$RES"; fi

mark 'S8 第 8 步：scripts/model-check.sh（key 在环境里）'
user 'cd "$HOME/Hivebot" && scripts/model-check.sh' > "$STEPS/08-model-check.txt" 2>&1; rc=$?
RES="$(grep '^RESULT:' "$STEPS/08-model-check.txt" | tail -n 1)"
if [ "$rc" = 0 ]; then pass "W8 $RES"; else bad "W8 model-check rc=$rc：$RES"; fi

mark '收尾：退出应用'
hands close; wait_gone && pass 'W9 退出后应用进程 0、引擎 0' || bad 'W9 退出后还有进程'
if [ -e "$SIM_HOME/.ds-bot/bot/state.lock" ]; then bad 'W9 退出后 state.lock 还在'; fi
TOTAL_S=$(since "$(cat "$T0_FILE")")
if [ -z "$TOTAL_S" ] || [ "$TOTAL_S" = 0 ]; then bad 'W10 计时函数没有给出合计用时（这份输出不能当计时证据）'; fi
[ -n "$DSBOT_V" ] || DSBOT_V='（没读到版本）'
mark "TIMES clone=$CLONE_S 秒  provision=$PROV_S 秒  出开场=$OPEN_S 秒  从 clone 到 SuperAgent 就绪合计=$TOTAL_S 秒（不含下载 AppImage；含测试员看界面的几秒）"
DONE=1
if [ "$FAILS" = 0 ]; then mark "RESULT: PASS on DS-Bot $DSBOT_V（repo $REPO_SHA；$os；运行目录 $AC1；clone 来源：$CLONE_KIND）"; exit 0; fi
mark "RESULT: FAIL ($FAILS) on DS-Bot $DSBOT_V（repo $REPO_SHA；$os；运行目录 $AC1；clone 来源：$CLONE_KIND）"; exit 1
