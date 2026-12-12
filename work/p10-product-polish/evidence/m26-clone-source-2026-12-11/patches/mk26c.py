#!/usr/bin/env python3
"""m26 的第四批和第五批入库（第 38 轮只读复核之后）。
只拷文本和截图；拷完逐字节核对、严格 UTF-8、按值查 key、不许有个人路径（patches/、reviews/ 和诊断材料里的除外，README 里报数）。
用法：python3 mk26c.py <检出> [--write]
第四遍（提交 L = b9abbf4e）：/tmp/r38-run/rerun-l、/tmp/bot-r38l-accept —— 三批变异、全量、清单整遍（第 5 步不过，13 步一致）、K-081 的诊断材料。
第五遍（提交 N = c246752e）：/tmp/r38-run/rerun-n、/tmp/bot-r38n-accept —— 同上（K-081 的判据修正之后整套重来）。
另收：只读复核的记录（结论、它的变异脚本和三份输出、探针）、作者在提交 N 的干净检出上重跑它 33 项的记录、两批先红后绿的输出、这一批的脚本和提交说明。
删掉抬头写错的 mutations/on-fa85326b-mut-a3.txt（第三遍的那一份）。
多查一条：被测检出的路径（/tmp/bot-wt/r38l、/tmp/bot-wt/r38n）不许出现在走查、演示的输出和清单自己的汇总里。"""
import hashlib, os, re, sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
DST = REPO / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
RUN = Path("/tmp/r38-run"); RV = Path("/tmp/r38-review2")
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


def batch(H, ACC, tag, H8, CHECKOUT):
    H = Path(H); ACC = Path(ACC)
    got = re.search(r"被测提交 ([0-9a-f]{8})", (H / "driver.out").read_text(encoding="utf-8")).group(1)
    assert got == H8, (got, H8)
    for n in ("mut-r38b", "mut-a3", "mut-r38c"):
        add(H / (n + ".txt"), "mutations/on-%s-%s.txt" % (H8, n))
    add(H / "full/pytest.txt", "mutations/on-%s-pytest.txt" % H8)
    add(H / "full/model-check.txt", "mutations/on-%s-model-check.txt" % H8)
    add(H / "driver.out", "rerun-%d-driver.out" % tag)
    add(H / "accept.driver", "rerun-accept-%d/accept.driver" % tag)
    for name in ("summary.txt", "run.out", "driver.out"):
        add(ACC / name, "rerun-accept-%d/%s" % (tag, name))
    tree(ACC / "out", "rerun-accept-%d/out/" % tag)
    tree(ACC / "shots", "rerun-accept-%d/shots/" % tag)
    tree(ACC / "ac1-run/steps", "rerun-accept-%d/clean-install-walk/steps/" % tag)
    tree(ACC / "ac1-run/shots", "rerun-accept-%d/clean-install-walk/shots/" % tag)
    tree(ACC / "demo-run/steps", "rerun-accept-%d/demo/steps/" % tag)
    tree(ACC / "demo-run/run-1", "rerun-accept-%d/demo/run-1/" % tag)
    tree(ACC / "demo-run/shots", "rerun-accept-%d/demo/shots/" % tag)
    return CHECKOUT


LEAK = {}
LEAK[batch(RUN / "rerun-l", "/tmp/bot-r38l-accept", 4, "b9abbf4e", "/tmp/bot-wt/r38l")] = "4"
LEAK[batch(Path(os.environ.get("R5_RUN", str(RUN / "rerun-n"))), os.environ.get("R5_ACC", "/tmp/bot-r38n-accept"), 5, "c246752e", "/tmp/bot-wt/r38n")] = "5"   # 环境变量只为替身干跑
# 第五遍驱动里开场判据那一段的变异第一次 rc=1（变异脚本的基线少了 scripts/fresh-boot.sh，H-202）：这是脚本补上之后、在同一个提交的另一个干净检出上重跑的那一份
plan = [(s, r) for s, r in plan if r != "mutations/on-c246752e-mut-a3.txt"]
add(RUN / "rerun-n2/mut-a3.txt", "mutations/on-c246752e-mut-a3.txt")
add(RUN / "rerun-n2/driver.out", "rerun-5b-driver.out")
# 复核者 33 项里跳过的两项（Y24、Y33：锚点被提交 L 改掉了那一行）照原意重做的记录
add(RUN / "rerun-n2/mut-mine-redo.txt", "reviews/recheck-1-mut-mine-redo-on-c246752e.txt")
# ---- K-081 的诊断材料（第四遍第 5 步不过的原因）
for name in sorted(os.listdir(RUN / "k081-diag")):
    add(RUN / "k081-diag" / name, "k081-diag/" + name)
