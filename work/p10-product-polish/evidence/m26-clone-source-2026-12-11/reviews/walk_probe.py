#!/usr/bin/env python3
"""只读探针：把 ac1-walk.sh 里 clone 那几行（同 clone_source_test.py 的取法）接在真的 ac1-lib.sh 后面跑，用真的 user()。
用法：walk_probe.py <检出> <AC1_CLONE_URL> ; 打印 walk.log、steps/00-clone.txt、退出码"""
import os, subprocess, sys, tempfile, textwrap, shutil
from pathlib import Path
root = Path(sys.argv[1]); url = sys.argv[2]
WALK = root / "work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
LIB = root / "work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh"
def span(text, first, last):
    L = text.splitlines()
    a = [i for i, l in enumerate(L) if l.startswith(first)]
    b = [i for i in range(a[0], len(L)) if last(L[i])]
    return "\n".join(L[a[0]:b[0] + 1])
fragment = span(WALK.read_text(encoding="utf-8"), 'AC1_CLONE_URL="', lambda l: l.startswith('REPO_SHA="$(user '))
script = textwrap.dedent('''
    set -u
    AC1="$1"; export AC1
    . "$2"
    since() { echo 0; }
    os=测试机
    mkdir -p "$SIM_HOME"
''') + fragment + textwrap.dedent('''
    printf 'SHA=%s\nFAILS=%s\nKIND=%s\n' "$REPO_SHA" "$FAILS" "$CLONE_KIND"
''')
tmp = Path(tempfile.mkdtemp(prefix="r38-probe-"))
ac1 = tmp / "ac1"; (ac1 / "home").mkdir(parents=True)
(ac1 / "home" / ".gitconfig").write_text('[http "https://github.com/"]\n\tproxy = http://127.0.0.1:9\n')
env = dict(os.environ, AC1_CLONE_URL=url)
r = subprocess.run(["bash", "-c", script, "t", str(ac1), str(LIB)], env=env, capture_output=True, text=True, timeout=120)
print("rc=%d" % r.returncode)
print("--- stdout+stderr ---"); print((r.stdout + r.stderr)[-1500:])
log = ac1 / "walk.log"
print("--- walk.log ---"); print(log.read_text(encoding="utf-8") if log.exists() else "(none)")
c = ac1 / "steps" / "00-clone.txt"
print("--- steps/00-clone.txt ---"); print(c.read_text(encoding="utf-8", errors="replace") if c.exists() else "(none)")
shutil.rmtree(tmp, True)
