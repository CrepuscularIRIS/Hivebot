import io
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
# 第八次复核指出：m27 的「只读审查」分成了两节（合并前的最后一次 / 合并后）。把生成脚本里前一节的标题改成小节，文件表和顺序不动；这里只改已生成的 README 不合适——
# 更稳的做法：生成脚本里把「## 只读审查（合并前的最后一次）」降成「### 合并前的最后一次（第六次复核）」，挂在「## 只读审查」之下，「合并后」那一节同样降一级。
for old, new in [
    ('A("## 只读审查（合并前的最后一次）")', 'A("## 只读审查")' + chr(10) + 'A("")' + chr(10) + 'A("### 合并前的最后一次（第六次复核）")'),
]:
    assert s.count(old) == 1, (old, s.count(old))
    s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok mk27readme2")
p2 = "/tmp/r38-run/docs-r38n.py"
t = io.open(p2, encoding="utf-8").read()
old = 'NL + "## 只读审查（合并后，审这个日志提交）" + NL'
assert t.count(old) == 1, t.count(old)
t = t.replace(old, 'NL + "### 合并后（审这个日志提交）" + NL')
old = 'if r27.count("## 只读审查（合并后，审这个日志提交）") == 1:'
assert t.count(old) == 1, t.count(old)
t = t.replace(old, 'if r27.count("### 合并后（审这个日志提交）") == 1:')
io.open(p2, "w", encoding="utf-8").write(t)
compile(t, p2, "exec")
print("ok docs-r38n")
