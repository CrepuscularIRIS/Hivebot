import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
bad = '（第七次复核，审这个日志提交的结论） |""' + NL
assert s.count(bad) == 1, s.count(bad)
s = s.replace(bad, '（第七次复核，审这个日志提交的结论） |"' + NL)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
