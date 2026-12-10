#!/usr/bin/env bash
# 只读：新新手走完之后核对（key 只数命中，不打印）
N=/tmp/r33-newcomer
echo "--- key 泄漏核对（除 key.txt 之外的命中数）"
grep -rIlF -f <(tr -d '\n' < $N/key.txt) $N --exclude=key.txt 2>/dev/null | wc -l
grep -rIlF -f <(tr -d '\n' < $N/key.txt) $N/home/.ds-bot 2>/dev/null | sed "s#$N/home##" | head -n 8
echo "--- 进程"; pgrep -a -x Xvfb | cut -c1-80; pgrep -u $(id -u) -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l; pgrep -u $(id -u) -f 'resources/app/src/host[.]mjs' | grep -v -w 203083 | wc -l; ss -ltnp 2>/dev/null | grep -c ':9333 '
echo "--- 家目录"; ls -la $N/home | cut -c1-110 | head -n 24
echo "--- 截图"; ls -la $N/home/*.png 2>/dev/null | cut -c1-120
echo "--- cmdlog 行数"; wc -l < $N/cmdlog.txt; tail -n 3 $N/cmdlog.txt | cut -c1-150
echo "--- 结果文件"; ls -la "$N/home/DS Bot/" 2>/dev/null | cut -c1-110; cat "$N/home/DS Bot/classroom-A.txt" 2>/dev/null
echo "--- 仓库目录里的构建残留"; du -sh $N/home/Hivebot/app/superagent 2>/dev/null | cut -c1-80; git -C $N/home/Hivebot status --short | head -n 5; git -C $N/home/Hivebot log --oneline -1 | cut -c1-60
date '+%H:%M:%S'
