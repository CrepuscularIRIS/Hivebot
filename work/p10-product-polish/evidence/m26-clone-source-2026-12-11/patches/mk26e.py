#!/usr/bin/env python3
"""mk26e：第三次复核之后的一批入库（review-r38b 的 recheck-3、提交 T 的变异和先红后绿、第八遍、PR 头 e7ef6275 上的全量）。
用法：python3 mk26e.py <检出> [--write]。干跑时检查：UTF-8、key 不在、个人路径（patches/、reviews/ 之外不许有）、被测检出的路径不进清单输出、目标路径不重复。"""
import hashlib, io, os, re, sys
from pathlib import Path
WRITE = "--write" in sys.argv[1:]
R = Path(sys.argv[1]).resolve()
M = R / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
RUN = Path("/tmp/r38-run")
RV = Path("/tmp/r38-review4")
RV2 = Path("/tmp/r38-review2")
key = ""
for line in io.open("/home/lingxufeng/bot/app/ui/.env", encoding="utf-8"):
    if line.startswith("LITELLM_MASTER_KEY="):
        key = line.split("=", 1)[1].strip().strip('"').strip("'")
assert key
H8T = "a592d613"; CK = "/tmp/bot-wt/r38q2"; p8 = "rerun-accept-8/"
plan = []


def add(src, rel):
    assert src.is_file(), src
    plan.append((src, rel))


def tree(d, pre):
    for q in sorted(Path(d).rglob("*")):
        if q.is_file() and q.suffix != ".log":
            add(q, pre + str(q.relative_to(d)))


# ---- 第三次复核：它的记录
add(RV2 / "recheck-3.md", "reviews/recheck-3.md")
add(RUN / "recheck3-prompt-sent.md", "reviews/recheck3-prompt.md")
add(RV / "mut2.py", "reviews/recheck-3-mut2.py")
add(RV / "mut3.py", "reviews/recheck-3-mut3.py")
add(RV / "mut3b.py", "reviews/recheck-3-mut3b.py")
for name in ("mut2-on-e7ef6275.txt", "mut2b-on-e7ef6275.txt", "mut3-on-e7ef6275.txt", "mut3b-on-e7ef6275.txt", "tests-baseline.txt"):
    add(RV / "out" / name, "reviews/recheck-3-out/" + name)
# ---- 作者在提交 T 上重跑它的 goto_team 变异；先红后绿
add(RUN / "mut3-on-T.txt", "mutations/on-%s-mut3.txt" % H8T)
add(RUN / "mut3b-on-T.txt", "mutations/on-%s-mut3b.txt" % H8T)
add(RUN / "mut3-redo-on-T.txt", "mutations/on-%s-mut3-redo.txt" % H8T)
add(RUN / "mut3-mine.py", "patches/mut3-on-T.py")
add(RUN / "mut3b-mine.py", "patches/mut3b-on-T.py")
add(RUN / "tdd-red-15.txt", "tdd/red-15-goto-team-pin-first-version.txt")
add(RUN / "tdd-green-15.txt", "tdd/green-15-goto-team-pin.txt")
add(RUN / "guard-t.txt", "tdd/guard-after-t.txt")
# ---- PR 头 e7ef6275 的干净检出上的全量
HF = RUN / "headr-full"
d = (HF / "pytest.txt").read_text(encoding="utf-8")
assert "\n450 passed" in d
add(HF / "pytest.txt", "mutations/on-e7ef6275-pytest.txt")
add(HF / "model-check.txt", "mutations/on-e7ef6275-model-check.txt")
# ---- 第八遍（清单第 2 步不过，原样收）
H5 = RUN / "rerun-t"; ACC8 = Path("/tmp/bot-r38t-accept")
got = re.search(r"被测提交 ([0-9a-f]{8})", (H5 / "driver.out").read_text(encoding="utf-8")).group(1)
assert got == H8T, (got, H8T)
add(H5 / "full/pytest.txt", "mutations/on-%s-pytest.txt" % H8T)
add(H5 / "full/model-check.txt", "mutations/on-%s-model-check.txt" % H8T)
add(H5 / "driver.out", "rerun-8-driver.out")
add(H5 / "accept.driver", p8 + "accept.driver")
for name in ("summary.txt", "run.out", "driver.out"):
    add(ACC8 / name, p8 + name)
