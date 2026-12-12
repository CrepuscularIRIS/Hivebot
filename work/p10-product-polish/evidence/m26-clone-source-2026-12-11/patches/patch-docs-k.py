import io
p = "/tmp/r38-run/docs-r38k.py"
s = io.open(p, encoding="utf-8").read()
old = '    a = "PLAN 和更新说明里的表也一起数；改掉两行读起来格数不对的'
assert s.count(old) == 1
s = s.replace(old, '    a = "和更新说明里的表也一起数；改掉两行读起来格数不对的')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
