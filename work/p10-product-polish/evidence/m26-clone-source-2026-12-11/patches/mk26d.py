#!/usr/bin/env python3
"""m26 的第六批入库（第二次只读复核之后）。
只拷文本和截图；拷完逐字节核对、严格 UTF-8、按值查 key、不许有个人路径（patches/、reviews/ 和诊断材料里的除外，README 里报数）。
用法：python3 mk26d.py <检出> [--write]
第六遍（提交 Q2 = d5ed77e4）：/tmp/r38-run/rerun-q、/tmp/bot-r38q-accept —— 以前各批变异原样重跑（作者的 87 项、开场判据 4 项、复核第一轮的 9 项和
33 项 + 重做 2 项、复核第二轮的 18 + 3 项）、作者新的一批 E01–E06、全量、清单整遍。
另收：第二次复核的记录（结论、任务书、它的两个变异脚本和输出）、先红后绿（red-11、green-12）、提交 Q 那次红着的守卫的输出、
K-081 诊断的补充（两遍 02b 安顿都点过 Continue）、这一批的脚本和提交说明。"""
import hashlib, os, sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
DST = REPO / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
RUN = Path("/tmp/r38-run"); RV = Path("/tmp/r38-review2"); RV3 = Path("/tmp/r38-review3")
H8 = "d5ed77e4"
key = None
for line in Path("/home/lingxufeng/bot/app/ui/.env").read_text(encoding="utf-8").splitlines():
    if line.startswith("LITELLM_MASTER_KEY="): key = line.split("=", 1)[1].strip().strip('"').strip("'")
assert key and len(key) > 20
plan = []


def add(src, rel):
    assert src.is_file(), src
    assert src.suffix != ".log", src
    plan.append((Path(src), rel))


def tree(top, prefix):
    for root, _, files in os.walk(top):
        for f in sorted(files):
            p = Path(root) / f
            if p.suffix in (".txt", ".out", ".png", ".json"):
                add(p, prefix + os.path.relpath(p, top))


# ---- 第六遍
H = RUN / "rerun-q"; ACC = Path("/tmp/bot-r38q-accept"); CK = "/tmp/bot-wt/r38q"
got = __import__("re").search(r"被测提交 ([0-9a-f]{8})", (H / "driver.out").read_text(encoding="utf-8")).group(1)
assert got == H8, (got, H8)
for n in ("mut-r38b", "mut-a3", "mut-r38c", "mut-mine", "mut-mine-redo"):
    add(H / (n + ".txt"), "mutations/on-%s-%s.txt" % (H8, n))
add(H / "mut2.txt", "mutations/on-%s-mut2-before-the-pin.txt" % H8)      # 钉住轮询间隔之前的那一遍：M15 存活（H-204）
add(H / "full/pytest.txt", "mutations/on-%s-pytest.txt" % H8)             # d5ed77e4 上的全量（清单之前）
add(H / "full/model-check.txt", "mutations/on-%s-model-check.txt" % H8)
add(H / "mut2b.txt", "mutations/on-%s-mut2b-before-the-pin.txt" % H8)      # 钉住之前在 d5ed77e4 上跑的补做 3 项（M19 存活：被新加的分支挡住）
# 第 7 步（界面三处核对）在第六遍不过：同一个试验 home 上单独重跑，改之前（d5ed77e4 的脚本）3 遍都不过、改之后（K-082）3 遍都过
for i in (1, 2, 3):
    add(RUN / ("rerun-q/s07/step07-rerun-%d.txt" % i), "step07-rerun/before-fix-%d.txt" % i)
    add(RUN / ("rerun-q/s07b/step07-rerun-%d.txt" % i), "step07-rerun/after-fix-%d.txt" % i)
