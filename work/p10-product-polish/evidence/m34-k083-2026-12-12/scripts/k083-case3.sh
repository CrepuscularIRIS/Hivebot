#!/usr/bin/env bash
# K-083 第 3 处实走（证据 m34-k083-2026-12-12）：真的在界面里建一个名字正好是「Team」的成员 Bot，
# 看 gui-footprint-check.sh 的 goto_team（原样从那份脚本里切出来，不改一个字）在三种状态下点到的是哪里——
#   c1 设置窗第一次打开（不在 Team 页）时调用；
#   c2 设置窗已经停在 Team 页、成员列表里有一行叫 Team 时再调用；
#   c3 设置窗关掉再打开之后调用（0.4.7 记不记得上一次停在哪一页，看实走）。
# 每一步都把「第一行正好是 Team 的可见的钮」按页面顺序列出来（在页面的哪一块、中心点、往上五层的祖先），记下 goto_team 取的是最后一个的哪一个、
# 那个点上是什么；调用之前、之后各读一次页面的状态（可见的标题、成员列表里的名字、是不是 Bot 的详情页）。
# 用法：DSH_LITELLM_API_KEY=… bash k083-case3.sh <试验目录> <隔离 home> <输出目录> [显示号=:96] [CDP 端口=9348] [成员名=Team]
# 前提：home 已接入、给 Chief 选过模型；这个 home 上、这台机器上都没有在跑的 DS-Bot；试验目录里有 0.4.7 的 squashfs-root。
#       home 里还没有同名的成员就建一个（New… → Create new Bot，和主路径走查用的是同一双手）；建不出来（界面不让叫这个名字，或者没建成）就照实记下原因，
#       退出码 1，后面三种状态不走。已经有了（上一遍建过）就不再建，照实记一行——同一个 home 上改前、改后各跑一遍，比的就是同一个页面。
#       设置窗第一次打开时会盖一个「Search settings 1 / 5」的引导框，它挡着点不到后面的钮：每次打开之后先点 Skip（和 gui-footprint-check.sh 一样）。
# key 只进应用进程的环境，不落文件、不打印。界面按 1320×860 起（和 gui-footprint-check.sh 一样）。
# 退出码：0 = 三种状态都走完并留下了读数（这是观察脚本，自己不下「好 / 不好」的结论，结论看读数）；1 = 没走完；2 = 用法或前提不对；3 = 没 key；143 = 被打断。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
TRIAL="${1:?用法: k083-case3.sh <试验目录> <隔离 home> <输出目录> [显示号=:96] [CDP 端口=9348] [成员名=Team]}"
H="${2:?用法: k083-case3.sh <试验目录> <隔离 home> <输出目录>}"
OUT="${3:?用法: k083-case3.sh <试验目录> <隔离 home> <输出目录>}"
DISP="${4:-:96}"; PORT="${5:-9348}"; NAME="${6:-Team}"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"
FP="$REPO/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts"
MP="$REPO/work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts"
. "$REPO/scripts/lib/page-wait.sh" 2>/dev/null; declare -F page_wait_text >/dev/null && declare -F page_wait_eval >/dev/null || { echo "k083-case3.sh：取不到 $REPO/scripts/lib/page-wait.sh（或者里面没有 page_wait_text、page_wait_eval）" >&2; exit 2; }
. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || { echo "k083-case3.sh：取不到 $REPO/scripts/lib/xvfb.sh" >&2; exit 2; }
. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || { echo "k083-case3.sh：取不到 $REPO/scripts/lib/engine-pids.sh" >&2; exit 2; }
[ -n "${DSH_LITELLM_API_KEY:-}" ] || { echo "k083-case3.sh：没有 DSH_LITELLM_API_KEY（值不打印），什么都没起（退出码 3）" >&2; exit 3; }
[ -f "$FP/gui-footprint-check.sh" ] && [ -f "$FP/ui-probe.mjs" ] && [ -f "$MP/mp-hands.mjs" ] || { echo "k083-case3.sh：这份检出里缺 m2 的 gui-footprint-check.sh、ui-probe.mjs 或 m1 的 mp-hands.mjs" >&2; exit 2; }
[ -f "$H/.ds-bot/profiles/ds-bot/.hivebot-install.json" ] || { echo "这个 home 没有安装记录（$H/.ds-bot/profiles/ds-bot/.hivebot-install.json）" >&2; exit 2; }
[ -e "$H/.ds-bot/bot/state.lock" ] && { echo "$H/.ds-bot/bot/state.lock 还在——这个 home 上有应用在跑" >&2; exit 2; }
[ -x "$TRIAL/squashfs-root/AppRun" ] || { echo "试验目录里没有 squashfs-root/AppRun：$TRIAL" >&2; exit 2; }
mkdir -p "$OUT"
mark() { printf '[%s] %s\n' "$(date +%T)" "$*"; }
NODE="${NODE:-$TRIAL/squashfs-root/resources/primary-runtime/dependencies/node/bin/node}"
hands() { "$NODE" "$MP/mp-hands.mjs" "$PORT" "$@" 2>/dev/null; }
P="node $FP/ui-probe.mjs $PORT"
app_pids() { pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null | tr '\n' ' '; }
XVFB_MINE=0; APP_UP=0
cleanup() {
  if [ "$APP_UP" = 1 ]; then
    [ -n "$(app_pids)" ] && hands close >/dev/null 2>&1
    for _ in $(seq 1 60); do [ -z "$(app_pids)" ] && [ -z "$(engine_pids)" ] && break; sleep 0.5; done
    [ -z "$(app_pids)" ] && [ -z "$(engine_pids)" ] || echo "收尾：还有应用或引擎没退干净（app: $(app_pids)| engine: $(engine_pids)）" >&2
  fi
  if [ "$XVFB_MINE" = 1 ]; then X="$(pgrep -u "$(id -u)" -f "^Xvfb $DISP( |$)")"; [ -n "$X" ] && python3 "$REPO/scripts/bot-reap" $X >/dev/null 2>&1; fi
  return 0
}
trap cleanup EXIT
trap 'exit 143' INT TERM HUP
# 三个函数原样切出来：goto_team、open_settings、close_settings（和界面判据第 7 步用的是同一段代码）
eval "$(sed -n '/^goto_team() {/,/^}/p' "$FP/gui-footprint-check.sh")"
eval "$(sed -n '/^open_settings() {/,/^}/p' "$FP/gui-footprint-check.sh")"
eval "$(sed -n '/^close_settings() {/,/^}/p' "$FP/gui-footprint-check.sh")"
declare -F goto_team >/dev/null && declare -F open_settings >/dev/null && declare -F close_settings >/dev/null || { echo "从 gui-footprint-check.sh 里切不出 goto_team、open_settings、close_settings" >&2; exit 2; }
V="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$TRIAL/squashfs-root/resources/app/package.json" 2>/dev/null)"
SHA="$(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)"
mark "base: DS-Bot $V（repo $SHA；试验目录 $TRIAL；home $H；端口 $PORT；显示号 $DISP）"
mark "goto_team 那一段的 sha256 前 16 位：$(sed -n '/^goto_team() {/,/^}/p' "$FP/gui-footprint-check.sh" | sha256sum | cut -c1-16)"
bots() { python3 -c 'import json,sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
b = d.get("bots", {})
b = list(b.values()) if isinstance(b, dict) else b
print(" ".join(sorted(str(x.get("name")) for x in b if isinstance(x, dict))))' "$H/.ds-bot/bot/state.json" 2>/dev/null; }
mark "home 里的成员：$(bots)"
case " $(bots) " in *" $NAME "*) echo "home 里已经有叫 $NAME 的成员，这一遍不再建"; CREATE=no;; *) CREATE=yes;; esac
[ -z "$(app_pids)$(engine_pids)" ] || { echo "机器上还有 DS-Bot 的应用或引擎进程在跑（app: $(app_pids)| engine: $(engine_pids)）" >&2; exit 2; }
# ---- 起界面（和 m1-main-path 的 main-path-walk.sh 第 P1 步同一段；ELECTRON_RUN_AS_NODE 照 gui-up.sh 的样子在这个进程的环境里摘掉——带着它 AppRun 就不成图形界面）
if pgrep -u "$(id -u)" -f "^Xvfb $DISP( |$)" >/dev/null; then :; else XVFB_MINE=1; ( cd "$REPO" && setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 >/dev/null 2>&1 & ); sleep 1; fi   # 在仓库根目录下起（bot-reap 只清工作目录在它白名单里的进程，同 gui-up.sh）
mkdir -p "$H/tmp" "$H/run"
( cd "$TRIAL" && env -u ELECTRON_RUN_AS_NODE -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DS_BOT_HOME="$H/.ds-bot" DS_BOT_WORKSPACE="$H/DS Bot" HOME="$H" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS="unix:path=$H/run/no-bus" DISPLAY="$DISP" DSH_LITELLM_API_KEY="$DSH_LITELLM_API_KEY" setsid nohup ./squashfs-root/AppRun --remote-debugging-port="$PORT" --no-sandbox > "$OUT/gui.log" 2>&1 < /dev/null & )
APP_UP=1
R="$(hands ready 60000)"
[ "$(printf '%s' "$R" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("ok"))' 2>/dev/null)" = True ] || { echo "60 秒内没等到团队窗口页（看 $OUT/gui.log）" >&2; exit 1; }
mark "界面起来了：$R"
sleep 6; hands dismiss >/dev/null 2>&1
for _ in $(seq 1 40); do L="$(hands page 400 | wc -m)"; [ "$L" -gt 200 ] && break; sleep 1; done
[ "$L" -gt 200 ] || { echo "Chief 的开场不在页面上（文字只有 $L 个字符）" >&2; exit 1; }
if [ "$CREATE" = yes ]; then
  # ---- 建成员：名字就叫 NAME（New… → Create new Bot，和主路径走查用的是同一双手）
  R="$(hands newbot "$NAME" "记录验收结果" 30000)"
  mark "newbot $NAME：$R"
  sleep 2
  B="$(bots)"; mark "home 里的成员：$B"
  case " $B " in *" $NAME "*) ;; *) echo "没建出叫 $NAME 的成员 Bot（界面上回的是上面那一段）——第 3 处的前提在 0.4.7 上成不成立，看这一段；三种状态没有走" >&2; exit 1;; esac