tree(ACC8 / "out", p8 + "out/")
tree(ACC8 / "shots", p8 + "shots/")
tree(ACC8 / "ac1-run/steps", p8 + "clean-install-walk/steps/")
tree(ACC8 / "ac1-run/shots", p8 + "clean-install-walk/shots/")
tree(ACC8 / "demo-run/steps", p8 + "demo/steps/")
tree(ACC8 / "demo-run/run-1", p8 + "demo/run-1/")
tree(ACC8 / "demo-run/shots", p8 + "demo/shots/")
# ---- 第九遍：还是 a592d613（第八遍的清单第 2 步不过），整套重来
H6 = RUN / "rerun-t2"; ACC9 = Path("/tmp/bot-r38t2-accept"); p9 = "rerun-accept-9/"
got = re.search(r"被测提交 ([0-9a-f]{8})", (H6 / "driver.out").read_text(encoding="utf-8")).group(1)
assert got == H8T, (got, H8T)
add(H6 / "full/pytest.txt", "mutations/on-%s-pytest-2.txt" % H8T)
add(H6 / "full/model-check.txt", "mutations/on-%s-model-check-2.txt" % H8T)
add(H6 / "driver.out", "rerun-9-driver.out")
add(H6 / "accept.driver", p9 + "accept.driver")
for name in ("summary.txt", "run.out", "driver.out"):
    add(ACC9 / name, p9 + name)
tree(ACC9 / "out", p9 + "out/")
tree(ACC9 / "shots", p9 + "shots/")
tree(ACC9 / "ac1-run/steps", p9 + "clean-install-walk/steps/")
tree(ACC9 / "ac1-run/shots", p9 + "clean-install-walk/shots/")
tree(ACC9 / "demo-run/steps", p9 + "demo/steps/")
tree(ACC9 / "demo-run/run-1", p9 + "demo/run-1/")
tree(ACC9 / "demo-run/shots", p9 + "demo/shots/")
# ---- 这一批的脚本和说明
NEW = ["fix-k082b.py", "fix-goto-test.py", "fix-goto-test2.py", "mutate-r38f.py", "acc-455.py", "rerun-8.sh", "rerun-9.sh", "msg-t.txt", "sha-t.txt",
       "mk26e.py", "mk26facts-e.py", "mkprbody4.py"]      # docs-r38h.py、docs-r38i.py 定稿之后另拷（它们库里已经有上一版）
for name in NEW:
    assert (RUN / name).is_file(), name
    add(RUN / name, "patches/" + name)

rels = [r for _, r in plan]
assert len(rels) == len(set(rels)), sorted({r for r in rels if rels.count(r) > 1})
for r in rels:
    assert not r.startswith("/") and ".." not in r.split("/"), r
already = [r for r in rels if (M / r).exists()]
n_png = sum(1 for _, r in plan if r.endswith(".png"))
print("计划：文本", len(plan) - n_png, "截图", n_png, "；合计", len(plan), "；库里已有的", len(already), already[:6])
SCOPE = {r for r in rels if r.startswith((p8 + "clean-install-walk/", p8 + "demo/", p9 + "clean-install-walk/", p9 + "demo/"))} | {
    p8 + "summary.txt", p8 + "run.out", p8 + "accept.driver", p8 + "driver.out", "rerun-8-driver.out",
    p9 + "summary.txt", p9 + "run.out", p9 + "accept.driver", p9 + "driver.out", "rerun-9-driver.out"}
bad = 0
for s, rel in plan:
    b = s.read_bytes()
    if rel.endswith(".png"):
        if not b.startswith(b"\x89PNG"):
            print("不是 PNG：", s); bad += 1
        continue
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError as e:
        print("不是 UTF-8：", s, e); bad += 1; continue
    if key in t:
        print("KEY IN", s); bad += 1
    if "/home/lingxufeng" in t and not rel.startswith(("patches/", "reviews/")):
        print("个人路径：", s); bad += 1
    if rel in SCOPE and CK in t:
        print("被测检出的路径进了输出：", s); bad += 1
if not WRITE:
    print("干跑：有问题", bad, "处")
    sys.exit(1 if bad else 0)
assert bad == 0 and not already, (bad, already)
for s, rel in plan:
    d2 = M / rel; d2.parent.mkdir(parents=True, exist_ok=True); d2.write_bytes(s.read_bytes())
    assert hashlib.sha256(d2.read_bytes()).digest() == hashlib.sha256(s.read_bytes()).digest(), rel
n = sum(len(fs) for _, _, fs in os.walk(M))
print("入库后", n, "个文件；其中截图", sum(1 for q in M.rglob("*.png") if q.is_file()))