add(RUN / "step07-run.sh", "patches/step07-run.sh")
add(H / "driver.out", "rerun-6-driver.out")
# ---- 第六遍的第二段：提交 Q3（e95721d1）只改了一行测试（钉住轮询间隔的断言）；用到 crash_probe_test.py 的三批和全量在它的干净检出上重跑
H3 = RUN / "rerun-q3"; H8B = "e95721d1"
got = __import__("re").search(r"被测提交 ([0-9a-f]{8})", (H3 / "driver.out").read_text(encoding="utf-8")).group(1)
assert got == H8B, (got, H8B)
for n in ("mut2", "mut2b", "mut-r38e"):
    add(H3 / (n + ".txt"), "mutations/on-%s-%s.txt" % (H8B, n))
add(H3 / "full/pytest.txt", "mutations/on-%s-pytest.txt" % H8B)
add(H3 / "full/model-check.txt", "mutations/on-%s-model-check.txt" % H8B)
add(H3 / "driver.out", "rerun-6b-driver.out")
# ---- 第七遍：最终提交 Q4（a92f74d1，K-082）的干净检出上全量、model_check、清单整遍
H4 = RUN / "rerun-q4"; H8C = "a92f74d1"; ACC7 = Path("/tmp/bot-r38q4-accept"); CK3 = "/tmp/bot-wt/r38q2"
got = __import__("re").search(r"被测提交 ([0-9a-f]{8})", (H4 / "driver.out").read_text(encoding="utf-8")).group(1)
assert got == H8C, (got, H8C)
add(H4 / "full/pytest.txt", "mutations/on-%s-pytest.txt" % H8C)
add(H4 / "full/model-check.txt", "mutations/on-%s-model-check.txt" % H8C)
add(H4 / "driver.out", "rerun-7-driver.out")
p7 = "rerun-accept-7/"
add(H4 / "accept.driver", p7 + "accept.driver")
for name in ("summary.txt", "run.out", "driver.out"):
    add(ACC7 / name, p7 + name)
tree(ACC7 / "out", p7 + "out/")
tree(ACC7 / "shots", p7 + "shots/")
tree(ACC7 / "ac1-run/steps", p7 + "clean-install-walk/steps/")
tree(ACC7 / "ac1-run/shots", p7 + "clean-install-walk/shots/")
tree(ACC7 / "demo-run/steps", p7 + "demo/steps/")
tree(ACC7 / "demo-run/run-1", p7 + "demo/run-1/")
tree(ACC7 / "demo-run/shots", p7 + "demo/shots/")
p = "rerun-accept-6/"
add(H / "accept.driver", p + "accept.driver")
for name in ("summary.txt", "run.out", "driver.out"):
    add(ACC / name, p + name)
tree(ACC / "out", p + "out/")
tree(ACC / "shots", p + "shots/")
tree(ACC / "ac1-run/steps", p + "clean-install-walk/steps/")
tree(ACC / "ac1-run/shots", p + "clean-install-walk/shots/")
tree(ACC / "demo-run/steps", p + "demo/steps/")
tree(ACC / "demo-run/run-1", p + "demo/run-1/")
tree(ACC / "demo-run/shots", p + "demo/shots/")
# ---- 第二次复核的记录
add(RV / "recheck-2.md", "reviews/recheck-2.md")
add(RUN / "recheck2-prompt-sent.md", "reviews/recheck2-prompt.md")
add(RV3 / "mut2.py", "reviews/recheck-2-mut2.py")
add(RV3 / "mut2b.py", "reviews/recheck-2-mut2b.py")
for name in ("mut2-on-6e5d3d69.txt", "mut2b-on-6e5d3d69.txt", "mut-mine-on-6e5d3d69.txt", "mut-a3-mine.txt", "mut-r38c-mine.txt", "tests-baseline.txt"):
    add(RV3 / "out" / name, "reviews/recheck-2-out/" + name)
