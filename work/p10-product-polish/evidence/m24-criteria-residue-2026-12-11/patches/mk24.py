#!/usr/bin/env python3
"""m24：第 37 轮（K-069 到 K-074）的证据入库。只拷文本、脚本和截图；拷完逐字节核对、按类型数一遍；按值查 key。
用法：python3 mk24.py <检出> [--write]"""
import hashlib, os, shutil, sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
RUN = Path("/tmp/r37-run"); SOAK = Path("/tmp/bot-r37-soak/soak-out"); DEMO = Path("/tmp/bot-r37-demo"); DEMO2 = Path("/tmp/bot-r37-demo-d"); ACC = Path("/tmp/bot-r37-accept")
DST = REPO / "work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11"
key = None
for line in Path("/home/lingxufeng/bot/app/ui/.env").read_text(encoding="utf-8").splitlines():
    if line.startswith("LITELLM_MASTER_KEY="):
        key = line.split("=", 1)[1].strip().strip('"').strip("'")
assert key and len(key) > 20
plan = []   # (源, 入库后的相对路径, 类型)


def add(src, rel, kind="text"):
    plan.append((src, rel, kind))


# 先红后绿的输出
for n in (1, 2, 3, 4, 5, 6, 7):
    add(RUN / ("tdd-red-%d.txt" % n), "tdd/red-%d.txt" % n)
add(RUN / "tdd-green-15.txt", "tdd/green-page-wait-and-guards.txt")
add(RUN / "green-1.txt", "tdd/green-1-first-batch.txt")
add(RUN / "green-2.txt", "tdd/green-2-first-batch.txt")
# 复核返修（22ec65fa）：对着没改的调用处跑，红的那一条就是 K-076 没改完
add(RUN / "tdd-red-9.txt", "tdd/red-9-recheck.txt")
add(RUN / "tdd-green-17.txt", "tdd/green-17-recheck.txt")
# 变异记录和全量测试的输出（按被测提交分）
for name in ("mut-reviewer.txt", "mut-mine.txt", "mut-r37.txt", "pytest-a.txt"):
    add(RUN / name, "mutations/on-9a737779-" + name)
for name in ("mut-r37-b.txt", "mut-r37b.txt", "pytest-b.txt"):
    add(RUN / name, "mutations/on-d24b0f4b-" + name)
for name in ("mut-reviewer-c.txt", "mut-mine-c.txt", "mut-r37-c.txt", "mut-r37b-c.txt", "mut-r37c.txt"):
    add(RUN / name, "mutations/on-5127bdde-" + name)
for name in ("mut-r37-d.txt", "mut-r37b-d.txt", "mut-r37c-d.txt", "pytest-d.txt"):
    add(RUN / name, "mutations/on-61844b06-" + name)
# 20 单元 + 演示 3 遍的重跑（被测提交 9a737779）
for f in ("driver.out", "soak.out", "demo.out"):
    add(RUN / "rerun2" / f, "rerun2/" + f)
for f in sorted(os.listdir(SOAK)):
    if (SOAK / f).is_file() and (SOAK / f).suffix in (".out", ".json"):   # .log 被 .gitignore 的 *.log 挡着，进不了库（内容同 soak.out）
        add(SOAK / f, "rerun2/soak-out/" + f)
for f in sorted(os.listdir(DEMO / "steps")):
    if f.endswith(".txt"):
        add(DEMO / "steps" / f, "rerun2/demo/steps/" + f)
for n in (1, 2, 3):
    base = DEMO / ("run-%d" % n)
    for f in sorted(os.listdir(base)):
        if f.endswith(".txt"):
            add(base / f, "rerun2/demo/run-%d/%s" % (n, f))
    for f in sorted(os.listdir(base / "main-path")):
        if f.endswith(".txt") and (base / "main-path" / f).stat().st_size < 300000:
            add(base / "main-path" / f, "rerun2/demo/run-%d/main-path/%s" % (n, f))
for f in sorted(os.listdir(DEMO / "shots")):
    if f.endswith(".png"):
        add(DEMO / "shots" / f, "rerun2/demo/shots/" + f, "png")
# 入库的验收清单（被测提交 5127bdde）和第 07 步的三遍单独重跑（被测提交 61844b06）
for f in ("summary.txt", "run.out", "driver.out"):
    add(ACC / f, "accept/" + f)
for f in sorted(os.listdir(ACC / "out")):
    if (ACC / "out" / f).is_file() and not f.endswith(".log"):   # exit4-gui.log 同样被 *.log 挡着
        add(ACC / "out" / f, "accept/out/" + f)
for root, _, files in os.walk(ACC / "shots"):
    for f in sorted(files):
        if f.endswith(".png"):
            p = Path(root) / f
            add(p, "accept/" + os.path.relpath(p, ACC), "png")
add(ACC / "rerun-07.driver", "accept/rerun-07.driver")
for n in (1, 2, 3):
    base = ACC / ("rerun-07-%d" % n)
    add(base / "07-ui-footprint.txt", "accept/" + ("rerun-07-%d" % n) + "/07-ui-footprint.txt")
    for root, _, files in os.walk(base):
        for f in sorted(files):
            if f.endswith(".png"):
                p = Path(root) / f
                add(p, "accept/" + os.path.relpath(p, ACC), "png")
