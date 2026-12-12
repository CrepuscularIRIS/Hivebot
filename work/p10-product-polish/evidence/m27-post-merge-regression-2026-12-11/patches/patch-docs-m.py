import io
p = "/tmp/r38-run/docs-r38m.py"
s = io.open(p, encoding="utf-8").read()
old = 'assert len(c) == 1 and lines[c[0]].endswith("rerun-accept-9/" + T(" |"))'
assert s.count(old) == 1
s = s.replace(old, 'assert len(c) == 1 and lines[c[0]].endswith("rerun-accept-9/" + BT + " |"), lines[c[0][-30:]] if False else lines[c[0]][-30:]')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
