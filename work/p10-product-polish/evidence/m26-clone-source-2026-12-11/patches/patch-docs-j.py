import io
p = "/tmp/r38-run/docs-r38j.py"
s = io.open(p, encoding="utf-8").read()
old = 'rn = rep(rn, "多 5 条。产品代码没动。" + chr(10),'
assert s.count(old) == 1
s = s.replace(old, 'rn = rep(rn, "等的次数，多 5 条。产品代码没动。" + chr(10),')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
