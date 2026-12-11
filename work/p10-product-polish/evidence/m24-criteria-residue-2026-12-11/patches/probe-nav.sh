#!/usr/bin/env bash
# 第 37 轮：在真界面上读一次设置窗左栏各钮的文字（innerText / aria-label），给「等左栏出现」的表达式定锚点。只读；看完就关。
# 用法：probe-nav.sh <检出> <试验目录> <home> <显示号> <CDP 端口> <输出文件>
set -u
REPO="$1"; TRIAL="$2"; H="$3"; DISP="$4"; PORT="$5"; OUTF="$6"
HERE="$REPO/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts"
XVF="$(mktemp)"; rm -f "$XVF"
cleanup() { timeout 20 node "$HERE/close-browser.mjs" $PORT >/dev/null 2>&1; REPO="$REPO" bash -c '. "$1/scripts/lib/xvfb.sh"; xvfb_reap_pidfile "$2" "$3" "$1"' x "$REPO" "$XVF" "$DISP"; }
trap cleanup EXIT
KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'")"
export DSH_LITELLM_API_KEY="$KEY"
XVFB_PIDFILE="$XVF" bash "$HERE/gui-up.sh" "$TRIAL" "$H" "$DISP" "$PORT" "$TRIAL/probe-nav.log" 2>"$OUTF.err" || { echo "GUI 没起来：$(tail -n 5 "$OUTF.err" | tr '\n' ' ' | cut -c1-300)"; exit 1; }
P="node $HERE/ui-probe.mjs $PORT"
for _ in $(seq 1 30); do
  T="$($P eval 'document.body.innerText' 2>/dev/null)"
  case "$T" in *"Help improve DS Bot"*) $P click button 'Turn all off' >/dev/null 2>&1; sleep 1; continue;; esac
  case "$T" in *"is out."*) $P click button 'Not now' >/dev/null 2>&1; sleep 1; break;; esac
  sleep 0.5
done
$P xy 30 827 >/dev/null; sleep 2
{
  echo "== 左下角菜单里的钮"
  $P eval '[...document.querySelectorAll("button,[role=menuitem],[role=menuitemradio]")].filter(e => e.getClientRects().length > 0).map(e => JSON.stringify([(e.innerText || "").trim().slice(0, 40), e.getAttribute("aria-label"), e.getBoundingClientRect().y | 0]))'
  $P click button 'Settings' >/dev/null 2>&1; sleep 3
  echo "== 设置窗里可见的钮（innerText 的前 40 字，aria-label）"
  $P eval '[...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0).map(e => JSON.stringify([JSON.stringify((e.innerText || "").trim()).slice(0, 60), e.getAttribute("aria-label"), e.getBoundingClientRect().x | 0, e.getBoundingClientRect().y | 0]))'
  $P eval '[...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && (e.innerText || e.getAttribute("aria-label") || "").trim() === "Team").length' | sed 's/^/exact-Team-count=/'
} > "$OUTF" 2>&1
