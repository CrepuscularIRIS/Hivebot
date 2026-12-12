import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
i = s.find('    r27 = rep(r27, NL + "## 没做的" + NL,')
assert i > 0
j = s.find('"27-1")', i) + len('"27-1")')
new_b = ('    _o = NL + "## 没做的" + NL\n'
         '    _n = NL + "## 只读审查（合并后，审这个日志提交）" + NL + NL + SEVENTH + NL + "## 没做的" + NL\n'
         '    if r27.count("## 只读审查（合并后，审这个日志提交）") == 1:\n'
         '        pass                                                                  # 已经插过了：不许再插一遍\n'
         '    else:\n'
         '        r27 = rep(r27, _o, _n, "27-1")\n')
s = s[:i] + new_b + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
