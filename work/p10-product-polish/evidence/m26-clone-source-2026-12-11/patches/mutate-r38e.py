#!/usr/bin/env python3
"""作者对 K-081 那三处改动（c246752e）和第二次复核之后补的改动（27e718e3）自己做的变异。
用法：python3 mutate-r38e.py <干净检出>。每项按字节改一处 → 跑 fresh_boot_evidence_test 和 crash_probe_test（E03 只跑那一条静态的，否则循环会真睡）→ 按字节还原。
复核者（review-r38b）的第二批 21 项（/tmp/r38-review3/mut2.py、mut2b.py）原样重跑的记录另收；这里补的是它那批没有的。"""
import os, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve()
def git(*a): return subprocess.run(["git", "-C", str(R), *a], capture_output=True, text=True).stdout.strip()
assert git("status", "--porcelain") == "", "检出不干净"
HEAD = git("rev-parse", "--short=8", "HEAD")
FB, FE = "scripts/fresh-boot.sh", "scripts/fresh_boot_evidence.py"
CP = "work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-probe.mjs"
T = ["scripts/tests/fresh_boot_evidence_test.py", "scripts/tests/crash_probe_test.py"]
CONNECT = '        con = sqlite3.connect("file:{}?mode=ro".format(db), uri=True, timeout=5)   # 连接本身出错也算读不到（退出码 4），不是 traceback\n'
ARM4 = '  4) echo "注意（A4.1）：读不到 worker 接的第一件委派的状态——$OUT；这一步照旧往下走，后面第 5 步要是不过先看这里";;\n'
MUTS = [
 ("E01", FE, "连接又挪回 try 外面（连接本身出错时是一段 traceback、退出码 1）",
  "    con = None\n    try:\n" + CONNECT, "    con = None\n" + CONNECT.replace("        con = sqlite3.connect", "    con = sqlite3.connect").replace("   # 连接本身出错也算读不到（退出码 4），不是 traceback", "") + "    try:\n", None),
 ("E02", FB, "A4.1 读不到（退出码 4）的那一行删掉，又说成「还没有做完」", ARM4, "", None),
 ("E03", FB, "A4.1 每次等 30 秒（说明里写的是最多 120 秒）", '  [ "$ok" -ne 3 ] && break\n  sleep 3\n', '  [ "$ok" -ne 3 ] && break\n  sleep 30\n', "at_most_two_minutes"),
 ("E04", FB, "A4.1 最多等 400 次（说明里写的是最多 120 秒）", 'for i in $(seq 1 40); do\n  OUT=$(probe --work-status W1)', 'for i in $(seq 1 400); do\n  OUT=$(probe --work-status W1)', "at_most_two_minutes"),
 ("E05", CP, "newpart-idle 成功时只带回返回的前 10 个字", '{ v = last.slice(0, 160); break }', '{ v = last.slice(0, 10); break }', None),
 ("E06", FE, "--work-status 读不到时不打原因", 'print("{}={}".format(ref, status) if status is not None else "work-status=unknown reason={}".format(why))', 'print("{}={}".format(ref, status) if status is not None else "work-status=unknown")', None),
]
env = {k: v for k, v in os.environ.items() if not k.startswith("DSH_")}
def run(k=None):
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *T] + (["-k", k] if k else [])
    r = subprocess.run(cmd, cwd=R, env=env, capture_output=True, text=True, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR")) or " passed" in l or " failed" in l or " error" in l]
    last = tail[-1] if tail else (r.stdout.strip().splitlines() or ["<没有输出>"])[-1]       # 第一版在这里取 tail[-1] 取空了：E01 改出来的是缩进错，pytest 报的是 error
    return r.returncode, last, sorted(l.split("::")[-1].replace(" - ", "") for l in tail if l.startswith(("FAILED", "ERROR")))
rc, summ, _ = run()
out = ["# 作者对 K-081 那三处改动做的变异；被测提交 %s（干净检出 %s；mutate-r38e.py）" % (HEAD, R), "BASELINE rc=%d %s" % (rc, summ)]
assert rc == 0, summ
bad = 0
for mid, rel, what, old, new, k in MUTS:
    p = R / rel; base = p.read_bytes(); text = base.decode("utf-8")
    assert text.count(old) == 1, (mid, text.count(old))
    p.write_bytes(text.replace(old, new).encode("utf-8"))
    try:
        rc, summ, failed = run(k)
    finally:
        p.write_bytes(base)
    v = "KILLED" if rc != 0 else "SURVIVED"; bad += v == "SURVIVED"
    out += ["%s %s %s" % (v, mid, what), "    %s" % summ] + ["    FAILED %s" % x for x in failed]
assert git("status", "--porcelain") == "", "还原之后检出不干净"
out.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED 0" % (len(MUTS), len(MUTS) - bad, bad))
print("\n".join(out))
sys.exit(1 if bad else 0)