# ---- K-081 诊断的补充（复核第二条指出的两条入库证据）
add(RUN / "k081-02b-continue.txt", "k081-diag/02b-settle-continue.txt")
# ---- 先红后绿、提交 Q 那次红着的守卫
add(RUN / "tdd-red-11.txt", "tdd/red-11-pin-and-reason-first-version.txt")
add(RUN / "tdd-green-12.txt", "tdd/green-12-pin-and-reason.txt")
add(RUN / "guard-q2.txt", "tdd/guard-after-q2.txt")
add(RUN / "tdd-red-13.txt", "tdd/red-13-pin-interval-first-version.txt")
add(RUN / "tdd-green-13.txt", "tdd/green-13-pin-interval.txt")
add(RUN / "guard-q3.txt", "tdd/guard-after-q3.txt")
add(RUN / "tdd-red-14.txt", "tdd/red-14-goto-team-first-version.txt")
add(RUN / "tdd-green-14.txt", "tdd/green-14-goto-team.txt")
add(RUN / "guard-q4.txt", "tdd/guard-after-q4.txt")
add(RUN / "guard-r.txt", "tdd/guard-before-r.txt")
# ---- 这一批的脚本、任务书、提交说明
NEW = ["rerun-6.sh", "mutate-r38e.py", "add-tests-r38f.py", "fix-r38f.py", "acc-447.py", "fill-recheck2.py", "docs-r38h.py", "docs-r38i.py", "mk26d.py",
       "mk26facts-d.py", "mkprbody3.py", "recheck3-prompt.md", "msg-q.txt", "sha-q.txt", "msg-q2.txt", "sha-q2.txt", "fix-pin-r38g.py", "rerun-6b.sh",
       "msg-q3.txt", "sha-q3.txt", "fix-k082.py", "rerun-7.sh", "acc-450.py", "r3-debug.sh", "msg-q4.txt", "sha-q4.txt", "msg-r.txt"]
for name in NEW:
    assert (RUN / name).is_file(), name
    add(RUN / name, "patches/" + name)
add(RUN / "k082-diag.txt", "k082-diag/diag.txt")      # 第六遍第 7 步不过的诊断（r3-debug.sh 的输出）

rels = [r for _, r in plan]
assert len(rels) == len(set(rels)), sorted({r for r in rels if rels.count(r) > 1})
for r in rels:
    assert not r.startswith("/") and ".." not in r.split("/"), r
already = [r for r in rels if (DST / r).exists()]
n_png = sum(1 for _, r in plan if r.endswith(".png"))
print("计划：文本", len(plan) - n_png, "截图", n_png, "；合计", len(plan), "；库里已有的", len(already), already[:6])
SCOPE = {CK: ({r for r in rels if r.startswith((p + "clean-install-walk/", p + "demo/"))} | {
    p + "summary.txt", p + "run.out", p + "accept.driver", p + "driver.out", "rerun-6-driver.out"}),
         CK3: ({r for r in rels if r.startswith(("rerun-accept-7/clean-install-walk/", "rerun-accept-7/demo/"))} | {
    "rerun-accept-7/summary.txt", "rerun-accept-7/run.out", "rerun-accept-7/accept.driver", "rerun-accept-7/driver.out", "rerun-7-driver.out"})}
bad = 0
personal = []
for s, rel in plan:
    b = s.read_bytes()
    if rel.endswith(".png"):
        if not b.startswith(b"\x89PNG"): print("不是 PNG：", s); bad += 1
        continue
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError as e:
        print("不是 UTF-8：", s, e); bad += 1; continue
    if key in t: print("KEY IN", s); bad += 1
    if "/home/lingxufeng" in t:
        if rel.startswith(("patches/", "reviews/", "k081-diag/", "k082-diag/")): personal.append(rel)
        else: print("个人路径：", s); bad += 1
    for ck, scope in SCOPE.items():
        if rel in scope and ck in t: print("被测检出的路径进了输出：", ck, s); bad += 1
print("patches/、reviews/、k081-diag/ 里有个人路径（用户名）的文件：", len(personal), personal)
if not WRITE:
    print("干跑：有问题", bad, "处")
    sys.exit(1 if bad else 0)
assert bad == 0 and not already, (bad, already)
for s, rel in plan:
    d = DST / rel; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(s.read_bytes())
    assert hashlib.sha256(d.read_bytes()).digest() == hashlib.sha256(s.read_bytes()).digest(), rel
n = sum(1 for root, _, files in os.walk(DST) for f in files)
print("入库后", n, "个文件；其中截图", sum(1 for root, _, files in os.walk(DST) for f in files if f.endswith(".png")))
