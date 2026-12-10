#!/usr/bin/env python3
"""mutate3.py 的锚点预检：每个锚点在文件里恰好出现一次（或行首恰好一行）才动手。"""
import pathlib
REPO = pathlib.Path('/tmp/bot-wt/r32')
E = 'work/p10-product-polish/evidence/'
SETTLE, ACCEPT = E + 'm15-wait-window-2026-12-09/scripts/settle-home.sh', E + 'm15-wait-window-2026-12-09/scripts/accept.sh'
IDLE = E + 'm2-idle-look-2026-12-08/scripts/idle-look-check.sh'
FOOT = E + 'm2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh'
FI = E + 'm3-fault-injection-2026-12-08/scripts/fault-injection-check.sh'
PROBE = E + 'm3-fault-injection-2026-12-08/scripts/fault-probe.mjs'
UPS = [E + 'm3-crash-recovery-2026-12-08/scripts/gui-up.sh', E + 'm3-fault-injection-2026-12-08/scripts/gui-up.sh', E + 'm2-ui-footprint-2026-12-08/scripts/gui-up.sh']
LIB = 'scripts/lib/xvfb.sh'
NEWFI = 'scripts/fault-injection.sh'
D = chr(36)
Q = chr(39)
STEP_PY = '''python3 -c 'import sys; print(sys.stdin.buffer.read().decode("utf-8", "replace").rstrip()[:110])''' + Q
subs = [
 (FOOT, 'trap cleanup EXIT   # 起来了'), (FOOT, '  if [ "$DONE" != 1 ]; then'), (FOOT, '; DONE=1; sleep 4'),
 (ACCEPT, 'X1=$(xvfb_n)\n'), (ACCEPT, 'XVF04="' + D + 'R/xvfb-04.pid"; rm -f "' + D + 'XVF04"'), (ACCEPT, STEP_PY), (ACCEPT, '[ "' + D + 'FAIL_N" = 0 ] && [ "' + D + 'X1" -le "' + D + 'X0" ]'),
 (PROBE, 'else { calm = 0; was = '),
 (SETTLE, '  [ "' + D + 'CLOSED" = 1 ] || close_app\n'), (SETTLE, 'declare -F xvfb_reap_pidfile >/dev/null || {'),
 (LIB, '; rm -f -- "' + D + 'f" 2>/dev/null\n'), (LIB, 'scripts/bot-reap 说：' + D + '{why:-（它什么都没说）}'), (LIB, '    return 1\n'),
 (LIB, '''  [ "$(ps -o cmd= -p "$x" 2>/dev/null)" = "Xvfb $disp -screen 0 1320x860x24" ] || return 0
'''),
 (FI, '  if [ "$(app_count)" != 0 ] || [ -f "$T/fi-proxy.pid" ]; then close_app; proxy_stop; fi'), (FI, 'then close_app; proxy_stop; fi'),
 (FI, 'trap ' + Q + 'xvfb_reap_pidfile "' + D + 'XVF" "' + D + 'DISP" "' + D + 'REPO"' + Q + ' EXIT'),
 (NEWFI, '  xvfb_reap_pidfile "$XVFB_PIDFILE" "$DISP" "$REPO"   #'),
]
bad = 0
for path, old in subs:
    n = (REPO / path).read_text(encoding='utf-8').count(old)
    print(n, path.split('/')[-1], old[:50].replace(chr(10), '⏎'))
    bad += n != 1
for path, prefix in [(IDLE, '  xvfb_reap_pidfile "$SHOTS/xvfb.pid"'), (ACCEPT, 'xvfb_n() {'), (SETTLE, "trap 'exit 143' INT TERM HUP"), (SETTLE, 'trap on_exit EXIT'), (FI, '  trap on_exit EXIT'), *[(u, 'cd "$REPO"') for u in UPS]]:
    n = sum(1 for l in (REPO / path).read_text(encoding='utf-8').split('\n') if l.startswith(prefix))
    print(n, path.split('/')[-1], '行首：' + prefix)
    bad += n != 1
print('BAD' if bad else 'ALL ANCHORS OK')
