#!/usr/bin/env bash
# 第二个「新人」走完之后核对（只读；key 只数命中、列文件名，不打印值）。用法：bash verify2.sh > <输出文件>
N=/tmp/r34-newcomer; H=$N/home
echo "# 核对时刻 $(date '+%F %T')"
PAT="$(tr -d '\n' < $N/key.txt)"
echo "--- key 泄漏核对（$N 下除 key.txt 之外、按值命中的文件）"
grep -rIlF -f <(printf %s "$PAT") $N --exclude=key.txt 2>/dev/null | sed "s#$N/##" | sort
echo "命中文件数（除 key.txt）：$(grep -rIlF -f <(printf %s "$PAT") $N --exclude=key.txt 2>/dev/null | wc -l)"
echo "--- 进程"
echo "Xvfb：$(pgrep -a -x Xvfb | cut -c1-60 | tr '\n' ';')"
echo "DS-Bot 应用进程数：$(pgrep -u $(id -u) -f '^/[^ ]*/squashfs-root/dsbo[t]( |$)' | wc -l)"
n=0; for p in $(pgrep -u $(id -u) -f 'host[.]mjs'); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^DSH_HOME=$H/" && n=$((n+1)); done
echo "这个 home 下的引擎进程数：$n"
echo "9333 端口有没有人监听：$(ss -ltn 2>/dev/null | grep -c ':9333 ')"
echo "--- 家目录"; ls -la $H | cut -c1-110
echo "--- 结果文件"; ls -la "$H/DS Bot" 2>/dev/null | cut -c1-110
for f in "$H/DS Bot"/*.txt; do [ -f "$f" ] && { echo "[$f]"; head -c 200 "$f"; echo; }; done
echo "--- clone 的仓库"; git -C $H/Hivebot rev-parse --short=8 HEAD 2>&1; echo "git status 行数：$(git -C $H/Hivebot status --short 2>/dev/null | wc -l)"
echo "--- 各会话调用过的工具（会话记录里 type=tool/call 的记录）"; python3 /tmp/r34-run/check-tools.py $H/.ds-bot
echo "--- state.lock"; ls -la $H/.ds-bot/bot/state.lock 2>&1 | cut -c1-120
