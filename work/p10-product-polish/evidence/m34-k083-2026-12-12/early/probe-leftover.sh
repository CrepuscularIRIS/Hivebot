#!/usr/bin/env bash
# 计数文件不再留在 /tmp：跑一遍测试，前后 /tmp 下同名前缀的文件数不变；再模拟「跑到一半被杀」，Python 的临时目录照样删掉。
set -uo pipefail
cd /tmp/bot-wt/r43
O=/tmp/r43-run
cnt() { find /tmp -maxdepth 1 -name 'ui-footprint-goto-team-*' 2>/dev/null | wc -l; }
echo "跑之前 /tmp 下 ui-footprint-goto-team-*：$(cnt)"
env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/ui_footprint_goto_team_test.py 2>&1 | tail -n 1
echo "跑之后 /tmp 下 ui-footprint-goto-team-*：$(cnt)"
echo "TMPDIR 指到一个临时目录再跑一遍："
T=$(mktemp -d /tmp/r43-tmpdir.XXXXXX)
TMPDIR=$T env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/ui_footprint_goto_team_test.py 2>&1 | tail -n 1
echo "那个 TMPDIR 里剩下的条目：$(ls -A $T | wc -l)；/tmp 下 ui-footprint-goto-team-*：$(cnt)"
rmdir $T
echo "模拟被打断（子进程 0.2 秒后被杀）："
python3 - <<'PY'
import os, subprocess, tempfile
d = tempfile.mkdtemp(prefix="r43-probe-")
code = 'CNT="$GTT_CNT"; trap "" TERM; echo 1 > "$CNT"; while :; do sleep 0.05; done'
env = dict(os.environ, GTT_CNT=os.path.join(d, "polls"))
try:
    subprocess.run(["bash", "-c", code], env=env, capture_output=True, timeout=0.4)
except subprocess.TimeoutExpired:
    print("TimeoutExpired（按预期被杀）")
print("被杀之后 GTT_CNT 还在：", os.path.exists(os.path.join(d, "polls")))
# 测试里的做法：with tempfile.TemporaryDirectory() —— 退出 with 时删掉整个目录，不管子进程是怎么结束的
print("Python 临时目录的做法：with 块退出时 shutil.rmtree 整个目录；上面这个探针目录由我手动删：", end=" ")
import shutil; shutil.rmtree(d); print("已删", not os.path.exists(d))
PY
