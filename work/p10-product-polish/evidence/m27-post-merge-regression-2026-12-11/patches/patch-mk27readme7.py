import io, re
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
old = 'REPO, MERGE, BRANCH = Path(sys.argv[1]), sys.argv[2], sys.argv[3]\n'
assert s.count(old) == 1, s.count(old)
new = ('REPO, MERGE, BRANCH = Path(sys.argv[1]), sys.argv[2], sys.argv[3]\n'
       'M8 = MERGE                # 8 位（git rev-parse --short=8）：地址、表头、git 命令用它\n'
       'M7 = MERGE[:7]            # 第 11、12 步 RESULT 行里的 repo 是 7 位短号（git log --format=%h）；只有那两处断言用它\n')
s = s.replace(old, new)
for old2, new2 in [
    ('assert F["repo"] == MERGE and F["dirty"].startswith("0")', 'assert F["repo"] == M8 and F["dirty"].startswith("0")'),
    ('assert STANDIN or (("repo " + MERGE) in F["w_result"] and ("repo " + MERGE) in F["d_result"])', 'assert STANDIN or (("repo " + M7) in F["w_result"] and ("repo " + M7) in F["d_result"])'),
    ('看 RESULT 行里的 repo 是不是 %s（本页的脚本断言过）" % (q("ACCEPT_CLONE_URL"), q(MERGE))))', '看 RESULT 行里的 repo 是不是 %s（本页的脚本断言过）" % (q("ACCEPT_CLONE_URL"), q(M7))))'),
]:
    assert s.count(old2) == 1, (old2[:50], s.count(old2))
    s = s.replace(old2, new2)
# 其余 % (… MERGE …) 一律换成 M8：逐行处理含 q(MERGE) 或 "08b0d635.." + MERGE 或 post-merge.sh " + MERGE 的地方
n = 0
lines = s.split(chr(10))
for i, l in enumerate(lines):
    if "MERGE" in l and "M8" not in l and "M7" not in l and "sys.argv" not in l:
        lines[i] = l.replace("MERGE", "M8"); n += 1
s = chr(10).join(lines)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok 改了", n, "行")