fi
hands settle 60000 >/dev/null 2>&1   # 刚建的成员会先开口说一句它的职责；等它说完再动设置窗
# ---- 页面表达式（NAME 按 JSON 字面量带进表达式）
NQ="$(printf '%s' "$NAME" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))')"
CANDS='(() => { const NAME = '"$NQ"'; const L = e => (e.innerText || e.getAttribute("aria-label") || "").trim().split("\n")[0].trim()
  const zone = r => r.x < 115 ? "sidebar" : r.x < 330 ? "dialog-left" : "dialog-content"
  const anc = e => { const a = []; let n = e.parentElement; for (let i = 0; i < 5 && n && n !== document.body; i++, n = n.parentElement) a.push(n.tagName.toLowerCase() + (n.getAttribute("role") ? "[role=" + n.getAttribute("role") + "]" : "") + (typeof n.className === "string" && n.className.trim() ? "." + n.className.trim().split(/\s+/).slice(0, 2).join(".") : "")); return a.join(" < ") }
  const all = [...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && L(e) === NAME)
  return JSON.stringify({ n: all.length, c: all.map((e, i) => { const r = e.getBoundingClientRect(); return { i, zone: zone(r), x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), lines: (e.innerText || "").split("\n").map(s => s.trim()).filter(Boolean).slice(0, 3), anc: anc(e) } }) }) })()'
