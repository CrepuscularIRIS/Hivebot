#!/usr/bin/env python3
# recheck-3：对第二次复核之后新写的判据（fresh-boot.sh 的 4) 那一支、work_status 的连接、gui-footprint-check.sh 的 goto_team）和钉住时间常数的断言做变异。
# 用法：python3 mut3.py <检出> <输出文件>。每项跑完按字节还原。
import os, subprocess, sys, time
R, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]
FB, FE, CP = "scripts/fresh-boot.sh", "scripts/fresh_boot_evidence.py", "work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-probe.mjs"
GF = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
TFE, TCP, TG = "scripts/tests/fresh_boot_evidence_test.py", "scripts/tests/crash_probe_test.py", "scripts/tests/ui_footprint_goto_team_test.py"
env = dict(PATH=os.environ["PATH"], HOME="/tmp/r38-review4/home", LANG="C.UTF-8", TMPDIR="/tmp/r38-review4/tmp", PYTHONDONTWRITEBYTECODE="1")
FILES = (FB, FE, CP, GF)
ORIG = {p: open(os.path.join(R, p), "rb").read() for p in FILES}
def rep(old, new):
    def f(t):
        assert t.count(old) == 1, (t.count(old), old[:70])
        return t.replace(old, new)
    return f
L4 = '  4) echo "注意（A4.1）：读不到 worker 接的第一件委派的状态——$OUT；这一步照旧往下走，后面第 5 步要是不过先看这里";;\n'
MUTS = [
 ("W01", FB, "4) 那一行不带原因（M19 照原意重做：把带原因的那一句换掉）", rep(L4, '  4) echo "注意（A4.1）";;\n'), [TFE]),
 ("W02", FB, "4) 那一行挪到 *) 后面（轮不到执行）", rep(L4 + '  *) echo "注意（A4.1）：$OUT——', '  *) echo "注意（A4.1）：$OUT——'), [TFE]),
 ("W03", FB, "4) 那一行说成「还没有做完」", rep(L4, '  4) echo "注意（A4.1）：$OUT——停引擎的时候 worker 接的第一件委派还没有做完";;\n'), [TFE]),
 ("W04", FB, "每次等 30 秒", rep("  sleep 3\n  done\n  case \"$ok\" in", "  sleep 30\n  done\n  case \"$ok\" in"), [TFE]),
 ("W05", FE, "连接出错不算读不到（except 去掉）", rep("    except sqlite3.Error as e:\n        return None,", "    except KeyError as e:\n        return None,"), [TFE]),
 ("W06", FE, "finally 里不管有没有连上都 close", rep("        if con is not None:\n            con.close()", "        con.close()"), [TFE]),
 ("W07", FE, "连接挪回 try 外面", rep("    con = None\n    try:\n        con = sqlite3.connect(\"file:{}?mode=ro\".format(db), uri=True, timeout=5)", "    con = sqlite3.connect(\"file:{}?mode=ro\".format(db), uri=True, timeout=5)\n    try:"), [TFE]),
 ("G01", GF, "goto_team：试的次数 3 → 5", rep('  for i in 1 2 3; do\n    XY=', '  for i in 1 2 3 4 5; do\n    XY='), [TG]),
 ("G02", GF, "goto_team：第一行的比较放宽成以 Team 开头", rep('trim().split("\\n")[0]).trim() === "Team"); if (!b) return "";', 'trim().split("\\n")[0]).trim().startsWith("Team"); if (!b) return "";'), [TG]),
 ("G03", GF, "goto_team：不点坐标（把点那一句去掉）", rep('    [ -n "$XY" ] && $P xy $XY >/dev/null 2>&1\n', ''), [TG]),
 ("G04", GF, "goto_team：点了不等页面切过去就算成功", rep('    for _ in $(seq 1 10); do T=', '    for _ in $(seq 1 0); do T='), [TG]),
 ("G05", GF, "goto_team：比的是整段文字（不看第一行）", rep('((e.innerText || e.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team"); if (!b)', '((e.innerText || e.getAttribute("aria-label") || "").trim() === "Team"); if (!b)'), [TG]),
 ("G06", GF, "goto_team：回到探针的按文字点", rep('    [ -n "$XY" ] && $P xy $XY >/dev/null 2>&1\n', '    $P click button \'Team\' >/dev/null\n'), [TG]),
 ("G07", GF, "goto_team：等页面切过去每轮只等 1 次", rep('    for _ in $(seq 1 10); do T=', '    for _ in $(seq 1 1); do T='), [TG]),
 ("G08", GF, "goto_team：不等页面切过去也返回 0（去掉 return 1）", rep("  done\n  return 1\n}\n# 页面切过去", "  done\n  return 0\n}\n# 页面切过去"), [TG]),
]
def run(tests):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests], cwd=R, env=env, capture_output=True, text=True)
    ls = [l for l in r.stdout.splitlines() if l.strip()]
    summ = [l for l in ls if " passed" in l or " failed" in l or " error" in l][-1:]
    red = [l.split(" ")[1] for l in ls if l.startswith("FAILED")]
    return r.returncode, (summ[0] if summ else ls[-1]), red
lines = ["# recheck-3 的变异检查（review-r38b）；检出 %s；共 %d 项" % (os.path.basename(R), len(MUTS))]
k = s = 0
rc0, tail0, _ = run([TFE, TCP, TG]); lines.append("BASELINE rc=%d %s" % (rc0, tail0))
if rc0 != 0:
    lines.append("基线就不过，停"); open(OUT, "w").write("\n".join(lines) + "\n"); sys.exit(1)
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
    print(lines[-len(red) - 2], flush=True)
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d" % (len(MUTS), k, s))
open(OUT, "w").write("\n".join(lines) + "\n")
for p, b in ORIG.items(): assert open(os.path.join(R, p), "rb").read() == b, p
print("restored; git status: %r" % subprocess.run(["git", "-C", R, "status", "--porcelain"], capture_output=True, text=True).stdout)

