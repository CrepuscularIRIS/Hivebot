#!/usr/bin/env bash
# 诊断第六遍第 7 步 R3「设置窗里没有打开 Team 页」：同一个 home 上把界面起起来，打开设置窗、点 Team，把标题、左栏各项和截图留下来。
set -u
REPO=/tmp/bot-wt/r38q; TRIAL=/tmp/bot-r38q-accept/trial; H="$TRIAL/home-fresh"; PORT=9449; DISP=:96
HERE="$REPO/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts"
O=/tmp/r38-run/r3dbg; mkdir -p "$O"
KEY=""
while IFS= read -r line; do case "$line" in LITELLM_MASTER_KEY=*) KEY="${line#*=}"; KEY="${KEY%\"}"; KEY="${KEY#\"}"; KEY="${KEY%\'}"; KEY="${KEY#\'}";; esac; done < /home/lingxufeng/bot/app/ui/.env
[ -n "$KEY" ] || { echo "读不到网关 key" >&2; exit 3; }
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
export DSH_LITELLM_API_KEY="$KEY" HIVEBOT_REPO="$REPO"
. "$REPO/scripts/lib/page-wait.sh"; . "$REPO/scripts/lib/xvfb.sh"
XVF="$O/xvfb.pid"; rm -f "$XVF"
P="node $HERE/ui-probe.mjs $PORT"
XVFB_PIDFILE="$XVF" bash "$HERE/gui-up.sh" "$TRIAL" "$H" "$DISP" "$PORT" "$TRIAL/gui-footprint.log" 2>"$O/gui-up.err" || { echo "GUI 没起来：$(tail -n 5 "$O/gui-up.err")"; exit 1; }
for _ in $(seq 1 30); do
  T="$($P eval 'document.body.innerText' 2>/dev/null)"
  case "$T" in *"Help improve DS Bot"*) $P click button 'Turn all off' >/dev/null 2>&1; sleep 1; continue;; esac
  case "$T" in *"is out."*) $P click button 'Not now' >/dev/null 2>&1; sleep 1; echo "dialog: update dialog dismissed"; break;; esac
  sleep 0.5
done
for i in $(seq 1 8); do
  $P xy 30 827 >/dev/null
  page_wait_eval 8 "(() => [...document.querySelectorAll('button')].some(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute(\"aria-label\") || '').trim().split('\n')[0]).trim() === 'Settings') ? 'menu' : '')()" $P >/dev/null 2>&1 && break
done
$P click button 'Settings' >/dev/null 2>&1; sleep 2
echo "--- 设置窗刚打开：可见的标题"; $P eval '(() => JSON.stringify([...document.querySelectorAll("h1,h2,h3,[class*=title]")].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || "").trim().slice(0, 60))))()'
echo "--- 设置窗刚打开：左栏各钮（第一行）"; $P eval '(() => JSON.stringify([...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && e.getBoundingClientRect().x < 330).map(e => (e.innerText || e.getAttribute("aria-label") || "").trim().split("\n")[0].slice(0, 40))))()'
$P shot "$O/dbg-01-settings-open.png" >/dev/null 2>&1
echo "--- 点 Team（探针按文字精确匹配）"; $P click button 'Team' 2>&1 | cut -c1-200
sleep 2
echo "--- 点完之后：可见的标题"; $P eval '(() => JSON.stringify([...document.querySelectorAll("h1,h2,h3,[class*=title]")].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || "").trim().slice(0, 60))))()'
echo "--- 点完之后：左栏各钮（第一行）"; $P eval '(() => JSON.stringify([...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && e.getBoundingClientRect().x < 330).map(e => (e.innerText || e.getAttribute("aria-label") || "").trim().split("\n")[0].slice(0, 40))))()'
echo "--- Team 那颗钮"; $P eval '(() => JSON.stringify([...document.querySelectorAll("button")].filter(e => ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\n")[0]).trim() === "Team").map(e => ({ vis: e.getClientRects().length > 0, x: Math.round(e.getBoundingClientRect().x), y: Math.round(e.getBoundingClientRect().y), w: Math.round(e.getBoundingClientRect().width), h: Math.round(e.getBoundingClientRect().height), text: (e.innerText || "").slice(0, 40), aria: e.getAttribute("aria-label") }))))()'
$P shot "$O/dbg-02-after-team.png" >/dev/null 2>&1
node "$HERE/close-browser.mjs" $PORT >/dev/null 2>&1; sleep 4
xvfb_reap_pidfile "$XVF" "$DISP" "$REPO"
echo "结束：Xvfb(:96)=$(pgrep -u "$(id -u)" -f "^Xvfb :96" | wc -l) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l)"
