#!/usr/bin/env python3
"""第五次复核的入库：结论、任务书、它试的改法和输出、作者的先红后绿、这一段的脚本。用法：python3 mk26g.py <仓库> [--write]
源文件不存在的跳过（定稿的不同阶段各跑一次）。检查：UTF-8、key 不在、个人路径只许出现在 patches/ 和 reviews/。"""
import io, os, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M = R + "/" + E
PLAN = [
    ("/tmp/r38-review2/recheck-5.md", "reviews/recheck-5.md"),
    ("/tmp/r38-run/recheck5-prompt.md", "reviews/recheck5-prompt.md"),
    ("/tmp/r38-review2/mut5.py", "reviews/recheck-5-mut5.py"),
    ("/tmp/r38-review2/mut5b.py", "reviews/recheck-5-mut5b.py"),
    ("/tmp/r38-review2/mut5c.py", "reviews/recheck-5-mut5c.py"),
    ("/tmp/r38-review5-out/mut5b.txt", "reviews/recheck-5-out/mut5b.txt"),
    ("/tmp/r38-review5-out/gfm.md", "reviews/recheck-5-out/gfm.md"),
    ("/tmp/r38-review5-out/gfm.html", "reviews/recheck-5-out/gfm.html"),
    ("/tmp/r38-run/tdd-red-17a.txt", "tdd/red-17a-scope-not-pinned.txt"),
    ("/tmp/r38-run/tdd-green-17.txt", "tdd/green-17-scope-pinned.txt"),
    ("/tmp/r38-run/tdd-guard-s3.txt", "tdd/guard-after-s3.txt"),
    ("/tmp/r38-run/docs-r38k.py", "patches/docs-r38k.py"),
    ("/tmp/r38-run/patch-docs-k.py", "patches/patch-docs-k.py"),
    ("/tmp/r38-run/mk26g.py", "patches/mk26g.py"),
    ("/tmp/r38-run/scope-mut.py", "patches/scope-mut.py"),
    ("/tmp/r38-run/recheck5-prompt.md", "patches/recheck5-prompt.md"),
    ("/tmp/r38-run/mkprbody6.py", "patches/mkprbody6.py"),
    ("/tmp/r38-run/msg-s3.txt", "patches/msg-s3.txt"),
]
key = None
for l in io.open("/home/lingxufeng/bot/app/ui/.env", encoding="utf-8"):
    if l.startswith("LITELLM_MASTER_KEY="):
        key = l.split("=", 1)[1].strip().strip(chr(34)).strip(chr(39))
assert key and len(key) > 8
todo, bad, missing = [], [], []
for src, rel in PLAN:
    if not os.path.exists(src):
        missing.append(rel); continue
    raw = io.open(src, "rb").read()
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError:
        bad.append(rel + " 不是 UTF-8"); continue
    if key in t:
        bad.append(rel + " 里有 key")
    if "/home/lingxufeng" in t and not rel.startswith(("patches/", "reviews/")):
        bad.append(rel + " 里有个人路径")
    todo.append((src, rel, raw))
print("计划：", len(todo), "个；跳过（还没有的）：", missing)
print("问题：", bad)
if WRITE:
    assert not bad, bad
    for src, rel, raw in todo:
        d = M + rel
        os.makedirs(os.path.dirname(d), exist_ok=True)
        io.open(d, "wb").write(raw)
    print("已写", len(todo), "个")
