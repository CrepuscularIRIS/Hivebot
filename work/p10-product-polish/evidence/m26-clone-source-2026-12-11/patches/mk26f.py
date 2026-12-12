#!/usr/bin/env python3
"""第四次复核的入库：结论、任务书、它的 10 项和输出、作者的先红后绿、这一段的脚本。用法：python3 mk26f.py <仓库> [--write]
源文件不存在的跳过（定稿的不同阶段各跑一次）。检查：UTF-8、key 不在、个人路径只许出现在 patches/ 和 reviews/。"""
import io, os, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M = R + "/" + E
PLAN = [
    ("/tmp/r38-review2/recheck-4.md", "reviews/recheck-4.md"),
    ("/tmp/r38-run/recheck4-prompt.md", "reviews/recheck4-prompt.md"),
    ("/tmp/r38-review2/mut4.py", "reviews/recheck-4-mut4.py"),
    ("/tmp/r38-review4-out/baseline-and-mut4.txt", "reviews/recheck-4-out/baseline-and-mut4.txt"),
    ("/tmp/r38-review4-out/mut4-on-b33d3703.txt", "reviews/recheck-4-out/mut4-on-b33d3703.txt"),
    ("/tmp/r38-review4/out/mut3b-on-b33d3703.txt", "reviews/recheck-4-out/mut3b-on-b33d3703.txt"),
    ("/tmp/r38-run/tdd-red-16a.txt", "tdd/red-16a-gfm-pipe-test-first.txt"),
    ("/tmp/r38-run/tdd-red-16b.txt", "tdd/red-16b-gfm-width-against-docs.txt"),
    ("/tmp/r38-run/tdd-green-16.txt", "tdd/green-16-gfm-table-guard.txt"),
    ("/tmp/r38-run/tdd-guard-s2.txt", "tdd/guard-after-s2.txt"),
    ("/tmp/r38-run/docs-r38j.py", "patches/docs-r38j.py"),
    ("/tmp/r38-run/gfm-probe.py", "patches/gfm-probe.py"),
    ("/tmp/r38-run/mk26f.py", "patches/mk26f.py"),
    ("/tmp/r38-run/patch-docs-j.py", "patches/patch-docs-j.py"),
    ("/tmp/r38-run/patch-docs-j2.py", "patches/patch-docs-j2.py"),
    ("/tmp/r38-run/patch-s2a.py", "patches/patch-s2a.py"),
    ("/tmp/r38-run/recheck4-prompt.md", "patches/recheck4-prompt.md"),
    ("/tmp/r38-run/mkprbody5.py", "patches/mkprbody5.py"),
    ("/tmp/r38-run/msg-s2.txt", "patches/msg-s2.txt"),
]
key = None
for l in io.open("/home/lingxufeng/bot/app/ui/.env", encoding="utf-8"):
    if l.startswith("LITELLM_MASTER_KEY="):
        key = l.split("=", 1)[1].strip().strip(chr(34)).strip(chr(39))
assert key and len(key) > 8
todo, bad = [], []
for src, rel in PLAN:
    if not os.path.exists(src):
        continue
    raw = io.open(src, "rb").read()
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError:
        bad.append(rel + " 不是 UTF-8"); continue
    if key in t:
        bad.append(rel + " 里有 key")
    if "/home/lingxufeng" in t and not rel.startswith(("patches/", "reviews/")):
        bad.append(rel + " 里有个人路径")
    todo.append((src, rel, t))
print("计划：", len(todo), "个；跳过（还没有的）：", [rel for _, rel in PLAN if not os.path.exists(_) if True][:0] or [rel for s, rel in PLAN if not os.path.exists(s)])
print("问题：", bad)
if WRITE:
    assert not bad, bad
    for src, rel, t in todo:
        d = M + rel
        os.makedirs(os.path.dirname(d), exist_ok=True)
        io.open(d, "w", encoding="utf-8").write(t)
    print("已写", len(todo), "个")
