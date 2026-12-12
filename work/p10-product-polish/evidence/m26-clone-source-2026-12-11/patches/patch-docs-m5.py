import io
p = "/tmp/r38-run/docs-r38m.py"
s = io.open(p, encoding="utf-8").read()
old = 'assert ("repo " + MERGE) in F["w_result"] and ("repo " + MERGE) in F["d_result"] and F["repo"] == MERGE'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, 'assert ("repo " + MERGE[:7]) in F["w_result"] and ("repo " + MERGE[:7]) in F["d_result"] and F["repo"] == MERGE   # RESULT 行里的 repo 是 7 位短号')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
