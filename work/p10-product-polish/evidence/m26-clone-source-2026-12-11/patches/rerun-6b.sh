#!/usr/bin/env bash
# 第六遍的第二段：提交 Q3 只改了一行测试（钉住轮询间隔的断言）。在它的干净检出上重跑用到 crash_probe_test.py 的三批变异
# （复核者第二轮的 18 项和补做的 3 项、作者的 E01–E06）和全量；别的批（87 项、开场判据 4 项、9 处、33 项、重做 2 项）跑的测试文件没变，
# 记录沿用 d5ed77e4 上的那一份（rerun-q/）；清单也在 d5ed77e4 上跑（脚本和 Q3 相同）。
# 用法：rerun-6b.sh <干净检出>。
set -u
REPO="$1"; O=/tmp/r38-run/rerun-q3; mkdir -p "$O"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
{ echo "起跑 $(date '+%F %T') 负载 $(cut -d' ' -f1-3 /proc/loadavg) 被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD) 干净=[$(git -C "$REPO" status --porcelain | wc -l)]"; } > "$O/driver.out"
python3 /tmp/r38-review3/mut2.py "$REPO" "$O/mut2.txt" > "$O/mut2.log" 2>&1; echo "复核者第二轮 18 项 rc=$? $(grep '^# 合计' "$O/mut2.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-review3/mut2b.py "$REPO" "$O/mut2b.txt" > "$O/mut2b.log" 2>&1; echo "复核者第二轮补做 3 项 rc=$? $(grep '^# 合计' "$O/mut2b.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
python3 /tmp/r38-run/mutate-r38e.py "$REPO" > "$O/mut-r38e.txt" 2>&1; echo "作者的 E01–E06 rc=$? $(tail -n 1 "$O/mut-r38e.txt" 2>/dev/null) $(date +%T)" >> "$O/driver.out"
bash /tmp/r37-run/run-g.sh "$REPO" "$O/full" >> "$O/driver.out" 2>&1; echo "全量那一段 rc=$? $(date +%T)" >> "$O/driver.out"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"