LASTPT='(() => { const NAME = '"$NQ"'; const all = [...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\n")[0]).trim() === NAME); const b = all[all.length - 1]; if (!b) return JSON.stringify({ pick: "none" }); const r = b.getBoundingClientRect(); const x = Math.round(r.x + r.width / 2), y = Math.round(r.y + r.height / 2); const e = document.elementFromPoint(x, y); return JSON.stringify({ pick: "last", x, y, here: e ? (e.innerText || "").trim().split("\n").map(s => s.trim()).filter(Boolean).slice(0, 2).join(" / ") : "none" }) })()'
STATE='(() => { const vis = e => e.getClientRects().length > 0; const T = e => (e.innerText || "").trim()
  const d = document.querySelector("[role=dialog]")
  const heads = d ? [...d.querySelectorAll("h1,h2,h3")].filter(vis).map(T).filter(Boolean).map(s => s.split("\n")[0]).slice(0, 8) : []
  const cur = [...document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button[aria-current=page]")].find(vis)
  const page = cur ? (cur.innerText || cur.getAttribute("aria-label") || "").trim().split("\n")[0].trim() : ""      // 设置窗的左栏把哪一页标成当前页（0.4.7 实测：aria-current="page"）
  const rows = [...document.querySelectorAll("button")].filter(e => vis(e) && e.getBoundingClientRect().x > 300 && e.getBoundingClientRect().x < 720).map(e => (e.innerText || "").split("\n").map(s => s.trim()).filter(Boolean)).filter(l => l.length > 1).map(l => l[0])
  const t = document.body.innerText
  return JSON.stringify({ page, teamHead: heads.includes("Team"), heads, memberRows: rows, botDetail: t.includes("Agent preset"), dialogOpen: [...document.querySelectorAll("button")].some(e => vis(e) && ((e.getAttribute("aria-label") || "").trim() === "Close settings" || T(e).split("\n")[0] === "Close settings")) }) })()'
peek() { echo "$1 $($P eval "$STATE" 2>/dev/null)"; }
call_goto() {   # call_goto <标签>：列候选、看最后一个的中心点上是什么、调用前后各读一次状态
  echo "cands.$1 $($P eval "$CANDS" 2>/dev/null)"
  echo "lastpoint.$1 $($P eval "$LASTPT" 2>/dev/null)"
  peek "before.$1"
  if goto_team; then echo "goto.$1 rc=0"; else echo "goto.$1 rc=1"; fi
  peek "after.$1"
  node "$FP/ui-probe.mjs" "$PORT" shot "$OUT/$1.png" >/dev/null 2>&1 || echo "截图没存下来：$1.png"
}
# ---- c1：设置窗第一次打开
open_settings
node "$FP/ui-probe.mjs" "$PORT" click button 'Skip' >/dev/null 2>&1 && echo "tour: 引导框点了 Skip"
peek open1
call_goto c1
# ---- c2：设置窗已经停在 Team 页，再调用一次
call_goto c2
# ---- c3：关掉再打开
close_settings
peek closed
open_settings
node "$FP/ui-probe.mjs" "$PORT" click button 'Skip' >/dev/null 2>&1 && echo "tour: 引导框又出来了，点了 Skip"
peek open2
call_goto c3
hands close >/dev/null 2>&1
mark "done：读数在上面；截图在 $OUT"
exit 0
