import io
p = "/tmp/r38-run/docs-r38j.py"
s = io.open(p, encoding="utf-8").read()
old = '    assert "@@" not in s.replace("@@@", ""), p\n'
assert s.count(old) == 1
s = s.replace(old, '    assert not re.search("@@[A-Z_0-9]+@@", s), (p, re.findall(r"@@[A-Z_0-9]+@@", s)[:5])\n')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
