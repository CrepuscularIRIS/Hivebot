# -*- coding: utf-8 -*-
from pathlib import Path
p = Path('/tmp/r37-run/mk24.py'); s = p.read_text(encoding='utf-8')
a = '# 补丁、变异、读数、探针脚本\n'
assert s.count(a) == 1
b = '''# ---- 只读审查的返修（3a851ca0）----
add(RUN / "tdd-red-8.txt", "tdd/red-8-rework.txt")
add(RUN / "tdd-green-16.txt", "tdd/green-16-rework.txt")
for name in ("mut-r37f", "mut-r37c", "mut-r37b", "mut-r37", "mut-reviewer-r37", "mut-mine-r37"):
    add(RUN / "mut-f" / (name + ".txt"), "mutations/on-3a851ca0-" + name + ".txt")
    add(RUN / "mut-f" / (name + ".log"), "mutations/on-3a851ca0-" + name + ".log.txt")   # 每份脚本自己的输出（.log 进不了库，所以加 .txt）
add(RUN / "pytest-f.txt", "mutations/on-3a851ca0-pytest-f.txt")
add(RUN / "pytest-e.txt", "mutations/on-6a1b916f-pytest-e.txt")
add(RUN / "model-check-e.out", "mutations/on-6a1b916f-model-check-e.txt")
RF = ACC / "rerun-f"
add(RF / "rerun-07.driver", "rerun4/foot.driver")
for n in (1, 2, 3):
    add(RF / ("rerun-07-%d" % n) / "07-ui-footprint.txt", "rerun4/foot-%d/07-ui-footprint.txt" % n)
    for f in sorted(os.listdir(RF / ("rerun-07-%d" % n) / "shots/foot")):
        if f.endswith(".png"):
            add(RF / ("rerun-07-%d" % n) / "shots/foot" / f, "rerun4/foot-%d/shots/foot/%s" % (n, f), "png")
SOAKF = Path("/tmp/bot-r37-soak-f/soak-out"); SOAKD = RUN / "soak-f"
for f in ("driver.out", "soak.out"):
    add(SOAKD / f, "rerun4/soak/" + f)
for f in sorted(os.listdir(SOAKF)):
    if (SOAKF / f).is_file() and (SOAKF / f).suffix in (".out", ".json"):
        add(SOAKF / f, "rerun4/soak/soak-out/" + f)
# 只读审查者的记录，原样入库（recheck.md 复核之后才有）
REV = Path("/tmp/r37-review")
for name, rel in (("review.md", "review-1.md"), ("recheck.md", "recheck-1.md"), ("mutate.py", "reviewer-mutate.py")):
    if (REV / name).exists():
        add(REV / name, "reviews/" + rel)
for sub, rel in (("mutations", "reviewer-mutations"), ("author-mut", "reviewer-reran-author-scripts"), ("tests", "reviewer-tests")):
    for f in sorted(os.listdir(REV / sub)):
        if (REV / sub / f).is_file():
            add(REV / sub / f, "reviews/" + rel + "/" + f)
for f in ("scan.py", "scan2.py", "audit.sh", "audit2.sh", "audit3.sh", "run-tests.sh", "emptyprobe.sh"):
    add(REV / f, "reviews/reviewer-tools/" + f)
add(RUN / "review-prompt.md", "patches/review-prompt.md")
''' + a
s = s.replace(a, b)
a2 = '"rerun": sum(1 for n in (1, 2, 3) for root, _, files in os.walk(ACC / ("rerun-07-%d" % n)) for f in files if f.endswith(".png"))}'
assert s.count(a2) == 1
s = s.replace(a2, a2[:-1] + ',\n           "rerun-f": sum(1 for root, _, files in os.walk(ACC / "rerun-f") for f in files if f.endswith(".png"))}')
p.write_text(s, encoding='utf-8')
import ast; ast.parse(s); print('mk24 extended')
