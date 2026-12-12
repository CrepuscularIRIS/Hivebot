import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
# 这一块在 --recount 那一支之后才跑（else 分支里），而 --recount 模式下 WRITE 也为真——顺序错了：--recount --write 会把它写回去又没重算。挪到 recount 之后、统一出口。
i = s.find('    if WRITE:' + NL + '        r26 = rd(E + "README.md")' + NL + '        _o = "recheck6-prompt.md 等 |"')
j = s.find('        print(E + "README.md 文件表那一行已改")' + NL, i) + len('        print(E + "README.md 文件表那一行已改")' + NL)
block = s[i:j]
s = s[:i] + s[j:]
k = s.find('for p, s in out.items():')
assert k > 0
newblock = ('# m26 文件表那一行（第八次复核不阻塞第 1 条）：两种模式都要落地；recount 读的是改过的那一份' + NL +
            'r26f = rd(E + "README.md")' + NL +
            '_o = "recheck6-prompt.md 等 |"' + NL +
            '_n = "recheck6-prompt.md；第七次复核之后（这个提交）：docs-r38n.py、patch-docs-n5 到 n16.py、msg-log2.txt、msg-log3.txt 等 |"' + NL +
            'if _o in r26f:' + NL + '    r26f = r26f.replace(_o, _n)' + NL +
            'else:' + NL + '    assert r26f.count(_n) == 1, "26-2"' + NL +
            'if E + "README.md" in out:' + NL +
            '    m = re.search("共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）", out[E + "README.md"])' + NL +
            '    assert m' + NL +
            '    out[E + "README.md"] = r26f.replace(m.group(0), "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）" % (count_now(E), count_now(E) + 1))' + NL +
            'else:' + NL +
            '    out[E + "README.md"] = r26f' + NL + NL)
s = s[:k] + newblock + s[k:]
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
