import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
i = s.find('    w = [l for l in hl.split(NL) if l.startswith("| 工具误用 |")]')
j = s.find(NL, s.find('"H2")', i)) + 1
block = s[i:j]
new = ('    w = [l for l in hl.split(NL) if l.startswith("| 工具误用 |")]' + NL +
       '    assert len(w) == 1' + NL +
       '    if w[0].endswith("| 74 |"):' + NL +
       '        hl = rep(hl, w[0], w[0][:-len("| 74 |")] + "| 75 |", "H2")' + NL +
       '    else:' + NL +
       '        assert w[0].endswith("| 75 |"), w[0][-12:]' + NL)
s = s[:i] + new + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
