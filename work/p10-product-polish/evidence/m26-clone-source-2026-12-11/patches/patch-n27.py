import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
bad = ('            ""])' + NL + '        ""])')
assert s.count(bad) == 1, s.count(bad)
s = s.replace(bad, '            ""])')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
