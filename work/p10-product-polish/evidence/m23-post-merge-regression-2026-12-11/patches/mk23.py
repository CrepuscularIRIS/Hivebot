"""m23：PR #66 合并后回测的证据入库（只拷文本和截图；拷完逐字节核对、按类型数一遍；按值查 key）。"""
import os, shutil, sys, hashlib
from pathlib import Path
REPO = Path(sys.argv[1]); SRC = Path("/tmp/r36-postmerge"); WRITE = "--write" in sys.argv
DST = REPO / "work/p10-product-polish/evidence/m23-post-merge-regression-2026-12-11"
key = None
for line in Path("/home/lingxufeng/bot/app/ui/.env").read_text(encoding="utf-8").splitlines():
    if line.startswith("LITELLM_MASTER_KEY="): key = line.split("=", 1)[1].strip().strip('"').strip("'")
assert key and len(key) > 20
plan = []   # (src, dst_rel, kind)
for rel in ("summary.txt", "run.out", "driver.out"):
    plan.append((SRC / rel, "run/" + rel, "text"))
for p in sorted((SRC / "out").iterdir()):
    if p.is_file() and p.suffix != ".log": plan.append((p, "run/out/" + p.name, "text"))
for n in (1, 2, 3):
    plan.append((SRC / ("rerun-07-%d/07-ui-footprint.txt" % n), "rerun-07/out-%d.txt" % n, "text"))
for root, _, files in os.walk(SRC / "shots"):
    for f in sorted(files):
        if f.lower().endswith(".png"):
            p = Path(root) / f; plan.append((p, "run/" + os.path.relpath(p, SRC), "png"))
for n in (1, 2, 3):
    base = SRC / ("rerun-07-%d" % n)
    for root, _, files in os.walk(base):
        for f in sorted(files):
            if f.lower().endswith(".png"):
                p = Path(root) / f; plan.append((p, os.path.relpath(p, SRC), "png"))
plan.append((Path("/tmp/r36-run/pytest-main.txt"), "pytest-main.txt", "text"))
plan.append((Path("/tmp/r36-run/mct-main.txt"), "model-check-main.txt", "text"))
src_png = sum(1 for root, _, files in os.walk(SRC / "shots") for f in files if f.lower().endswith(".png")) + sum(1 for n in (1, 2, 3) for root, _, files in os.walk(SRC / ("rerun-07-%d" % n)) for f in files if f.lower().endswith(".png"))
print("计划：文本", sum(1 for x in plan if x[2] == "text"), "截图", sum(1 for x in plan if x[2] == "png"), "；源目录里清单自己的截图", src_png)
assert src_png == sum(1 for x in plan if x[2] == "png"), "截图清单和源目录对不上"
bad = 0
for s, rel, kind in plan:
    assert s.is_file(), s
    b = s.read_bytes()
    if kind == "text":
        t = b.decode("utf-8")          # 严格解码，解不了就停
        if key in t: print("KEY IN", s); bad += 1
    d = DST / rel
    if WRITE:
        d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(b)
        if hashlib.sha256(d.read_bytes()).digest() != hashlib.sha256(b).digest(): print("COPY DIFF", rel); bad += 1
assert bad == 0, bad
if WRITE:
    n = sum(1 for root, _, files in os.walk(DST) for f in files)
    print("入库", n, "个文件（计划", len(plan), "）；其中截图", sum(1 for root, _, files in os.walk(DST) for f in files if f.endswith(".png")))
    assert n == len(plan)
    print(sorted(os.path.relpath(Path(r).parent, DST) if "/shots/" in r else r for _, r, k in plan if k == "png"))
