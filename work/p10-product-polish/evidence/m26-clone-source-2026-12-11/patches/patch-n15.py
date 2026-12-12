import io
NL = chr(10)
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
# 「## 截图」这一节原来夹在两次复核之间（它是 mk27readme 原有的位置，第六次复核那一节是补丁插在它前面的）。把「## 截图」整块挪到「## 只读审查」之前。
a = s.find('A("## 只读审查")')
b = s.find('A("## 截图")')
c = s.find('A("## 没做的")')
assert 0 < a < b < c, (a, b, c)
shots_block = s[b:c]
review_block = s[a:b]
s = s[:a] + shots_block + review_block + s[c:]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
