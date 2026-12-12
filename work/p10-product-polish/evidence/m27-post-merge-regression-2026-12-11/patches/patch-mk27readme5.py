import io
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
old = 're.search(r"OK\\s+C5\\s+(\\S+) 后 (\\d+) 秒结果文件落盘", o("05-crash-recovery.txt"))'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, 're.search(r"OK\\s+C5\\s+([A-Za-z ]+?) 后 (\\d+) 秒结果文件落盘", o("05-crash-recovery.txt"))')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
