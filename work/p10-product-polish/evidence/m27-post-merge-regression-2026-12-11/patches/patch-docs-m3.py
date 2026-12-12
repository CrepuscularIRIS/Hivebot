import io
p = "/tmp/r38-run/docs-r38m.py"
s = io.open(p, encoding="utf-8").read()
old = '合并之后（PR #70 的回测）在 main 的合并提交 " + T(MERGE) + " 的干净检出上：" + RETEST + " 证据 "'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, '合并之后（PR #70 的回测，作者做的）：" + RETEST + " 证据 "')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
