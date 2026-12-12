import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
old = ('    if r27.count("## 只读审查（合并后，审这个日志提交）") == 1:' + NL +
       '        pass                                                                  # 已经插过了：不许再插一遍' + NL +
       '    else:' + NL +
       '        r27 = rep(r27, _o, _n, "27-1")' + NL)
assert s.count(old) == 1, s.count(old)
new = ('    if r27.count("## 只读审查（合并后，审这个日志提交）") == 1:' + NL +
       '        # 已经插过第七次那一段：只把第八次那一段补在「## 没做的」之前（也只补一次）' + NL +
       '        if "第八次复核（新派的 review-r38c" not in r27:' + NL +
       '            r27 = rep(r27, NL + "## 没做的" + NL, NL + EIGHTH + NL + "## 没做的" + NL, "27-3")' + NL +
       '    else:' + NL +
       '        r27 = rep(r27, _o, _n, "27-1")' + NL)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
