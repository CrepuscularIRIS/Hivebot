import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
# H-213 的插入：rep_i(old = h212 行, new = h212 行 + H-213 行)。第二遍时 old（h212 那一行单独）仍然恰好 1 处 → 又插一遍。改成先看 H-213 在不在。
old = '    hl = rep_i(hl, h212[0] + NL, h212[0] + NL +' + NL
assert s.count(old) == 1
s = s.replace(old, '    if "| H-213 |" not in hl:      # 幂等：第二遍不能再插' + NL + '      hl = rep(hl, h212[0] + NL, h212[0] + NL +' + NL)
i = s.find('    log = rd("work/LOG.md")' + NL + '    assert log.endswith(NL)' + NL + '    log += NL.join(["",')
assert i >= 0
j = s.find('        ""])' + NL, i) + len('        ""])' + NL)
block = s[i:j]
lines = block.split(NL)
head = lines[:3]
body = lines[3:]
# LOG 那一段已经有（f3769235 提交进去了）：只有不在时才追加
new = ['    log = rd("work/LOG.md")',
       '    assert log.endswith(NL)',
       '    if "**第八次复核（新派的 review-r38c" not in log:      # 幂等：第二遍不能再追加',
       '        log += NL.join(["",'] + ['    ' + l if l else l for l in body[:-1]] + ['        ""])']
s = s[:i] + NL.join(new) + NL + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
