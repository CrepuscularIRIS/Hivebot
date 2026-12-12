import io, re
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
# 用正则把四调用（可能跨 2–3 行）整体换成幂等块：形如  VAR = rep(VAR, <args>, "W")  其中 args 里只有字符串和 + T(..) 拼接
def idem(var, argsrc, what):
    return ('    _o, _n = (' + argsrc + ', None)[0:2]' + NL + '    pass' + NL)
# 更直接：把 rep 调用改成 rep_i 调用——在脚本里定义一个幂等版 rep_i(s, old, new, what)：old 在就替换，否则要求 new 恰好 1 处
helper = ('def rep_i(s, old, new, what):' + NL +
          '    # 幂等版：这个脚本会被跑多遍（recount 模式 / 重放），old 不在时就要求 new 已经在了' + NL +
          '    if s.count(old) == 1:' + NL + '        return s.replace(old, new)' + NL +
          '    assert s.count(old) == 0 and s.count(new) == 1, (what, s.count(old), s.count(new), old[:40])' + NL +
          '    return s' + NL + NL)
assert s.count('def rep(s, old, new, what):') == 1
s = s.replace('def rep(s, old, new, what):' + NL, helper + 'def rep(s, old, new, what):' + NL)
for what in ["H1", "N1", "A1", "K1"]:
    m = re.search(r'(?m)^    (hl|rn|ac|ki) = rep\(\1, [\s\S]*?, "' + what + '"\)' + NL, s)
    assert m, what
    call = m.group(0)
    s = s.replace(call, call.replace(' = rep(' , ' = rep_i(', 1))
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok", s.count("rep_i("))
