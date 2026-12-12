#!/usr/bin/env python3
"""复核者（review-r38b）的 33 项里有两项（Y24、Y33）的锚点被提交 L 改掉了那一行，原样重跑时跳过。
这里照它们原来的意思对着现在的写法重做：用法 python3 mutate-r38d.py <干净检出>；每项按字节改一处 → 跑同样的三份测试 → 按字节还原。"""
import os, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve()
def git(*a): return subprocess.run(["git", "-C", str(R), *a], capture_output=True, text=True).stdout.strip()
assert git("status", "--porcelain") == "", "检出不干净"
HEAD = git("rev-parse", "--short=8", "HEAD")
ACCEPT = "work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh"
TESTS = ["scripts/tests/clone_source_test.py", "scripts/tests/engine_pids_test.py", "scripts/tests/verdict_rerun_findings_test.py"]
LINE = 'HEAD_SHA="$(git rev-parse --short=8 HEAD 2>/dev/null || true)"'
MUTS = [
 ("Y24", "清单：核对的提交不是 HEAD，是 HEAD~1（照原来的意思；锚点换成提交 L 之后的那一行）", LINE.replace("HEAD 2>", "HEAD~1 2>")),
 ("Y33", "清单：被测的提交读成空串（照原来的意思；锚点换成提交 L 之后的那一行）", 'HEAD_SHA=""'),
]
env = {k: v for k, v in os.environ.items() if not k.startswith("DSH_")}
def run_tests():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *TESTS], cwd=R, env=env, capture_output=True, text=True, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l]
    return r.returncode, tail[-1], sorted(l.split("::")[-1].replace(" - ", "") for l in tail if l.startswith("FAILED"))
p = R / ACCEPT; base = p.read_bytes(); text = base.decode("utf-8")
rc, summ, _ = run_tests()
out = ["# 复核者 33 项里跳过的两项（Y24、Y33），照原来的意思对着现在的写法重做；被测提交 %s（干净检出 %s；作者）" % (HEAD, R),
       "BASELINE rc=%d %s" % (rc, summ)]
assert rc == 0, summ
bad = 0
for name, what, new_line in MUTS:
    assert text.count(LINE) == 1, text.count(LINE)
    p.write_bytes(text.replace(LINE, new_line).encode("utf-8"))
    try:
        rc, summ, failed = run_tests()
    finally:
        p.write_bytes(base)
    v = "KILLED" if rc != 0 else "SURVIVED"; bad += v == "SURVIVED"
    out += ["%s %s %s" % (v, name, what), "    %s" % summ] + ["    FAILED %s" % x for x in failed]
assert p.read_bytes() == base and git("status", "--porcelain") == "", "还原之后检出不干净"
out.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED 0" % (len(MUTS), len(MUTS) - bad, bad))
print("\n".join(out))
sys.exit(1 if bad else 0)
