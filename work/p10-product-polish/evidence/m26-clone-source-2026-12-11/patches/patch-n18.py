import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
old = '（H-213 里记了）。不阻塞的 3 条：'
assert s.count(old) == 1, s.count(old)
# LOG 那一段里括号中的「（H-213 里记了）」在 m27 的 EIGHTH 段落里出现 1 次（LOG 段里的写法不同）；两段都指同一件事，保留。
i = s.find('        "**第八次复核（新派的 review-r38c，在 1fc01747 上；上一位审查者第八次审到一半会话结束了、没有写结论；结论入库为 m27 的 reviews/recheck-8.md）')
assert i > 0
j = s.find('文档守卫 34 passed。"', i)
assert j > 0
s = s[:j] + '文档守卫 34 passed。（这段记在 H-213 里）。**"' + s[j + len('文档守卫 34 passed。"'):]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
