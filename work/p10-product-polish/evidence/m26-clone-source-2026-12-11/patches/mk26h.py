#!/usr/bin/env python3
"""日志 PR：第六次复核入 m26，这一段文档的脚本和说明入 m26。用法：python3 mk26h.py <仓库> [--write]
源文件不存在的跳过。检查：UTF-8、key 不在、个人路径只许出现在 patches/ 和 reviews/。"""
import io, os, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M = R + "/" + E
PLAN = [
    ("/tmp/r38-review2/recheck-6.md", "reviews/recheck-6.md"),
    ("/tmp/r38-run/recheck6-prompt.md", "reviews/recheck6-prompt.md"),
    ("/tmp/r38-review6-out/scope-mut.txt", "reviews/recheck-6-out/scope-mut.txt"),
    ("/tmp/r38-run/docs-r38m.py", "patches/docs-r38m.py"),
    ("/tmp/r38-run/patch-docs-m.py", "patches/patch-docs-m.py"),
    ("/tmp/r38-run/patch-docs-m2.py", "patches/patch-docs-m2.py"),
    ("/tmp/r38-run/patch-docs-m3.py", "patches/patch-docs-m3.py"),
    ("/tmp/r38-run/patch-docs-m4.py", "patches/patch-docs-m4.py"),
    ("/tmp/r38-run/patch-docs-m5.py", "patches/patch-docs-m5.py"),
    ("/tmp/r38-run/mk26h.py", "patches/mk26h.py"),
    ("/tmp/r38-run/recheck6-prompt.md", "patches/recheck6-prompt.md"),
    ("/tmp/r38-run/post-merge.sh", "patches/post-merge.sh"),
    ("/tmp/r38-run/mk27.py", "patches/mk27.py"),
    ("/tmp/r38-run/mk27readme2.py", "patches/mk27readme2.py"),
    ("/tmp/r38-run/mkprbody6.py", "patches/mkprbody6.py"),
    ("/tmp/r38-run/patch-mk27readme9.py", "m27patches:patches/patch-mk27readme9.py"),
    ("/tmp/r38-run/msg-s3.txt", "patches/msg-s3.txt"),
    ("/tmp/r38-run/msg-log.txt", "patches/msg-log.txt"),
    ("/tmp/r38-run/pr-body-published2.md", "patches/pr-body-published.md"),
    ("/tmp/r38-run/docs-r38n.py", "patches/docs-r38n.py"),
    ("/tmp/r38-run/patch-docs-n.py", "patches/patch-docs-n.py"),
    ("/tmp/r38-run/msg-log2.txt", "patches/msg-log2.txt"),
    ("/tmp/r38-run/msg-log4.txt", "patches/msg-log4.txt"),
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
