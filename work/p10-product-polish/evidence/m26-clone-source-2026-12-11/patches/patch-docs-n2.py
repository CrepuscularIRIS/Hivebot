import io
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
old = '写完没有回读 | 第七次复核第 1、2 条 | 正文照实数写；脚本补换行、重生成 | 只靠纪律：PR 正文里的文件数要么现算、要么不写 | work/LOG.md'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, '写完没有回读 | 第七次复核第 1、2 条 | 正文照实数写；脚本补换行、重生成；只靠纪律：PR 正文里的文件数要么现算、要么不写 | work/LOG.md')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
