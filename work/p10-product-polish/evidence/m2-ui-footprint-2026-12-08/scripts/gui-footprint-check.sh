#!/usr/bin/env bash
# 界面判据（走查 N04 / N10；K-010、K-011）：真图形界面里用 CDP 读页面文字并截图。
#   1 Settings → Agent presets：页面文字里没有插件的预设，也没有「Set as new task default」的卡片多出来（只剩 4 个内置）
#   2 Settings → Plugins：已安装插件那一行是 SuperAgent，描述是现在的，不再是「Watch one GitHub repository…」
#   3 Bot 详情 → Agent preset 下拉：选项里没有插件的预设（0.4.7 上是 5 个内置的：DS Bot default、Standard、PTC、Minimal、Creator；逐项打在输出里）
# 用法：gui-footprint-check.sh <试验目录> <已装仓库构建的隔离 home> [截图目录] [成员 Bot 的名字，默认 File & shell]
# 前提：这个 home 上没有在跑的 DS-Bot；试验目录里有 0.4.7 的 squashfs-root；home 里有一个成员 Bot，名字（Team 页那一行的第一行）就是第 4 个参数
#       界面按 1320×860 的屏幕摆（这里起的 Xvfb 就是这个尺寸），成员行在设置窗里横向 300–720 的位置上找。
#       （默认 File & shell——第 3 项要看它的 Agent preset 下拉；只有 Chief 和 TEAM_TOOLS 的 home 上没有，第 3 项会判不过，那不是界面的问题）。
#       结束时会优雅退出应用，并清掉启动器替它起的 Xvfb（:96；显示号上原来就有的不动）。第 32 轮改（K-058）：以前留着不关，别的判据都在复用它，泄漏看不出来。
#       中途被打断（Ctrl-C、kill、终端关掉）也一样：先优雅退出应用，再清 Xvfb（第 32 轮只读审查 A2：以前被打断时应用留着）。
#       启动器还没返回时被打断也一样：收尾从调启动器之前就挂着，只认这个 home 的应用（进程环境里 DS_BOT_HOME 指向它），别的一律不碰（第 32 轮整改复查 N1）。
#       只给脚本自己发信号（不给整个进程组）时，要等启动器自己返回（最多 60 秒）才收尾。
# 退出码：0 = 三项都过；1 = 有判据不过（含图形界面没起来、前提不成立、有截图没存下来）；143 = 被打断。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
TRIAL="$1"; H="$2"; SHOTS="${3:-$TRIAL/ui-footprint-shots}"; BOT="${4:-File & shell}"
for v in TRIAL H SHOTS; do case "${!v}" in /*) ;; *) printf -v "$v" "%s/%s" "$(pwd)" "${!v}" ;; esac; done   # 相对路径先变成绝对的：下面按环境里的 DS_BOT_HOME=$H/.ds-bot 认自己起的应用
PORT=9444; DISP=:96
mkdir -p "$SHOTS"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"   # 清 Xvfb 的函数在仓库的 scripts/lib 里（第 32 轮）
# 等页面文字出现的函数（K-073）：读页面文字之前先等那一段出现，不再等固定秒数、只读一次
. "$REPO/scripts/lib/page-wait.sh" 2>/dev/null; declare -F page_wait_text >/dev/null && declare -F page_wait_eval >/dev/null || { echo "gui-footprint-check.sh：取不到 $REPO/scripts/lib/page-wait.sh，或者里面没有 page_wait_text、page_wait_eval 函数，什么都没起（退出码 2）" >&2; exit 2; }
. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || { echo "gui-footprint-check.sh：取不到 $REPO/scripts/lib/xvfb.sh，或者里面没有 xvfb_reap_pidfile 函数（文件是空的，或者不是这一份），什么都没起（退出码 2）" >&2; exit 2; }
XVF="$SHOTS/xvfb.pid"; rm -f "$XVF"   # 启动器起了 Xvfb 才会往里写进程号；上一次跑剩下的先删掉
# 这个脚本起的应用和它的引擎：进程环境里 DS_BOT_HOME 或 DSH_HOME 指向这个 home 的那些（别的一律不碰）——和启动器、安顿脚本同一个口径
my_pids() {
  local p
  for p in $(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null) $(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' 2>/dev/null); do
    tr '\0' '\n' < "/proc/$p/environ" 2>/dev/null | grep -qxF -e "DS_BOT_HOME=$H/.ds-bot" -e "DSH_HOME=$H/.ds-bot" && printf '%s ' "$p"
  done
}
cleanup() {   # 哪条路退出都走这里（挂上 trap 之后，启动器还没返回时被打断也算）。这个 home 上还有自己的应用（没走到结尾，或者结尾那次没关掉）就先把它关掉，再清 Xvfb
  if [ -n "$(my_pids)" ]; then   # 这个 home 上还有自己的应用才去关：结尾那次 close-browser 之后通常已经没有了，没退干净就再关一次
    timeout 20 node "$HERE/close-browser.mjs" $PORT >/dev/null 2>&1
    for _ in $(seq 1 10); do [ -z "$(my_pids)" ] && break; sleep 1; done
  fi
  xvfb_reap_pidfile "$XVF" "$DISP" "$REPO"
  rm -f "${XYERR:-}"
}
trap cleanup EXIT   # 从一开始就挂：只关自己起的应用（my_pids）——起界面之前、启动器失败时都不会碰到别的 home 的应用
trap 'exit 143' INT TERM HUP   # 被打断也走 EXIT trap：应用是 setsid 起的、收不到这些信号，不在这里关就留下来了（第 32 轮只读审查 A2）
P="node $HERE/ui-probe.mjs $PORT"
FAIL=0
XVFB_PIDFILE="$XVF" bash "$HERE/gui-up.sh" "$TRIAL" "$H" "$DISP" "$PORT" "$TRIAL/gui-footprint.log" 2>"$SHOTS/gui-up.err" || { echo "R0 FAIL: GUI 没起来：$(tail -n 8 "$SHOTS/gui-up.err" | tr '\n' ' ' | cut -c1-400)"; exit 1; }
# 首启弹窗：隐私框（只在这个 home 第一次用图形界面时出现；Turn all off 会关掉并退出）与更新框（上游出了新版本时每次启动都弹，
# 检查更新是异步的，启动后几秒才出现；点 Not now）。最多等 15 秒：等到就点掉，没等到（没有新版本）就继续。
for _ in $(seq 1 30); do
  T="$($P eval 'document.body.innerText' 2>/dev/null)"
  case "$T" in *"Help improve DS Bot"*) $P click button 'Turn all off' >/dev/null 2>&1; sleep 1; continue;; esac
  case "$T" in *"is out."*) $P click button 'Not now' >/dev/null 2>&1; sleep 1; echo "dialog: update dialog dismissed (Not now)"; break;; esac
  sleep 0.5
done
# 开、关设置窗都等到为止（K-073）。原来是点左下角、sleep 1.5、点 Settings、sleep 3，关的时候 sleep 1：机器慢的时候设置窗还没开就去点下一项、
#   读 R1 了，或者还没关就去点底栏的插件图标。
#   左下角那个钮每点一次，菜单开或关一次：所以先等菜单里的 Settings 出现（最多 8 秒），没出现再点一次，最多 8 轮。
#   （原来只等 3 秒：nav-dump 那一遍点了 2 秒菜单还没出来，不宽裕——第 37 轮只读审查。）
open_settings() {
  local i
  for i in $(seq 1 8); do
    $P xy 30 827 >/dev/null
    page_wait_eval 8 "(() => [...document.querySelectorAll('button')].some(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute(\"aria-label\") || '').trim().split('\n')[0]).trim() === 'Settings') ? 'menu' : '')()" $P >/dev/null 2>&1 && break
  done
  $P click button 'Settings' >/dev/null 2>&1
  # 设置窗的左栏画出来（Team 那一项在；它的文字是「Team」加换行加角标，只比第一行）才算打开
  page_wait_eval 15 "(() => [...document.querySelectorAll('[role=dialog] nav[class*=settings-nav] button')].some(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute(\"aria-label\") || '').trim().split('\n')[0]).trim() === 'Team') ? 'yes' : '')()" $P >/dev/null 2>&1 || echo "注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）"
}
# 关：点右上角的叉（Close settings），不行就按 Esc；等到那个钮不见了才算关了（最多 15 秒）
close_settings() {
  $P click button 'Close settings' >/dev/null 2>&1 || $P eval 'document.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true}))' >/dev/null
  page_wait_eval 15 "(() => [...document.querySelectorAll('button')].some(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute(\"aria-label\") || '').trim().split('\n')[0]).trim() === 'Close settings') ? '' : 'closed')()" $P >/dev/null 2>&1 || echo "注意：15 秒内设置窗还没有关（下面照常判）"
}
# 打开设置窗的 Team 页，并等到页面标题真的是 Team。
#   （第 38 轮第六遍，K-082）以前用探针的「按文字点」：它先比整段文字，比不上再退到「包含」。左栏那一项的文字是「Team」加换行加角标，
#   整段比不上，于是退到「包含」；那一遍 Chief 给成员 Bot 起的名字是 TeamTools，侧栏里它的会话行先被命中，点过去开的是聊天页。
#   成员叫 TEAM_TOOLS、Worker、Ops 的那几遍，「包含」命中的才是左栏那一项，所以一直没露出来。
#   现在按「第一行正好是 Team」找左栏那一项的坐标再点（和 open_settings 认设置窗开没开是同一个比法）；点了页面没切过去就再点，最多三次。
goto_team() {
  local i _ XY T
  for i in 1 2 3; do
    # 只在设置窗自己的左栏里找，不到整个页面上找（第 43 轮，K-083；在 0.4.7 的真界面上实走到，证据 m34）。整个页面上「第一行正好是 Team」的可见的钮
    #   还有别处的：侧栏里叫 Team 的成员的会话行、聊天页顶上它的名字、设置窗 Overview 页上它的卡片。界面上真建得出叫「Team」的成员 Bot（New… → Create new Bot 不拦）；
    #   那时原来「取最后一个」取到的是 Overview 上那张卡片（它排在左栏那一项之后），点过去开的是那个 Bot 的详情页，不是 Team 页。
    XY="$($P eval '(() => { const all = [...document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button")].filter(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\n")[0]).trim() === "Team"); const b = all[0]; if (!b) return ""; const r = b.getBoundingClientRect(); return Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2) })()' 2>/dev/null)"
    [ -n "$XY" ] && $P xy $XY >/dev/null 2>&1
    # 成功的条件改认「设置窗的左栏把 Team 标成当前页」（aria-current="page"；0.4.7 实测：停在 Overview 上标的是 Overview，点了 Team 之后标的是 Team）。
    #   以前按「整页里可见的标题正好有一个是 Team」判：Overview 页上那一节的小标题就是 Team，侧栏里叫 Team 的成员也带一个——停在 Overview 上也算成功
    #   （实走到：成员叫 Team 时改前三次调用都回 0，落点是「Team」那个 Bot 的详情页、Team 页、详情页；另有一遍引导框没点掉、停在 Overview 上也回 0。证据 m34）。
    #   这个条件在 Team 里某个 Bot 的详情页上也成立（左栏仍标着 Team），是必要的、不是充分的：现在判得对靠的是上面找钮只在左栏里找。
    for _ in $(seq 1 10); do T="$($P eval '(() => { const cur = [...document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button[aria-current=page]")].find(e => e.getClientRects().length > 0); if (!cur) return "no"; return ((cur.innerText || cur.getAttribute("aria-label") || "").trim().split("\n")[0]).trim() === "Team" ? "team" : "no" })()' 2>/dev/null)"; [ "$T" = team ] && return 0; sleep 0.5; done
  done
  return 1
}
# 页面切过去要一点时间：等到预设页的卡片画出来（带「New task default」的那张在）再读。没等到也照常判（R1 自己看卡片数）。
open_settings; $P click button 'Skip' >/dev/null 2>&1; $P click button 'Agent presets' >/dev/null; page_wait_text 15 "New task default" $P || echo "注意：15 秒内预设页的卡片还没有画出来（下面照常判）"
R1="$($P eval '(() => { const t = document.body.innerText; return JSON.stringify({ page: t.includes("Agent presets"), hasWorkerPreset: t.includes("dsh-superagent 执行器"), hasRouterPreset: t.includes("dsh-superagent 主 Session"), hasSuperagent: t.includes("dsh-superagent"), setDefaultCards: [...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && /Set as new task default/.test(e.innerText)).length }) })()')"
SHOTS_OK=1; $P shot "$SHOTS/01-agent-presets.png" >/dev/null || { echo "截图没存下来：01-agent-presets.png（探针退出码 $?）"; SHOTS_OK=0; }
echo "R1 $R1"
# 「文字里没有插件的预设」在卡片画出来之前不算数：带「Set as new task default」的卡片至少要有一张。
#   （第一版等的是左栏就有的「Agent presets」——设置窗一开它就在，等于没等。）
R1CARDS="$(printf '%s' "$R1" | sed -n 's/.*"setDefaultCards":\([0-9]*\).*/\1/p')"
case "$R1" in *'"page":true'*'"hasSuperagent":false'*)
  if [ "${R1CARDS:-0}" -ge 1 ]; then echo "R1 OK: 预设页的文字里没有插件的预设（带「Set as new task default」的卡片 $R1CARDS 张；默认那张显示的是「New task default」）"
  else echo "R1 FAIL: 预设页的卡片还没有画出来（带「Set as new task default」的卡片 0 张）——卡片没画出来的时候文字里当然没有插件的预设，这句话不算数"; FAIL=1; fi ;;
  *) echo "R1 FAIL"; FAIL=1;;
