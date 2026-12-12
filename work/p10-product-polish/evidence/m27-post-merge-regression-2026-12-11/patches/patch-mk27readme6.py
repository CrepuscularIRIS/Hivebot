import io
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
old = 'F["c5how"], F["c5"] = F["c5lab"]            # 第五遍起这一步第一下试的是 New part，被拒之后点 Try again（K-081 的改法）；m16 那一遍是点 Continue\n'
assert s.count(old) == 1, s.count(old)
new = ('F["c5how"], F["c5"] = re.search(r"OK\\s+C5\\s+([A-Za-z ]+?) 后 (\\d+) 秒结果文件落盘", o("05-crash-recovery.txt")).groups()\n'
       '                                     # 第五遍起这一步第一下试的是 New part，被拒之后点 Try again（K-081 的改法）；m16 那一遍是点 Continue\n')
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
