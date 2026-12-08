#!/usr/bin/env bash
# installer-upgrade-check.sh —— 复现「重跑安装器不更新已装插件文件」并验证修复（2026-12-08，DS-Bot 0.4.7）
# 用法：TRIAL=<试验目录> OLD=<旧版 provision.sh> bash installer-upgrade-check.sh <home> <带标记的源码目录> <仓库>
# 前提：<home> 已用正式构建装好（跑一遍 scripts/fresh-boot.sh 即可）；<试验目录>/squashfs-root 是 DS-Bot 的解包目录；
#       <带标记的源码目录> 是 app/superagent 的一份副本，lib/index.js 末尾多一行含 stale-marker-1 的注释
#       （要新 inode：cp 出来追加再 mv 回去，模拟重新构建）。
set -u
H="$1"; SRC="$2"; REPO="$3"
TRIAL="${TRIAL:-$(dirname "$H")}"; APP="$TRIAL/squashfs-root/resources/app"; STATE="${STATE:-$TRIAL/sa-state-fresh}"
NEW="$REPO/scripts/dsbot-provision/provision.sh"; OLD="${OLD:?需要 OLD=<旧版 provision.sh>}"
P="$H/.ds-bot/profiles/ds-bot"; I="$P/node_modules/dsh-superagent"; LOGS="${LOGS:-$(mktemp -d)}"; mkdir -p "$LOGS"
echo "home=$H"; echo "src=$SRC"; echo "new=$NEW ($(sha256sum "$NEW" | cut -c1-16))"; echo "old=$OLD ($(sha256sum "$OLD" | cut -c1-16))"; echo "logs=$LOGS"
patch_before="$(sha256sum "$P/cordis.patch.yml" | cut -c1-16)"
stray() { ls -A "$P" "$P/node_modules" "$H/.ds-bot" 2>/dev/null | grep -E '\.new$|\.old$|provision-tmp|provision-merged' | tr '\n' ' '; }
run() { # run <标签> <安装器> [源码]
  local label="$1" inst="$2" src="${3:-}" out rc
  out="$LOGS/$label.out"
  if [ -n "$src" ]; then bash "$inst" "$H" --app-dir "$APP" --state-dir "$STATE" --superagent-src "$src" >"$out" 2>&1; else bash "$inst" "$H" --app-dir "$APP" --state-dir "$STATE" >"$out" 2>&1; fi
  rc=$?
  [ -f "$out" ] || { echo "日志没写出来：$out"; exit 2; }
  printf '%-22s rc=%s | %-30s | marker=%s source-sha256=%s stray=[%s] patch_same=%s\n' "$label" "$rc" \
    "$(grep -E 'plugin:  (installed|up to date)' "$out" | head -n 1 | sed 's/^ *//' | cut -c1-30)" \
    "$(grep -c 'stale-marker-1' "$I/lib/index.js")" "$(ls -A "$I" | grep -c source-sha256)" "$(stray)" \
    "$([ "$(sha256sum "$P/cordis.patch.yml" | cut -c1-16)" = "$patch_before" ] && echo yes || echo no)"
  [ "$rc" = 0 ] || tail -n 3 "$out" | sed 's/^/      /'
}
# A 旧安装器 + 重建过的源码：打了 installed，装着的还是旧的（缺陷）
run A-old-stale "$OLD" "$SRC"
# B 新安装器在同一状态上重跑：已装文件跟着变，旧安装器留下的 .source-sha256 一并消失
run B-new-on-stale "$NEW" "$SRC"
# C 源码没变：up to date
run C-new-uptodate "$NEW" "$SRC"
# D 装好的文件被删：重装并补回
rm -f "$I/prompts/admission.md"
run D-new-damaged "$NEW" "$SRC"
[ -f "$I/prompts/admission.md" ] && echo "prompts/admission.md 被删后补回: yes" || echo "prompts/admission.md 被删后补回: NO"
# E F 换回正式构建：装上，再跑 up to date，且与仓库构建逐字节一致。
# E 之前先在包目录里放一个假的嵌套依赖目录（pnpm 只在版本冲突时才这样嵌）——它不是包文件，换目录时要原样带过去。
mkdir -p "$I/node_modules/nested-probe" && touch "$I/node_modules/nested-probe/keep.txt"
run E-new-real "$NEW"
[ -f "$I/node_modules/nested-probe/keep.txt" ] && echo "包目录里嵌套的依赖被保留: yes" || echo "包目录里嵌套的依赖被保留: NO"
rm -rf "$I/node_modules/nested-probe"; rmdir "$I/node_modules" 2>/dev/null
run F-new-real-again "$NEW"
cmp -s "$I/lib/index.js" "$REPO/app/superagent/lib/index.js" && echo "installed == repo build: yes" || echo "installed == repo build: NO"
# G pnpm add 途中 Ctrl-C（整个进程组发 SIGINT）：旧包与 patch 原样，不留临时文件。
# 信号落点只能靠延时：没打断（脚本在信号到来前已跑完）就先装回正式构建、缩短延时再试，最多 4 次。
before="$(sha256sum "$I/lib/index.js" | cut -c1-16)"
for delay in 1.0 0.7 0.5 0.35; do
  if grep -q stale-marker-1 "$I/lib/index.js"; then bash "$NEW" "$H" --app-dir "$APP" --state-dir "$STATE" >"$LOGS/G-restore.out" 2>&1; fi
  before="$(sha256sum "$I/lib/index.js" | cut -c1-16)"
  setsid bash "$NEW" "$H" --app-dir "$APP" --state-dir "$STATE" --superagent-src "$SRC" >"$LOGS/G-interrupt-$delay.out" 2>&1 & pid=$!
  sleep "$delay"; kill -INT -- "-$pid" 2>/dev/null; wait "$pid"; rc=$?
  if [ "$rc" = 0 ]; then note="信号到时脚本已跑完，没打断"; else note="$(grep -E 'FAIL|Ctrl-C' "$LOGS/G-interrupt-$delay.out" | head -n 1 | cut -c1-52)"; fi
  printf 'G-new-interrupt delay=%s rc=%s | installed unchanged=%s | marker=%s | stray=[%s] | %s\n' "$delay" "$rc" \
    "$([ "$(sha256sum "$I/lib/index.js" | cut -c1-16)" = "$before" ] && echo yes || echo no)" "$(grep -c 'stale-marker-1' "$I/lib/index.js")" "$(stray)" "$note"
  [ "$rc" != 0 ] && break
done
# H 中断后直接重跑：收敛到新构建；再装回正式构建
run H-new-retry "$NEW" "$SRC"
run I-new-restore "$NEW"
