import io, re
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
n = 0
for what in ["H1", "N1", "A1", "K1"]:
    pat = re.compile(r'(?m)^    (hl|rn|ac|ki) = rep\(\1, [\s\S]*?, "' + what + '"\)' + NL)
    m = pat.search(s)
    if m:
        s = s.replace(m.group(0), m.group(0).replace(' = rep(', ' = rep_i(', 1)); n += 1
assert n == 1, n      # A1（上一次 patch-n19 的正则把 A1 漏了：它的调用第二行以 + T(..) 开头）
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok", s.count("rep_i("))
