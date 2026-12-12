import io
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
old = '| 正文照实数写；脚本补换行、重生成；只靠纪律：PR 正文里的文件数要么现算、要么不写 | work/LOG.md 第 38 轮「第七次复核」「又出的错」；m27 的 README「只读审查」 |'
assert s.count(old) == 1, s.count(old)
# 按幻觉日志的 8 格（编号|何时|类别|错在哪|实际|怎么发现|纠正|出处）把「防再犯」并进纠正那一格之外——H-212 那一行也是 9 格了吗？先看：H-212 的行是 8 格（守卫过了）；照它的写法
s = s.replace(old, '| 正文照实数写；脚本补换行、重生成（防再犯只靠纪律：PR 正文里的文件数要么现算、要么不写，还没有落成工具） | work/LOG.md 第 38 轮「第七次复核」「又出的错」；m27 的 README「只读审查」 |')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