# ---- 只读复核的记录
add(RV / "recheck-1.md", "reviews/recheck-1.md")
add(RV / "mut-mine.py", "reviews/recheck-1-mut-mine.py")
add(RV / "out/mut-mine.txt", "reviews/recheck-1-mut-mine.txt")
add(RV / "out/mut-r38b-mine.txt", "reviews/recheck-1-mut-r38b-mine.txt")
add(RUN / "mut-mine-on-N.txt", "reviews/recheck-1-mut-mine-on-c246752e.txt")      # 作者在提交 N 的干净检出上原样重跑复核者的 33 项
for name in ("tests-baseline.txt", "nolib-walk.txt", "nolib-accept.txt", "nolib-demo.txt",
             "demo-fail-local.txt", "demo-fail-query.txt", "demo-fail-public.txt", "demo-clonefail.txt"):
    add(RV / "out" / name, "reviews/recheck-1-probes/" + name)
# ---- 先红后绿（提交 L 的一批、提交 N 的一批）
add(RUN / "tdd-red-7.txt", "tdd/red-7-recheck-first-version.txt")
add(RUN / "tdd-green-8.txt", "tdd/green-8-recheck-four-files.txt")
add(RUN / "tdd-red-9.txt", "tdd/red-9-work-status-first-version.txt")
add(RUN / "tdd-green-10.txt", "tdd/green-10-k081-five-files.txt")
# ---- 这一批的脚本、任务书、提交说明
NEW = ["rerun-4.sh", "rerun-5.sh", "mutate-r38c.py", "mutate-r38d.py", "mutate-a3.py", "mutate-r38b.py", "fix-k081.py", "fix-k081b.py",
       "add-work-status-tests.py", "mk-k081-diag.py", "acc-442.py", "docs-r38d.py", "mk26c.py", "mk26facts-c.py", "mkprbody2.py",
       "recheck-prompt-final.md", "msg-l.txt", "sha-l.txt", "msg-n.txt", "sha-n.txt"]
for name in NEW:
    assert (RUN / name).is_file(), name
    add(RUN / name, "patches/" + name)

rels = [r for _, r in plan]
assert len(rels) == len(set(rels)), sorted({r for r in rels if rels.count(r) > 1})
for r in rels:
    assert not r.startswith("/") and ".." not in r.split("/"), r
SCOPE = {}
for tag, ck in (("4", "/tmp/bot-wt/r38l"), ("5", "/tmp/bot-wt/r38n")):
    p = "rerun-accept-%s/" % tag
    SCOPE[ck] = {r for r in rels if r.startswith((p + "clean-install-walk/", p + "demo/"))} | {
        p + "summary.txt", p + "run.out", p + "accept.driver", p + "driver.out", "rerun-%s-driver.out" % tag}
already = [r for r in rels if (DST / r).exists()]
n_png = sum(1 for _, r in plan if r.endswith(".png"))
print("计划：文本", len(plan) - n_png, "截图", n_png, "；合计", len(plan), "；库里已有的", len(already), already[:6])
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
        if rel.startswith(("patches/", "reviews/", "k081-diag/")): personal.append(rel)
        else: print("个人路径：", s); bad += 1
    for ck, scope in SCOPE.items():
        if rel in scope and ck in t: print("被测检出的路径进了输出：", ck, s); bad += 1
print("patches/、reviews/、k081-diag/ 里有个人路径（用户名）的文件：", len(personal), personal)
if not WRITE:
    print("干跑：有问题", bad, "处")
    sys.exit(1 if bad else 0)
assert bad == 0, bad
(DST / "mutations/on-fa85326b-mut-a3.txt").unlink(missing_ok=True)
for s, rel in plan:
    d = DST / rel; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(s.read_bytes())
    assert hashlib.sha256(d.read_bytes()).digest() == hashlib.sha256(s.read_bytes()).digest(), rel
# 入库的任务书换成实际发出去的那一份（不带占位符）
(DST / "patches/recheck-prompt.md").unlink(missing_ok=True)
(DST / "patches/recheck-prompt.md").write_bytes((RUN / "recheck-prompt-final.md").read_bytes())
n = sum(1 for root, _, files in os.walk(DST) for f in files)
print("入库后", n, "个文件；其中截图", sum(1 for root, _, files in os.walk(DST) for f in files if f.endswith(".png")))
