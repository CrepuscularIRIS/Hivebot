#!/usr/bin/env python3
# recheck-2 补做：M08、M17 换成唯一的锚点（/tmp/r38-review3/mut2.py 里这两项锚点不唯一被跳过）
import os, subprocess, sys, time
R, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]
FB, CP = "scripts/fresh-boot.sh", "work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-probe.mjs"
TFE, TCP = "scripts/tests/fresh_boot_evidence_test.py", "scripts/tests/crash_probe_test.py"
env = dict(PATH=os.environ["PATH"], HOME="/tmp/r38-review3/home", LANG="C.UTF-8", TMPDIR="/tmp/r38-review3/tmp", PYTHONDONTWRITEBYTECODE="1")
ORIG = {p: open(os.path.join(R, p), "rb").read() for p in (FB, CP)}
def rep(old, new):
    def f(t):
        assert t.count(old) == 1, (t.count(old), old[:60])
        return t.replace(old, new)
    return f
MUTS = [
 ("M08", FB, "只等一次（40 次改成 1 次）", rep("ok=3\nfor i in $(seq 1 40); do\n  OUT=$(probe --work-status W1)", "ok=3\nfor i in $(seq 1 1); do\n  OUT=$(probe --work-status W1)"), [TFE]),
 ("M17", CP, "求值出错时把上一次的返回清掉", rep("} catch (e) { lastPollErr = String(e && e.message ? e.message : e).slice(0, 120) }\n      if (last.includes", "} catch (e) { last = ''; lastPollErr = String(e && e.message ? e.message : e).slice(0, 120) }\n      if (last.includes"), [TCP]),
 ("M19", FB, "读不到（退出码 4）的时候不说原因、直接往下比", rep('  *) echo "注意（A4.1）：$OUT——', '  4) echo "注意（A4.1）";;\n  *) echo "注意（A4.1）：$OUT——'), [TFE]),
]
def run(tests):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests], cwd=R, env=env, capture_output=True, text=True)
    ls = [l for l in r.stdout.splitlines() if l.strip()]
    red = ["FAILED" + l.split("FAILED", 1)[1].split(" ")[1] if "FAILED" in l else l for l in ls if l.startswith("FAILED") or l.startswith("ERROR")]
    red = [l.split(" ")[1] for l in ls if l.startswith("FAILED")]
    summ = [l for l in ls if " passed" in l or " failed" in l][-1:]
    return r.returncode, (summ[0] if summ else ls[-1]), red
lines = ["# recheck-2 的变异检查补做（M08、M17、M19）；检出 %s；共 %d 项" % (os.path.basename(R), len(MUTS))]
k = s = 0
for mid, path, what, f, tests in MUTS:
    t0 = time.time(); src = ORIG[path].decode("utf-8")
    try: new = f(src)
    except AssertionError as e:
        lines.append("SKIPPED %s %s（锚点对上 %d 处，应 1 处）" % (mid, what, e.args[0][0])); continue
    open(os.path.join(R, path), "wb").write(new.encode("utf-8"))
    try: rc, tail, red = run(tests)
    finally: open(os.path.join(R, path), "wb").write(ORIG[path])
    v = "KILLED" if rc != 0 else "SURVIVED"; k += v == "KILLED"; s += v == "SURVIVED"
    lines += ["%s %s %s" % (v, mid, what), "         %s in %.1fs" % (tail, time.time() - t0)] + ["           red: " + x for x in red]
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d" % (len(MUTS), k, s))
open(OUT, "w").write("\n".join(lines) + "\n")
for p, b in ORIG.items(): assert open(os.path.join(R, p), "rb").read() == b, p
print("restored; git status: %r" % subprocess.run(["git", "-C", R, "status", "--porcelain"], capture_output=True, text=True).stdout)

