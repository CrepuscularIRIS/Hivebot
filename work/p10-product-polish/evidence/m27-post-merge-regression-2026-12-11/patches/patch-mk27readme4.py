import io
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
i = s.find('F["c5lab"] = one(')
j = s.find(chr(10), i)
line = s[i:j]
assert "Try again" not in line
s = s[:i] + 'F["c5how"], F["c5"] = re.search(r"OK\\s+C5\\s+(\\S+) 后 (\\d+) 秒结果文件落盘", o("05-crash-recovery.txt")).groups()' + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
