#!/usr/bin/env python3
"""第三次复核者 mut3.py 里因为 goto_team 的写法变了（第三次复核第 6 条之后）锚点对不上的三项（G01、G02、G05），照原意对着现在的写法重做。
用法：python3 mutate-r38f.py <检出>；有存活或跳过退出 1。"""
import os, subprocess, sys
R = os.path.abspath(sys.argv[1])
GF = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
TG = "scripts/tests/ui_footprint_goto_team_test.py"
env = dict(PATH=os.environ["PATH"], HOME="/tmp/r38-review4/home", LANG="C.UTF-8", TMPDIR="/tmp/r38-review4/tmp", PYTHONDONTWRITEBYTECODE="1")
orig = open(os.path.join(R, GF), "rb").read()
A1 = '  for i in 1 2 3; do\n    # 同名的钮取页面顺序里的最后一个'
A2 = '.trim().split("\\n")[0]).trim() === "Team"); const b = all[all.length - 1]; if (!b) return "";'
MUTS = [
    ("G01", "试的次数 3 → 5", (A1, '  for i in 1 2 3 4 5; do\n    # 同名的钮取页面顺序里的最后一个')),
    ("G02", "第一行的比较放宽成以 Team 开头", (A2, A2.replace('trim() === "Team"', 'trim().startsWith("Team")'))),
    ("G05", "比的是整段文字（不看第一行）", ('((e.innerText || e.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team"); const b = all[all.length - 1]; if (!b) return "";',
                                            '((e.innerText || e.getAttribute("aria-label") || "").trim()) === "Team"); const b = all[all.length - 1]; if (!b) return "";')),
]
out = ["# 第三次复核者的 G01、G02、G05 照原意对着现在的写法重做（%s）" % os.path.basename(R)]
base = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", TG], cwd=R, env=env, capture_output=True, text=True)
out.append("基线 " + (base.stdout.strip().splitlines() or ["?"])[-1])
assert base.returncode == 0
killed = survived = 0
for mid, what, (old, new) in MUTS:
    t = orig.decode("utf-8")
    n = t.count(old)
    if n != 1:
        out.append("SKIPPED %s（锚点对上 %d 处）" % (mid, n)); survived += 1; continue
    open(os.path.join(R, GF), "wb").write(t.replace(old, new).encode("utf-8"))
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", TG], cwd=R, env=env, capture_output=True, text=True)
    finally:
        open(os.path.join(R, GF), "wb").write(orig)
    ls = [l for l in r.stdout.splitlines() if l.strip()]
    red = [l for l in r.stdout.splitlines() if l.startswith("FAILED")]
    out.append("%s %s %s" % ("KILLED" if r.returncode else "SURVIVED", mid, what))
    for l in red:
        out.append("           red: " + l[len("FAILED "):].split(" - ")[0])
    out.append("           " + (ls[-1] if ls else ""))
    killed += bool(r.returncode); survived += (not r.returncode)
assert open(os.path.join(R, GF), "rb").read() == orig
out.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED 0" % (len(MUTS), killed, survived))
open("/tmp/r38-run/mut3-redo-on-T.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
sys.exit(1 if survived else 0)
