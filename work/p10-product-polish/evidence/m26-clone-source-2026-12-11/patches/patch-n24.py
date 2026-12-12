import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
i = s.find('    ac = rep(ac, "合并后的回测（" + T("work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11") + "）没有再请复核。",')
assert i >= 0
j = s.find('"A1")' + NL, i) + len('"A1")' + NL)
s = s[:i] + s[i:j].replace('    ac = rep(ac, ', '    ac = rep_i(ac, ', 1) + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok", s.count("rep_i("), s.count("= rep("))
