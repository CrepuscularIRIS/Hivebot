#!/usr/bin/env bash
# plugin-visibility-check.sh —— 「插件做的事在界面上看得见」的判据（p10 第 28 轮，AC-3 / K-013）。
#
# 为什么要有它：DS-Bot 0.4.7 起的窗口不是 DSH Web 的前端，插件给 DSH Web 写的面板（package.json 的 dsh.client）在那里整块不加载，
# 界面上一直看不到插件。第 28 轮按 DS-Bot 自己的约定（package.json 的 dsBot.ui + 一个 ESM 入口）加了一个只读的「SuperAgent 记账」
# 侧栏条目与面板。这份判据在真图形界面里核对：
#   V0 团队窗口的 state 读得到（Chief 在、编排面在）
#   V1 界面插件清单里有 SuperAgent；运行器把它跑起来了（active、没有错误）
#   V2 侧栏有「SuperAgent 记账」条目；点开有面板，面板里有标题、自我说明、「最近记下的」
#   V3 改一次状态，界面跟着变：给 Chief 说一句话之后，面板里「24 小时内记下的条数」多 1，且新的一句出现在列表最前面
#   收尾：应用 0、引擎 0、自己起的 Xvfb 已清
# 用法：plugin-visibility-check.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径>
#   home 要已装仓库构建的插件、并且 Chief 已有模型（fresh-boot.sh 跑完的 home-fresh 就是）；不要指向真实的 ~/.ds-bot。
#   环境变量：DSH_LITELLM_API_KEY（只进进程环境，不落文件、不打印）；HIVEBOT_REPO（默认本仓库）；DSBOT_EXPECT_BASE（换基线时放行）。
# 结论行与退出码由 scripts/lib/verdict.sh 出。最后一行 RESULT: PASS（或 FAIL (n) / INCOMPLETE / ABORTED / REFUSED）on DS-Bot <版本>（repo …；试验目录 …）。
# 退出码：0 通过；1 有判据不过或基线不符；2 用法不对；3 没 key；4 没跑完。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/.." && pwd)}"
T=""; H=""; CDP=""; SHOTS=""; DISP=""; XVFB_PIDFILE=""   # 收尾函数在拒绝路径上也会被调到：先给空值
row() { printf '%s\n' "$*"; }
ok()  { if [ "$#" = 2 ]; then v_ok "$1" "$2"; else v_ok - "$*"; fi; }
bad() { if [ "$#" = 2 ]; then v_fail "$1" "$2"; else v_fail - "$*"; fi; }
jget() { python3 -c 'import json,sys; v=json.load(sys.stdin); print(eval(sys.argv[1]))' "$2" 2>/dev/null; }
cleanup() {   # 由 verdict.sh 的 EXIT trap 调一次：关界面、等退出、清自己起的 Xvfb。不判对错、不 exit。
  if [ -n "$CDP" ]; then timeout 20 node "$REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/close-browser.mjs" "$CDP" >/dev/null 2>&1; fi   # 收尾早于 CLOSE 赋值的路径上这里用字面路径
  for _ in $(seq 1 20); do [ "$(apps)" = 0 ] && break; sleep 1; done
  if [ -n "$XVFB_PIDFILE" ] && [ -f "$XVFB_PIDFILE" ]; then X="$(head -n 1 "$XVFB_PIDFILE" 2>/dev/null)"
    case "$X" in ''|*[!0-9]*) ;; *) [ "$(ps -o cmd= -p "$X" 2>/dev/null)" = "Xvfb $DISP -screen 0 1320x860x24" ] && python3 "$REPO/scripts/bot-reap" "$X" >/dev/null 2>&1 ;; esac
  fi
  printf 'after-close: app=%s engines=%s\n' "$(apps)" "$(engines)" >&2
  return 0
}
apps() { pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null | wc -l; }   # 认应用进程看命令行的开头（按子串认会把跑测试的外壳数进去）
engines() { runtime_engine_pids_on "$H" 2>/dev/null | wc -l; }
. "$REPO/scripts/lib/verdict.sh" || { printf '找不到 %s/scripts/lib/verdict.sh：按「前提不成立」退出（退出码 2）。HIVEBOT_REPO 指对了吗？\n' "$REPO" >&2; exit 2; }
source "$REPO/scripts/dsbot-provision/runtime.sh" || { printf '找不到 %s/scripts/dsbot-provision/runtime.sh：按「前提不成立」退出（退出码 2）。\n' "$REPO" >&2; exit 2; }
verdict_init "插件可见性"; verdict_cleanup cleanup
if [ $# != 2 ]; then printf '用法：plugin-visibility-check.sh <试验目录> <隔离 home 绝对路径>\n' >&2; v_refuse 2 "参数要 2 个，收到 $# 个"; fi
T="$1"; H="$2"
for v in T H; do case "${!v}" in /*) ;; *) printf -v "$v" "%s/%s" "$(pwd)" "${!v}" ;; esac; done
case "$H/" in "$HOME/"*) v_refuse 2 "不要指向真实的 home：$H";; esac
[ -n "${DSH_LITELLM_API_KEY:-}" ] || { printf '没有 DSH_LITELLM_API_KEY：从你自己的网关取一个 key 放进环境变量再跑（不读任何文件）。\n' >&2; v_refuse 3 "没有 key"; }
GUI="$REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/gui-up.sh"
PROBE_MJS="$REPO/work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts/fault-probe.mjs"
GH="$REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs"
CLOSE="$REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/close-browser.mjs"
for f in "$GUI" "$PROBE_MJS" "$GH" "$CLOSE"; do [ -f "$f" ] || v_refuse 2 "找不到 $f"; done
BASE_V="$(grep -vE '^[[:space:]]*(#|$)' "$VERIFIED_FILE" 2>/dev/null | tail -n 1)"
APP_V="$(dsbot_version "$T/squashfs-root/resources/app")"
EXPECT_V="${DSBOT_EXPECT_BASE:-$BASE_V}"
verdict_label "DS-Bot ${APP_V:-读不到}（repo $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)；试验目录 $T）"
echo "base: DS-Bot ${APP_V:-读不到}（基线 ${BASE_V:-读不到}；home=$H）"
[ -d "$T/squashfs-root/resources/app" ] || v_refuse 2 "试验目录里没有 squashfs-root：$T"
[ -d "$H/.ds-bot" ] || v_refuse 2 "这个 home 里没有 .ds-bot（先跑一遍 fresh-boot.sh）：$H"
[ -n "$APP_V" ] && [ "$APP_V" = "$EXPECT_V" ] || v_refuse 1 "这份判据要跑在 DS-Bot ${EXPECT_V:-读不到} 上，试验目录里的是 ${APP_V:-读不到}——换了版本的结论不作数。"
[ "$(apps)" = 0 ] || v_refuse 2 "有 DS-Bot 正在跑（$(apps) 个应用进程）——先完全退出再跑，判据要自己起界面。"
grep -q '"dsBot"' "$H/.ds-bot/superagent-src/package.json" 2>/dev/null || v_refuse 2 "这个 home 里装的插件没有桌面入口（package.json 里没有 dsBot.ui）：先重装一次。$H/.ds-bot/superagent-src"
SHOTS="$T/vis-shots"; rm -rf "$SHOTS"; mkdir -p "$SHOTS"
CDP=9496
used="$(pgrep -af '^Xvfb :9[1-8] ' 2>/dev/null | awk '{print $3}' | tr -d ':' | tr '\n' ' ')"
for n in 91 92 93 94 95 96 97 98; do case " $used " in *" $n "*) ;; *) DISP=":$n"; break;; esac; done
XVFB_PIDFILE="$SHOTS/xvfb.pid"
XVFB_PIDFILE="$XVFB_PIDFILE" bash "$GUI" "$T" "$H" "$DISP" "$CDP" "$SHOTS/gui.log" > "$SHOTS/gui-up.out" 2>&1 || v_abort "图形界面没起来（看 $SHOTS/gui-up.out）"
PROBE() { timeout 150 node "$PROBE_MJS" "$CDP" "$@" 2>/dev/null; }
EV() { timeout 30 node "$GH" "$CDP" eval - "$1" 2>/dev/null | sed -n 's/^\[[^]]*\] //p'; }   # gh.mjs 的输出是「[页面标签] 值」：去掉标签，值原样保留（可能是 JSON，也可能是普通文字）
row "V0 gui up (cdp $CDP, $DISP); dialogs: $(PROBE dismiss 2>/dev/null)"; sleep 2
S="$(PROBE state)"; case "$S" in '{'*'"chief"'*) ok V0 "团队窗口的 state 读到了";; *) bad V0 "读不到团队窗口的 state：$S"; v_abort "读不到 state";; esac
# V1 约定与加载
M="$(EV '(async () => { const r = await fetch("/api/ui-plugins/manifest"); const j = await r.json(); return JSON.stringify((j.plugins || []).map(p => ({ id: p.id, name: p.name }))) })()')"
case "$M" in *dsh-superagent*) ok V1a "界面插件清单里有 SuperAgent（$M）";; *) bad V1a "界面插件清单里没有 SuperAgent：$M";; esac
R="$(EV 'JSON.stringify((globalThis.dsBotPlugins && globalThis.dsBotPlugins.getSnapshot ? globalThis.dsBotPlugins.getSnapshot() : []).filter(p => /dsh-superagent/.test(p.id)).map(p => ({ id: p.id, status: p.status, error: p.error })))')"
case "$R" in *'"status":"active"'*'"error":null'*) ok V1b "运行器把它跑起来了（active、没有错误）";; *) bad V1b "运行器没有把它跑起来：$R";; esac
# V2 侧栏条目与面板
ROW="$(EV '(() => { const b = [...document.querySelectorAll("button.bt-row")].find(x => /SuperAgent/.test(x.getAttribute("aria-label") || "")); return b ? JSON.stringify({ label: b.getAttribute("aria-label"), x: Math.round(b.getBoundingClientRect().left + b.getBoundingClientRect().width / 2), y: Math.round(b.getBoundingClientRect().top + b.getBoundingClientRect().height / 2) }) : "" })()')"
case "$ROW" in '{'*'label'*) ok V2a "侧栏有「$(printf '%s' "$ROW" | jget - 'v["label"]')」条目";; *) bad V2a "侧栏没有 SuperAgent 条目：$ROW";; esac
P=""
if [ -n "$ROW" ]; then
  timeout 30 node "$GH" "$CDP" click - "$(printf '%s' "$ROW" | jget - 'v["label"]')" >/dev/null 2>&1 || EV '(() => { const b = [...document.querySelectorAll("button.bt-row")].find(x => /SuperAgent/.test(x.getAttribute("aria-label") || "")); if (b) b.click(); return !!b })()' >/dev/null; sleep 3
  P="$(EV '(() => { const p = document.querySelector(".sa-ledger"); if (!p) return ""; return JSON.stringify({ title: (p.querySelector("h3") || {}).innerText || "", intro: p.innerText.includes("不替 Chief 派活"), recent: p.innerText.includes("最近记下的") }) })()')"
fi
case "$P" in '{'*'"title":"SuperAgent 记账"'*'"intro":true'*'"recent":true'*) ok V2b "点开有面板：标题、自我说明、「最近记下的」都在";; *) bad V2b "点开条目后没有面板或缺内容：$P";; esac
timeout 30 node "$GH" "$CDP" shot - "$SHOTS/01-panel.png" >/dev/null 2>&1
# V3 改一次状态，界面跟着变
count() { EV '(() => { const p = document.querySelector(".sa-ledger"); if (!p) return ""; const n = [...p.querySelectorAll("span")].find(d => d.children.length === 0 && /^[0-9]+$/.test((d.textContent || "").trim()) && ((d.nextElementSibling || {}).textContent || "").trim() === "24 小时内记下的条数"); return n ? n.textContent.trim() : "" })()'; }
first() { EV '(() => { const p = document.querySelector(".sa-ledger"); if (!p) return ""; const li = p.querySelector("li"); return li ? li.innerText.slice(0, 80) : "" })()'; }
N0="$(count)"; F0="$(first)"
[ -n "$N0" ] || bad V3a "面板里读不到「24 小时内记下的条数」"
MSG="visibility-check $(date +%H%M%S)：Reply with exactly the word PONG and nothing else. Do not use any tools."
PROBE wait-idle 120000 >/dev/null 2>&1 || bad V3b "Chief 120 秒内没空下来"
CHIEF="$(printf '%s' "$S" | jget - 'v["chief"]')"; TURN="$(printf '%s' "$S" | jget - 'v["turn"]')"
PROBE send "$CHIEF" "$MSG" >/dev/null 2>&1 || bad V3c "给 Chief 发消息失败"
R="$(PROBE wait-reply "$TURN" 60000)"
case "$R" in timeout) bad V3d "Chief 60 秒内没回话（$R）";; *) ok V3d "给 Chief 发了一句，它回了";; esac
N1=""; F1=""
for _ in $(seq 1 25); do N1="$(count)"; F1="$(first)"; case "$F1" in *visibility-check*) break;; esac; sleep 1; done
if [ -n "$N0" ] && [ "$N1" = "$((N0 + 1))" ]; then ok V3 "改一次状态，界面跟着变：记下的条数 $N0 → $N1"; else bad V3 "面板里的条数没有从 $N0 变成 $((N0 + 1))（读到 ${N1:-空}）"; fi
case "$F1" in *visibility-check*) ok V3e "新的一句出现在列表最前面：$F1";; *) bad V3e "列表最前面不是刚才那一句：${F1:-空}";; esac
# V4 观感：和 DS-Bot 自己的页面同一套字号与圆角（实测它自己的正文 14px/24px）。卡片圆角 12px；每行右边有时刻；面板撑满主区。
LOOK="$(EV '(() => { const p = document.querySelector(".sa-ledger"); if (!p) return ""; const r = p.getBoundingClientRect(); const card = [...p.querySelectorAll("div")].find(d => d.children.length === 2 && getComputedStyle(d).borderRadius !== "0px"); const li = p.querySelector("li"); const t = li ? li.children[1] : null; return JSON.stringify({ w: Math.round(r.width), h: Math.round(r.height), radius: card ? getComputedStyle(card).borderRadius : "", body: getComputedStyle(p.querySelector("p")).fontSize, rowTime: t ? /^\d{1,2}:\d{2}( ?(AM|PM))?$/.test(t.innerText.trim()) : false }) })()')"
case "$LOOK" in '{'*'"radius":"12px"'*'"body":"14px"'*) ok V4a "观感：卡片圆角 12px、正文 14px、面板宽 $(printf '%s' "$LOOK" | jget - 'v["w"]') 高 $(printf '%s' "$LOOK" | jget - 'v["h"]')";; *) bad V4a "观感和 DS-Bot 自己的页面对不上：$LOOK";; esac
case "$LOOK" in *'"rowTime":true'*) ok V4b "每行右边有时刻";; *) bad V4b "行里没有时刻：$LOOK";; esac
timeout 30 node "$GH" "$CDP" shot - "$SHOTS/02-panel-after.png" >/dev/null 2>&1
v_done