# 演示 3 遍在最后的提交（61844b06）上的重跑：目录结构和上面那份演示一样
for f in ("driver.out", "demo.out"):
    add(RUN / "rerun2d" / f, "rerun3/" + f)
for f in sorted(os.listdir(DEMO2 / "steps")):
    if f.endswith(".txt"):
        add(DEMO2 / "steps" / f, "rerun3/demo/steps/" + f)
for n in (1, 2, 3):
    base = DEMO2 / ("run-%d" % n)
    for f in sorted(os.listdir(base)):
        if f.endswith(".txt"):
            add(base / f, "rerun3/demo/run-%d/%s" % (n, f))
    for f in sorted(os.listdir(base / "main-path")):
        if f.endswith(".txt") and (base / "main-path" / f).stat().st_size < 300000:
            add(base / "main-path" / f, "rerun3/demo/run-%d/main-path/%s" % (n, f))
for f in sorted(os.listdir(DEMO2 / "shots")):
    if f.endswith(".png"):
        add(DEMO2 / "shots" / f, "rerun3/demo/shots/" + f, "png")
# 真界面上读到的钮的文字、调试那一遍的输出
add(RUN / "nav-dump.txt", "probe/nav-dump.txt")
add(RUN / "foot-dbg.out", "probe/gui-footprint-on-5127bdde-debug-run.txt")
# ---- 只读审查的返修（3a851ca0）----
add(RUN / "tdd-red-8.txt", "tdd/red-8-rework.txt")
add(RUN / "tdd-green-16.txt", "tdd/green-16-rework.txt")
for name in ("mut-r37f", "mut-r37c", "mut-r37b", "mut-r37", "mut-reviewer-r37", "mut-mine-r37"):
    add(RUN / "mut-f" / (name + ".txt"), "mutations/on-3a851ca0-" + name + ".txt")
    add(RUN / "mut-f" / (name + ".log"), "mutations/on-3a851ca0-" + name + ".log.txt")   # 每份脚本自己的输出（.log 进不了库，所以加 .txt）
add(RUN / "pytest-f.txt", "mutations/on-3a851ca0-pytest-f.txt")
add(RUN / "pytest-e.txt", "mutations/on-6a1b916f-pytest-e.txt")
add(RUN / "model-check-e.out", "mutations/on-6a1b916f-model-check-e.txt")
add(RUN / "pytest-g.txt", "mutations/on-87661a7b-pytest-g.txt")
add(RUN / "model-check-g.out", "mutations/on-87661a7b-model-check-g.txt")
RV = RUN / "run-v"   # 复核返修提交 22ec65fa 的干净检出上跑的
for f, rel in (("pytest.txt", "on-22ec65fa-pytest.txt"), ("model-check.txt", "on-22ec65fa-model-check.txt"),
               ("mut-r37v.txt", "on-22ec65fa-mut-r37v.txt"), ("mut-r37v.log", "on-22ec65fa-mut-r37v.log.txt")):
    add(RV / f, "mutations/" + rel)
RF = ACC / "rerun-f"
add(RF / "rerun-07.driver", "rerun4/foot.driver")
for n in (1, 2, 3):
    add(RF / ("rerun-07-%d" % n) / "07-ui-footprint.txt", "rerun4/foot-%d/07-ui-footprint.txt" % n)
    for f in sorted(os.listdir(RF / ("rerun-07-%d" % n) / "shots")):
        if f.endswith(".png"):
            add(RF / ("rerun-07-%d" % n) / "shots" / f, "rerun4/foot-%d/shots/%s" % (n, f), "png")
SOAKF = Path("/tmp/bot-r37-soak-f/soak-out"); SOAKD = RUN / "soak-f"
for f in ("driver.out", "soak.out"):
    add(SOAKD / f, "rerun4/soak/" + f)
for f in sorted(os.listdir(SOAKF)):
    if (SOAKF / f).is_file() and (SOAKF / f).suffix in (".out", ".json"):
        add(SOAKF / f, "rerun4/soak/soak-out/" + f)
# 复核返修之后的第 07 步重跑（被测 22ec65fa，同一个 home）
RVF = ACC / "rerun-v"
add(RVF / "rerun-07.driver", "rerun5/foot.driver")
for n in (1, 2, 3):
    add(RVF / ("rerun-07-%d" % n) / "07-ui-footprint.txt", "rerun5/foot-%d/07-ui-footprint.txt" % n)
    for f in sorted(os.listdir(RVF / ("rerun-07-%d" % n) / "shots")):
        if f.endswith(".png"):
            add(RVF / ("rerun-07-%d" % n) / "shots" / f, "rerun5/foot-%d/shots/%s" % (n, f), "png")
