#!/usr/bin/env python3
"""审查者自己的变异检查，第二批。用法：mutate-review-b.py <干净检出> <输出文件>"""
import os, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2])
def clean(): return subprocess.run(["git", "-C", str(R), "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
assert clean() == "", "检出不干净"
head = subprocess.run(["git", "-C", str(R), "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()
WALK = "work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
TESTS = ["scripts/tests/clone_source_test.py", "scripts/tests/engine_pids_test.py", "scripts/tests/verdict_rerun_findings_test.py"]
CLONE_LINE = """user 'cd "$HOME" && git clone "$1" Hivebot && cd Hivebot' _ "$AC1_CLONE_URL" > "$STEPS/00-clone.txt" 2>&1"""
MUTS = [
 ("R04", WALK, "运行目录 $AC1；clone 来源：$CLONE_KIND）", "运行目录 $AC1；clone 来源：$AC1_CLONE_URL）", 2, "走查：两条结论行写地址不写来源"),
 ("R20", WALK, 'AC1_CLONE_URL="${AC1_CLONE_URL:-https://github.com/CrepuscularIRIS/Hivebot}"', 'AC1_CLONE_URL="${AC1_CLONE_URL-https://github.com/CrepuscularIRIS/Hivebot}"', 1, "走查：默认值把空串也当没设（:- 改成 -）"),
 ("R23", WALK, CLONE_LINE, CLONE_LINE.replace('"$1"', '"$0"').replace(' _ "$AC1_CLONE_URL"', ' "$AC1_CLONE_URL"'), 1, "走查：地址放在 $0（git clone 拿到的是空串）"),
 ("R24", WALK, CLONE_LINE, CLONE_LINE + '; echo "$AC1_CLONE_URL" >> "$STEPS/00-clone.txt"', 1, "走查：clone 之后把地址追加进 00-clone.txt"),
]
assert CLONE_LINE.count('"$1"') == 1 and CLONE_LINE.count(' _ "$AC1_CLONE_URL"') == 1
def run_tests():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *TESTS], cwd=R, env=env, capture_output=True, text=True, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.strip()]
    return r.returncode, (tail[-1] if tail else "")
lines = ["# 审查者的变异检查第二批；被测提交 %s（干净检出 %s）；共 %d 项" % (head, R, len(MUTS))]
rc, tail = run_tests(); lines.append("BASELINE rc=%d %s" % (rc, tail)); assert rc == 0
k = sk = s = 0
for mid, rel, old, new, n, what in MUTS:
    p = R / rel; orig = p.read_bytes(); text = orig.decode("utf-8")
    if text.count(old) != n:
        lines.append("SKIPPED %s %s（锚点对上 %d 处，应 %d 处）" % (mid, what, text.count(old), n)); sk += 1; continue
    p.write_bytes(text.replace(old, new).encode("utf-8"))
    try:
        rc, tail = run_tests()
    finally:
        p.write_bytes(orig)
    lines.append("%s %s %s" % ("KILLED  " if rc != 0 else "SURVIVED", mid, what)); lines.append("         %s" % tail)
    k += rc != 0; s += rc == 0
assert clean() == "", "跑完检出不干净"
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED %d" % (k + s + sk, k, s, sk))
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8"); print("\n".join(lines))
