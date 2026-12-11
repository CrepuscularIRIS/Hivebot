#!/usr/bin/env bash
# 端到端手验：真的 page_wait_eval + 调用处现在的判断，配两个假探针
cd /tmp/bot-wt/r37-recheck2 || exit 2
printf '#!/usr/bin/env bash\necho -n ""; exit 0\n' > /tmp/r37-review/p-empty.sh
printf '#!/usr/bin/env bash\necho "boom" >&2; exit 1\n' > /tmp/r37-review/p-exit1.sh
chmod +x /tmp/r37-review/p-empty.sh /tmp/r37-review/p-exit1.sh
. ./scripts/lib/page-wait.sh
for probe in p-empty p-exit1; do
  XYERR="$(mktemp)"
  XYR="$(page_wait_eval 1 "(() => 1)" /tmp/r37-review/$probe.sh 2>"$XYERR")"; XYRC=$?
  printf '%s: XYRC=%s XYR=[%s] stderr=[%s] -> ' "$probe" "$XYRC" "$XYR" "$(tr '\n' ' ' < "$XYERR" | cut -c1-60)"
  if [ "$XYRC" -gt 1 ]; then echo "页面出错"
  elif [ "$XYRC" != 0 ] || [ -z "$XYR" ]; then echo "找不到"
  else echo "往下点"; fi
  rm -f "$XYERR"
done
echo "--- 同样的两个探针走 5a7a836b 的调用处判断（!= 0）---"
for rc in 1 125; do XYR=""; printf 'XYRC=%s -> ' "$rc"; if [ "$rc" != 0 ]; then echo 页面出错; elif [ -z "$XYR" ]; then echo 找不到; fi; done
git status --porcelain | wc -l