esac
close_settings
# 插件页的标题和筛选按钮比列表先出来（PR #66 合并后回测那一遍的截图里，列表那块还是 Loading…）：等到我们那一行的描述出现再读。没等到也照常判
$P xy 75 827 >/dev/null; page_wait_text 15 "record-keeping plugin" $P || echo "注意：15 秒内 Plugins 页还没有画出我们那一行（下面照常判）"   # 底栏的插头 = Plugins
R2="$($P eval '(() => { const t = document.body.innerText.replace(/\\s+/g, " "); const i = t.indexOf("Installed plugins"); return JSON.stringify({ i, row: t.slice(i, i + 170), hasOld: t.includes("Watch one GitHub") }) })()')"
$P shot "$SHOTS/02-plugins.png" >/dev/null || { echo "截图没存下来：02-plugins.png（探针退出码 $?）"; SHOTS_OK=0; }
echo "R2 $R2"
case "$R2" in *'SuperAgent'*'record-keeping plugin'*'"hasOld":false'*) echo "R2 OK: 插件行是 SuperAgent 与现在的描述";; *) echo "R2 FAIL"; FAIL=1;; esac
close_settings
open_settings
if ! goto_team; then echo "R3 FAIL: 设置窗里没有打开 Team 页"; FAIL=1
else
  # 在已经打开的设置窗 Team 页里点那个 Bot 的那一行。不用探针的「按文字精确匹配」——那会命中侧栏里同名的会话行，把设置窗留在后面、
  # 回到聊天页；聊天页上没有 Agent preset 那一块，于是「找不到下拉」。同一个名字在 Team 页上出现两次：页签里的 chip（只有名字）和
  # 列表里的行（名字 + 模型，两行）——取后面那个。
  # 页面出错和「找不到」分开判：page_wait_eval 回 0 并且有输出才算读到；回 1 是等到上限也没有（「找不到」）；
  #   其余（探针自己退出 1 时它回 125、超时 3、no page 2……）是「页面出错」。所以先判「大于 1」，再判「不是 0、或者输出是空的」。
  #   （第 37 轮返修只改了库函数，这里还是「不是 0」：1 仍然被说成「页面出错」。复核之后给这两处补了行为测试才看到。）
  #   名字按 JSON 字面量带进表达式（带引号、反斜杠也不会弄坏它）。
  WANT="$(printf '%s' "$BOT" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))')"
  XYERR="$(mktemp)"   # 这个临时文件在 cleanup 里删（测试钉着 cleanup 必须是最后挂的那个 EXIT trap：再挂一个会把它顶掉）
  XYR="$(page_wait_eval 15 "(() => { const want = $WANT; const rows = [...document.querySelectorAll('button')].filter(e => e.getClientRects().length > 0 && e.getBoundingClientRect().x > 300 && e.getBoundingClientRect().x < 720).map(e => ({ e, lines: (e.innerText || '').split(/\n/).map(t => t.trim()).filter(Boolean) })).filter(x => x.lines.length > 1 && x.lines[0] === want); if (!rows.length) return ''; const r = rows[rows.length - 1].e.getBoundingClientRect(); return Math.round(r.x + r.width / 2) + ' ' + Math.round(r.y + r.height / 2) })()" $P 2>"$XYERR")"; XYRC=$?
  if [ "$XYRC" -gt 1 ]; then echo "R3 FAIL: 读 Team 页时页面出错：$(tail -n 2 "$XYERR" | tr '\n' ' ' | cut -c1-200)"; FAIL=1
  elif [ "$XYRC" != 0 ] || [ -z "$XYR" ]; then echo "R3 FAIL: 设置窗的 Team 页上找不到名字是「$BOT」的成员 Bot——先核对前提：这个 home 里没有这样的成员 Bot 就是前提不成立（见用法行）；有的话，就是 Team 页没把它列出来，那是界面的问题"; FAIL=1
  else $P xy $XYR >/dev/null   # 点开成员 Bot 的详情；下面读到下拉那颗钮才算（最多等 15 秒，K-073）
    XYB="$(page_wait_eval 15 "(() => { const b = [...document.querySelectorAll('button')].filter(e => e.getClientRects().length > 0 && e.getBoundingClientRect().x > 900 && /default \\((Standard)\\)|mode$/.test(e.innerText.trim())); if (!b.length) return ''; const r = b[0].getBoundingClientRect(); return Math.round(r.x + r.width / 2) + ' ' + Math.round(r.y + r.height / 2) })()" $P 2>"$XYERR")"; XYBC=$?
    if [ "$XYBC" -gt 1 ]; then echo "R3 FAIL: 读 Bot 详情时页面出错：$(tail -n 2 "$XYERR" | tr '\n' ' ' | cut -c1-200)"; FAIL=1
    elif [ "$XYBC" != 0 ] || [ -z "$XYB" ]; then echo "R3 FAIL: Bot 详情里找不到 Agent preset 下拉"; FAIL=1
    else $P xy $XYB >/dev/null   # 点开下拉；下一行等到选项画出来（最多等 15 秒，K-073）
    page_wait_eval 15 "(() => { const o = [...document.querySelectorAll('[role=option],[role=menuitem],[role=menuitemradio]')].filter(e => e.getClientRects().length > 0); return o.length ? 'open' : '' })()" $P >/dev/null 2>&1   # 等下拉的选项画出来再读
      R3="$($P eval "(() => { const o = [...document.querySelectorAll('[role=option],[role=menuitem],[role=menuitemradio]')].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || '').split('\\n')[0].trim()); return JSON.stringify({ options: o, hasOurs: o.some(t => t.includes('dsh-superagent')) }) })()" 2>"$XYERR")"; R3RC=$?
      $P shot "$SHOTS/03-bot-preset-dropdown.png" >/dev/null || { echo "截图没存下来：03-bot-preset-dropdown.png（探针退出码 $?）"; SHOTS_OK=0; }
      if [ "$R3RC" != 0 ]; then echo "R3 FAIL: 读下拉选项时页面出错：$(tail -n 2 "$XYERR" | tr '\n' ' ' | cut -c1-200)"; FAIL=1
      else
        echo "R3 $R3"
        case "$R3" in *'Creator mode'*'"hasOurs":false'*) echo "R3 OK: Bot 的预设下拉里没有插件的预设";; *) echo "R3 FAIL"; FAIL=1;; esac
      fi
    fi
  fi
fi
node "$HERE/close-browser.mjs" $PORT >/dev/null 2>&1; sleep 4   # 等它退干净；收尾只看这个 home 上还有没有自己的应用，不另记「关过没有」
echo "engines-after=$(for p in $(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' 2>/dev/null); do [ "$(ps -o comm= -p "$p" 2>/dev/null)" = node ] && echo "$p"; done | wc -l) lock=$(ls "$H/.ds-bot/bot/state.lock" 2>/dev/null | wc -l)"
if [ "$SHOTS_OK" != 1 ]; then echo "RESULT: FAIL（有截图没存下来）"; [ "$FAIL" = 0 ] && FAIL=1; else echo "RESULT: $([ $FAIL -eq 0 ] && echo PASS || echo FAIL)"; fi
exit $FAIL
