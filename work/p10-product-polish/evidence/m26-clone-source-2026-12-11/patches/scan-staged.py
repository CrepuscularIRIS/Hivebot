#!/usr/bin/env python3
"""列出暂存的新增行里像凭证的那些行（文件名 + 片段）。"""
import re, subprocess, sys
pat = re.compile(r"sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|token=[A-Za-z0-9]{12,}|x-api-key: ")
out = subprocess.run(["git", "diff", "--cached", "-U0"], capture_output=True, text=True).stdout
name = None
n = 0
for l in out.splitlines():
    if l.startswith("+++ "):
        name = l[4:].split("\t")[0]; continue
    if l.startswith("+") and not l.startswith("+++"):
        for m in pat.finditer(l):
            n += 1
            print("%s: …%s…" % (name.split("m26-clone-source-2026-12-11/")[-1], l[max(0, m.start() - 70):m.end() + 30]))
print("命中", n, "行")
