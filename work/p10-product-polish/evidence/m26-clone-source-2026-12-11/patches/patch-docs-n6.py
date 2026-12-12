import io
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
lines = s.split(chr(10))
# 找到那个块：以 "if a in r26:" 开头的行（现在可能已经被半改）
k = [i for i, l in enumerate(lines) if l.strip() == "if a in r26:"]
assert len(k) == 1, k
i = k[0]
assert lines[i - 1].strip().startswith("b = ") and lines[i - 2].strip().startswith("a = ")
lines[i - 2] = "    " + lines[i - 2].strip()
lines[i - 1] = "    " + lines[i - 1].strip()
lines[i] = "    if a in r26:"
lines[i + 1] = "        " + lines[i + 1].strip()
lines[i + 2] = "    else:"
lines[i + 3] = "        " + lines[i + 3].strip()
s = chr(10).join(lines)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
i = s.find('    a = "- 合并后的回测（m27）')
print(s[i:i + 430])
print("count 'r26 = rep(r26, a, b':", s.count("r26 = rep(r26, a, b"))
