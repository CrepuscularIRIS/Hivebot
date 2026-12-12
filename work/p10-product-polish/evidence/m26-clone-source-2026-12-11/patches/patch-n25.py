import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
i = s.find('    ki = rep(ki, "第六次（在 dc7f6906 上')
assert i >= 0
j = s.find('"K1")' + NL, i) + len('"K1")' + NL)
s = s[:i] + s[i:j].replace('    ki = rep(ki, ', '    ki = rep_i(ki, ', 1) + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok", s.count("rep_i("))