# 只读审查者的记录，原样入库（recheck.md 复核之后才有）
REV = Path("/tmp/r37-review")
for name, rel in (("review.md", "review-1.md"), ("recheck.md", "recheck-1.md"), ("mutate.py", "reviewer-mutate.py")):
    if (REV / name).exists():
        add(REV / name, "reviews/" + rel)
for name, rel in (("recheck-2.md", "recheck-2.md"), ("recheck-mutate.py", "recheck-mutate.py"),
                  ("mutations2.log", "recheck-mutations.log.txt"), ("recheck2-mutate.py", "recheck2-mutate.py"),
                  ("mutations3.log", "recheck2-mutations.log.txt"), ("mutations3.done", "recheck2-mutations.done.txt")):
    if (REV / name).exists():
        add(REV / name, "reviews/" + rel)
for sub, rel in (("mutations", "reviewer-mutations"), ("author-mut", "reviewer-reran-author-scripts"), ("tests", "reviewer-tests"),
                 ("mutations2", "recheck-mutations"), ("author-mut2", "recheck-reran-author-scripts"), ("tests2", "recheck-tests"),
                 ("mutations3", "recheck2-mutations"), ("author-mut3", "recheck2-reran-author-scripts"), ("tests3", "recheck2-tests")):
    if not (REV / sub).is_dir():
        continue
    for f in sorted(os.listdir(REV / sub)):
        if (REV / sub / f).is_file() and not f.endswith(".log"):   # .log 被 .gitignore 挡着
            add(REV / sub / f, "reviews/" + rel + "/" + f)
for f in ("scan.py", "scan2.py", "audit.sh", "audit2.sh", "audit3.sh", "run-tests.sh", "emptyprobe.sh"):
    add(REV / f, "reviews/reviewer-tools/" + f)
for f in ("recheck-readings.py", "recheck-run-tests.sh", "recheck-author-mut.sh", "scan3.py",
          "recheck2-run-tests.sh", "recheck2-mut.sh", "recheck2-e2e.sh", "recheck2-collect.py", "recheck2-mutate-r37v-copy.py", "p-empty.sh", "p-exit1.sh"):
    add(REV / f, "reviews/reviewer-tools/" + f)
add(RUN / "review-prompt.md", "patches/review-prompt.md")
add(RUN / "recheck-prompt.md", "patches/recheck-prompt.md")
add(RUN / "recheck2-prompt.md", "patches/recheck2-prompt.md")
# 补丁、变异、读数、探针脚本
for f in sorted(os.listdir(RUN)):
    if f.endswith((".py", ".sh")) and not f.startswith(("fix-c5fix",)):
        add(RUN / f, "patches/" + f)
add(RUN / "readings37.out", "patches/readings37.out")
add(Path("/tmp/r32-run/accept-run.sh"), "patches/accept-run.sh")   # 和 m23 归档的那一份逐字节相同
add(RUN / "pr-body.md", "patches/pr-body.md") if (RUN / "pr-body.md").exists() else None

png_src = {"rerun2": sum(1 for f in os.listdir(DEMO / "shots") if f.endswith(".png")),
           "rerun3": sum(1 for f in os.listdir(DEMO2 / "shots") if f.endswith(".png")),
           "accept": sum(1 for root, _, files in os.walk(ACC / "shots") for f in files if f.endswith(".png")),
           "rerun": sum(1 for n in (1, 2, 3) for root, _, files in os.walk(ACC / ("rerun-07-%d" % n)) for f in files if f.endswith(".png")),
           "rerun-f": sum(1 for root, _, files in os.walk(ACC / "rerun-f") for f in files if f.endswith(".png")),
           "rerun-v": sum(1 for root, _, files in os.walk(ACC / "rerun-v") for f in files if f.endswith(".png"))}
rels = [r for _, r, _ in plan]
assert len(rels) == len(set(rels)), "入库后的路径有重复：%s" % sorted({r for r in rels if rels.count(r) > 1})
print("计划：文本和脚本", sum(1 for x in plan if x[2] == "text"), "截图", sum(1 for x in plan if x[2] == "png"), "；源目录里的截图", png_src)
assert sum(1 for x in plan if x[2] == "png") == sum(png_src.values()), "截图清单和源目录对不上"
bad = 0
for s, rel, kind in plan:
    assert s.is_file(), s
    b = s.read_bytes()
    if kind == "text":
        t = b.decode("utf-8")          # 严格解码，解不了就停
        if key in t:
            print("KEY IN", s); bad += 1
    if WRITE:
        d = DST / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_bytes(b)
        if hashlib.sha256(d.read_bytes()).digest() != hashlib.sha256(b).digest():
            print("COPY DIFF", rel); bad += 1
assert bad == 0, bad
if WRITE:
    files = [os.path.relpath(Path(r) / f, DST) for r, _, fs in os.walk(DST) for f in fs]
    extra = sorted(set(files) - set(rels) - {"README.md", "SHA256SUMS"})
    print("入库后目录里的文件", len(files), "（计划", len(plan), "，另有 README.md / SHA256SUMS）；不在计划里的：", extra[:12])
    assert not extra, extra
    print("其中截图", sum(1 for x in plan if x[2] == "png"))
