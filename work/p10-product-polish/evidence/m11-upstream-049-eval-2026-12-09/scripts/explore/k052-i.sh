set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
W=$HIVEBOT_REPO; P=$W/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts; G=$W/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
CDP=9447; S=/tmp/r25/k052; H=/tmp/dsbot-trial-049/home-fresh
# 谁写 role:update 的消息：主进程（src/main.mjs）还是界面
for v in 047 049; do A=/tmp/bot-demo-$v/squashfs-root/resources/app; echo "== $v：主进程 src 里 role:'update' / \"Profile updated\" "; grep -n "role: *'update'\|role:\"update\"\|Profile updated" $A/src/*.mjs $A/src/*.cjs 2>/dev/null | cut -c1-230 | head -n 8; done
echo '--- 会话文件里 Probe-Bot 这一段（update 行）'
S="$H/.ds-bot/storages"; ls "$S" 2>/dev/null | tr '\n' ' '; echo
grep -rl 'Profile updated' "$H/.ds-bot/storages" 2>/dev/null | head -n 3 | while read f; do echo "$f $(stat -c %y "$f" | cut -c1-19)"; done