#!/usr/bin/env bash
# 清理 /tmp 之前先对一遍（H-232）：列出这些证据页的 patches/、scripts/ 里引用的 /tmp 路径，哪些现在不在了。
# 「不在了」的每一行都要确认没有脚本在重放时要读它，再动手删；这只是个对账的帮手，不替人判断。
# 用法：cleanup-guard.sh <检出> <证据页目录名>...
cd "$1" || exit 2; shift
for d in "$@"; do
  grep -rhoE '/tmp/[A-Za-z0-9_.-]+(/[A-Za-z0-9_.@*-]+)*' "work/p10-product-polish/evidence/$d/patches" "work/p10-product-polish/evidence/$d/scripts" 2>/dev/null | sort -u | while read -r p; do
    [ -e "$p" ] || echo "不在了：$p"
  done
done
