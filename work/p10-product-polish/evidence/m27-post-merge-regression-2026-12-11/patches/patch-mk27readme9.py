import io
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
old = 'A("| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |")'
assert s.count(old) == 1, s.count(old)
new = ('A("| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |")\n'
       'A("| patches/（多出来的那一些） | %s |" % "、".join(sorted(p.name for p in (M / "patches").iterdir() if p.name not in ("mk27.py", "accept-run.sh", "post-merge.sh"))))')
s = s.replace(old, new)
old2 = 'A("共 %d 个文件，另有本页和 SHA256SUMS（%d 行）。.log 文件被 .gitignore 挡着没收，内容都在各自的输出里。" % (F["nfiles"], F["nfiles"] + 1))'
assert s.count(old2) == 1, s.count(old2)
s = s.replace(old2, 'ALLF = [p for p in M.rglob("*") if p.is_file() and p.name not in ("README.md", "SHA256SUMS") or (p.is_file() and p.parent != M and p.name in ("README.md", "SHA256SUMS"))]\n'
              'A("共 %d 个文件，另有本页和 SHA256SUMS（%d 行）（这一行定稿时现算）。.log 文件被 .gitignore 挡着没收，内容都在各自的输出里。" % (len(ALLF), len(ALLF) + 1))')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
