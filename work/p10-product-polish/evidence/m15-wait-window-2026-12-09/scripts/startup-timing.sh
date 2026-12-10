#!/usr/bin/env bash
# 启动时序采样（m15）：一边用长版 gui-up.sh 起界面，一边每 0.2 秒读一次调试口的页面清单，记下「第一个 page（启动窗口）」和
# 「团队窗口页」各在应用启动后第几秒出现——旧写法 grep 127.0.0.1 在列表一出现就成立，所以它会抢跑。
# 用法：startup-timing.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径>
#       key 同 gui-up.sh（环境变量 DSH_LITELLM_API_KEY，或本检出的 app/ui/.env）；显示号 :96、调试口 9446；结束后关掉应用。
#       它自己起的 Xvfb 会清掉；原来就有的留着。输出里只印地址问号前面的部分（团队窗口页的地址带着只在这一台机器上有效的 token）。
#       STARTUP_TIMING_KEEP=<目录> 设了，就把原始样本 samples、gui-up.out、rc 复制过去；不设就随临时目录一起删。
#       在这个 home 上跑过之后，要求 worker 空闲的判据之前要先安顿（settle-home.sh）：采样是「起了界面又很快退出」。
# 退出码：0 = 量到了；2 = 没量到团队窗口页（这一趟不算数）；启动器没把应用起起来时，它的退出码原样带出（2 取不到库、3 读不到 key、4 没等到窗口页）。
#         不管从哪条路退出，都走收尾（关掉这次起的应用、清自己起的 Xvfb、删临时目录）。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"
TRIAL="${1:?用法: startup-timing.sh <试验目录> <隔离 home>}"
H="${2:?用法: startup-timing.sh <试验目录> <隔离 home>}"
DISP=:96; PORT=9446
GUI_UP="$HERE/../../m3-crash-recovery-2026-12-08/scripts/gui-up.sh"
CB="$HERE/../../m3-crash-recovery-2026-12-08/scripts/close-browser.mjs"
[ -f "$GUI_UP" ] || { echo "找不到 $GUI_UP" >&2; exit 2; }
XVFB_MINE=0; pgrep -f "^Xvfb $DISP( |$)" >/dev/null || XVFB_MINE=1
OUT="$(mktemp -d)"; T0F="$OUT/t0"; : > "$OUT/samples"
app_count() { pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l; }
engine_count() { pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l; }
cleanup() {   # 收尾：关掉这次起的应用（先礼后兵），再清自己起的 Xvfb 和临时目录。应用没启动那条早退也要走到这里
  timeout 20 node "$CB" "$PORT" >/dev/null 2>&1
  local _; for _ in $(seq 1 20); do [ "$(app_count)" = 0 ] && break; sleep 1; done
  echo "收尾：app=$(app_count) engines=$(engine_count)"
  if [ "$XVFB_MINE" = 1 ]; then local X; X="$(pgrep -f "^Xvfb $DISP( |$)" | head -n 1)"; [ -z "$X" ] || python3 "$REPO/scripts/bot-reap" "$X" >/dev/null 2>&1 || kill "$X" 2>/dev/null || true; fi
  # 原始样本默认跟着临时目录一起删；要留证据就设 STARTUP_TIMING_KEEP
  if [ -n "${STARTUP_TIMING_KEEP:-}" ]; then mkdir -p "$STARTUP_TIMING_KEEP" && cp "$OUT/samples" "$OUT/gui-up.out" "$OUT/rc" "$STARTUP_TIMING_KEEP/" 2>/dev/null; fi
  rm -rf "$OUT"
}
( GUI_UP_T0="$T0F" bash "$GUI_UP" "$TRIAL" "$H" "$DISP" "$PORT" "$OUT/gui.log" > "$OUT/gui-up.out" 2>&1; echo "gui-up rc=$?" > "$OUT/rc" ) &
GUI=$!
for _ in $(seq 1 200); do [ -s "$T0F" ] && break; kill -0 "$GUI" 2>/dev/null || break; sleep 0.05; done   # 等到应用启动的那一刻（最多 10 秒）；启动器自己先退了就不等
if [ ! -s "$T0F" ]; then   # 启动器没走到起应用那一步（取不到库、读不到 key、没等到窗口页……）：退出码原样带出，收尾照做
  wait "$GUI"; RC0="$(sed -n 's/^gui-up rc=//p' "$OUT/rc" 2>/dev/null)"
  echo "应用没有启动：$(tail -n 3 "$OUT/gui-up.out")"
  cleanup; exit "${RC0:-4}"
fi
T0="$(cat "$T0F")"
AFTER=0
while :; do
  printf '%s\t%s\n' "$(awk -v a="$(date +%s%N)" -v b="$T0" 'BEGIN { printf "%.2f", (a - b) / 1000000000 }')" \
    "$(curl -s --max-time 1 "http://127.0.0.1:$PORT/json/list" 2>/dev/null | python3 -c 'import json,sys
try:
    pages = json.load(sys.stdin)
    print(" | ".join("%s %s" % (p.get("type"), str(p.get("url", "")).split("?")[0]) for p in pages if isinstance(p, dict)))
except Exception as e:
    print("unreadable", e)')" >> "$OUT/samples"   # 每次采样压成一行「类型 地址」；不打印 webSocketDebuggerUrl（带 token 的地址不进证据）   # 清单是多行 JSON：压成一行，才能一行一个样本
  if kill -0 "$GUI" 2>/dev/null; then AFTER=0; else AFTER=$((AFTER + 1)); [ "$AFTER" -ge 11 ] && break; fi     # gui-up 返回后再采 2 秒（看启动窗口什么时候关）
  sleep 0.2
done
wait "$GUI"; cat "$OUT/rc"
python3 - "$OUT/samples" <<'PY'
import json, re, sys
team_re = re.compile(r"http://127\.0\.0\.1(?::[0-9]*)?/")
rows, first_page, first_team = [], None, None
for line in open(sys.argv[1], encoding="utf-8"):
    s, _, body = line.rstrip("\n").partition("\t")
    if not body.strip():
        rows.append((s, 0, 0, "调试口还没应答"))
        continue
    items = [x for x in body.split(" | ") if x.strip()]
    pages = [x for x in items if x.startswith("page ")]
    n = len(pages)
    t = sum(1 for x in pages if team_re.match(x[5:]))
    rows.append((s, n, t, " ; ".join(x[:60] for x in items)))
    if first_page is None and n:
        first_page = float(s)
    if first_team is None and t:
        first_team = float(s)
print("应用启动后各时刻（秒）调试口上的 page 数 / 其中团队窗口页数（只列有变化的时间和最后一行）：")
prev = None
for r in rows:
    if prev is None or r[1:3] != prev[1:3]:
        print("    %s 秒  page=%d 团队窗口=%d  %s" % r)
    prev = r
print("    %s 秒  page=%d 团队窗口=%d  %s  （最后一行）" % rows[-1])
if first_team is None:
    print("没量到团队窗口页（第一个 page 在第 %s 秒）——这一趟不算数，退出码 2" % first_page)
    sys.exit(2)
print("第一个 page（启动窗口）出现在第 %s 秒；团队窗口页出现在第 %s 秒；相差 %.2f 秒" % (first_page, first_team, first_team - first_page))
print("旧写法 grep 127.0.0.1：列表非空就成立（webSocketDebuggerUrl 里带 127.0.0.1）")
PY
RC=$?
cleanup
exit "$RC"
