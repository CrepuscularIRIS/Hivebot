#!/usr/bin/env python3
# recheck-4：goto_team（a592d613 之后）的新变异，10 项。用法：python3 mut4.py <检出> <输出>
import os, subprocess, sys, time
R, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]
GF = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
TG = "scripts/tests/ui_footprint_goto_team_test.py"
env = dict(PATH=os.environ["PATH"], HOME="/tmp/r38-review2/home", LANG="C.UTF-8", TMPDIR="/tmp/r38-review2/tmp", PYTHONDONTWRITEBYTECODE="1")
orig = open(os.path.join(R, GF), "rb").read()
def rep(old, new):
    def f(t):
        assert t.count(old) == 1, (t.count(old), old[:70])
        return t.replace(old, new)
    return f
MUTS = [
 ("H01", "同名的钮又改回取第一个（侧栏里叫 Team 的会话行会被先点到）", rep("const b = all[all.length - 1];", "const b = all[0];")),
 ("H02", "找钮的时候不看可见（去掉 getClientRects 那一条）", rep('const all = [...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && ((e.innerText', 'const all = [...document.querySelectorAll("button")].filter(e => ((e.innerText')),
 ("H03", "找标题的范围缩小成只看 h1", rep('const h = [...document.querySelectorAll("h1,h2,h3,[class*=title]")', 'const h = [...document.querySelectorAll("h1")]')),
 ("H04", "判断标题时不看可见", rep(').filter(e => e.getClientRects().length > 0).map(e => (e.innerText || "").trim()); return h.some', ').map(e => (e.innerText || "").trim()); return h.some')),
 ("H05", "钮找不到的时候乱点（1 1）", rep('[ -n "$XY" ] && $P xy $XY >/dev/null 2>&1', '$P xy ${XY:-1 1} >/dev/null 2>&1')),
 ("H06", "每次等 5 秒", rep("sleep 0.5", "sleep 5")),
 ("H07", "每轮最多等 20 次", rep("for _ in $(seq 1 10); do T=", "for _ in $(seq 1 20); do T=")),
 ("H08", "坐标取左上角而不是中心", rep('Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2)', 'Math.round(r.x) + " " + Math.round(r.y)')),
 ("H09", "第一行的比较改成包含 Team", rep('trim().split("\\n")[0]).trim() === "Team"); const b', 'trim().split("\\n")[0]).trim().includes("Team")); const b')),
 ("H10", "标题判断改成包含", rep('return h.some(t => t === "Team") ? "team" : "no"', 'return h.some(t => t.includes("Team")) ? "team" : "no"')),
]
def run():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", TG], cwd=R, env=env, capture_output=True, text=True)
    ls = [l for l in r.stdout.splitlines() if l.strip()]
    red = [l.split("::")[-1] for l in ls if l.startswith("FAILED")]
    return r.returncode, (ls[-1] if ls else ""), red
lines = ["# recheck-4 的变异检查（review-r38b）：goto_team（a592d613 之后）；检出 %s；共 %d 项" % (os.path.basename(R), len(MUTS))]
rc0, tail0, _ = run(); lines.append("BASELINE rc=%d %s" % (rc0, tail0))
k = s = 0
for mid, what, f in MUTS:
    t = orig.decode("utf-8")
    try: new = f(t)
    except AssertionError as e:
        lines.append("SKIPPED %s %s（锚点对上 %d 处，应 1 处）" % (mid, what, e.args[0][0])); continue
    open(os.path.join(R, GF), "wb").write(new.encode("utf-8"))
    try: rc, tail, red = run()
    finally: open(os.path.join(R, GF), "wb").write(orig)
    v = "KILLED" if rc else "SURVIVED"; k += v == "KILLED"; s += v == "SURVIVED"
    lines += ["%s %s %s" % (v, mid, what), "         %s" % tail] + ["           red: " + x for x in red]
    print(lines[-len(red) - 2], flush=True)
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d" % (len(MUTS), k, s))
open(OUT, "w").write("\n".join(lines) + "\n")
assert open(os.path.join(R, GF), "rb").read() == orig
print("restored:", repr(subprocess.run(["git", "-C", R, "status", "--porcelain"], capture_output=True, text=True).stdout))

