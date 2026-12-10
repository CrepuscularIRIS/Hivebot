#!/usr/bin/env python3
'''第三次返修的代码侧（第二次整改复查草稿里的第 1 条）：故障注入判据在团队窗口页还没有时也要关得掉应用。用法：python3 /tmp/r32-run/r3fix3-code.py [--write]'''
import sys
sys.path.insert(0, '/tmp/r32-run')
from docpatch import patch
REPO = '/tmp/bot-wt/r32'
write = '--write' in sys.argv
FI = 'work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh'
OLD = r'''close_app() { PROBE close >/dev/null 2>&1; for _ in $(seq 1 20); do [ -z "$(my_pids)" ] && break; sleep 1; done; }'''
NEW = r'''close_app() {   # 先走探针（经团队窗口页发 Browser.close）。那一页还没有时探针报 no page、什么都关不掉——启动器还在等团队窗口页时被打断就是这样：
                # 自己起的应用还在，就改走浏览器级的 close-browser.mjs（界面核对那份收尾用的就是它）
  PROBE close >/dev/null 2>&1
  [ -z "$(my_pids)" ] || node "$REPO/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/close-browser.mjs" "$CDP" >/dev/null 2>&1
  for _ in $(seq 1 20); do [ -z "$(my_pids)" ] && break; sleep 1; done; }'''
patch(REPO, write, FI, [(OLD, NEW)])
# 探针默认值那一条钉子：第一版的写法以为参数表前面是「= {」，其实是「(ms, {」——测试先红了一次才发现
Q = 'scripts/tests/fault_probe_quiet_test.py'
patch(REPO, write, Q, [(r'''re.search(r"= \{ evaluate: ev = evaluate, now = Date\.now, pause = sleep \} = \{\}\) => \{", src)''',
                       r'''re.search(r"\(ms, \{ evaluate: ev = evaluate, now = Date\.now, pause = sleep \} = \{\}\) => \{", src)''')])
patch('/tmp/r32-run', write, 'r3fix3-tests.py', [(r'''re.search(r"= \{ evaluate: ev = evaluate, now = Date\.now, pause = sleep \} = \{\}\) => \{", src)''',
                                                  r'''re.search(r"\(ms, \{ evaluate: ev = evaluate, now = Date\.now, pause = sleep \} = \{\}\) => \{", src)''')])
