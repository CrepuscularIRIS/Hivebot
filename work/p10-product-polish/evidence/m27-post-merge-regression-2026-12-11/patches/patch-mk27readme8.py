import io
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
old = '看 RESULT 行里的 repo 是不是 %s（本页的脚本断言过）" % (q("ACCEPT_CLONE_URL"), q(M7))))'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, '看 RESULT 行里的 repo 是不是 %s（RESULT 行里写的是 7 位短号，和合并提交是同一个）" % (q("ACCEPT_CLONE_URL"), q(M7))))')
old2 = '| 被测 | main 的合并提交 %s（PR #70 合并进来 %s 个提交；'
assert s.count(old2) == 1, s.count(old2)
s = s.replace(old2, '| 被测 | main 的合并提交 %s（08b0d635 之后 %s 个提交，含合并提交；PR 一共 23 个提交加 1 个合并提交；')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
