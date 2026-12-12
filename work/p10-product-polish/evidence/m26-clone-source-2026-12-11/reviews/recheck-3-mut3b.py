import os, subprocess, sys
R = "/tmp/bot-wt/r38-review4"
GF = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
TG = "scripts/tests/ui_footprint_goto_team_test.py"
env = dict(PATH=os.environ["PATH"], HOME="/tmp/r38-review4/home", LANG="C.UTF-8", TMPDIR="/tmp/r38-review4/tmp", PYTHONDONTWRITEBYTECODE="1")
orig = open(os.path.join(R, GF), "rb").read()
MUTS = [
 ("G09", 'return h.some(t => t === "Team") ? "team" : "no"', 'return "team"'),
 ("G10", 'return Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2)', 'return "1 1"'),
 ("G11", '((e.innerText || e.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team"); if (!b) return "";', '.some(() => true); if (!b) return "";'),
 ("G12", "  for i in 1 2 3; do\n    XY=", "  for i in 1 2 3; do\n    [ \"$i\" = 1 ] || break\n    XY="),
]
out = ["# recheck-3 补做：goto_team 的成功条件、坐标（G09–G12）"]
for mid, old, new in MUTS:
    t = orig.decode("utf-8"); n = t.count(old)
    if n != 1:
        out.append("SKIPPED %s（锚点对上 %d 处）" % (mid, n)); continue
    open(os.path.join(R, GF), "wb").write(t.replace(old, new).encode("utf-8"))
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", TG], cwd=R, env=env, capture_output=True, text=True)
    finally:
        open(os.path.join(R, GF), "wb").write(orig)
    ls = [l for l in r.stdout.splitlines() if l.strip()]
    out.append("%s %s  <- %s" % ("KILLED" if r.returncode else "SURVIVED", mid, ls[-1] if ls else ""))
    print(out[-1], flush=True)
open("/tmp/r38-review4/out/mut3b-on-e7ef6275.txt", "w").write("\n".join(out) + "\n")
assert open(os.path.join(R, GF), "rb").read() == orig
print("restored:", repr(subprocess.run(["git", "-C", R, "status", "--porcelain"], capture_output=True, text=True).stdout))

