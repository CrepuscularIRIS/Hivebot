#!/usr/bin/env bash
# check-leak.sh —— 只数、只列路径，不打印 key 的值。
K="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'" )"
echo "key 长度 ${#K}"
echo "我的工作目录（/tmp/bot-r35-accept）里含 key 的文件数: $(grep -rlF -- "$K" /tmp/bot-r35-accept 2>/dev/null | wc -l)"
echo "各试验目录里含 key 的文件（只列路径，跳过 squashfs-root / node_modules / clone 的仓库）:"
timeout 150 grep -rlF -- "$K" /tmp/bot-r35-soak /tmp/bot-r35-restore /tmp/bot-r35-demo /tmp/bot-r35-demo-2 --exclude-dir=squashfs-root --exclude-dir=node_modules --exclude-dir=Hivebot 2>/dev/null | sed 's/^/   /' | head -20
echo "(以上为全部)"
echo "我的输出里没被打码的 token=… 行数: $(grep -hE 'token=[A-Za-z0-9_-]{8,}' /tmp/bot-r35-accept/out/*.log /tmp/bot-r35-accept/out/*.txt /tmp/bot-r35-accept/verdict.md /tmp/bot-r35-accept/notes.md 2>/dev/null | wc -l)"
