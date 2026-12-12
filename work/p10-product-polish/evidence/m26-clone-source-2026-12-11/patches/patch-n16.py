import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
# 这一句是 docs-r38m.py（上一个提交）写的；docs-r38n.py 里还没有。加到 LOG 段之前
old = '    log = rd("work/LOG.md")' + NL + '    assert log.endswith(NL)' + NL
assert s.count(old) == 1, s.count(old)
new = ('    r26 = rd(E + "README.md")' + NL +
       '    _o = "recheck6-prompt.md 等 |"' + NL +
       '    _n = "recheck6-prompt.md；第七次复核之后（这个提交）：docs-r38n.py、patch-docs-n5 到 n15.py、msg-log2.txt、msg-log3.txt 等 |"' + NL +
       '    if _o in r26:' + NL + '        r26 = r26.replace(_o, _n)' + NL +
       '    else:' + NL + '        assert r26.count(_n) == 1, "26-2"' + NL +
       '    io.open(R + "/" + E + "README.md", "w", encoding="utf-8").write(r26)   # --write 之外也写？不行：只在 WRITE 时写' + NL +
       '    if not WRITE:' + NL + '        io.open(R + "/" + E + "README.md", "w", encoding="utf-8").write(rd(E + "README.md").replace(_n, _o) if False else rd(E + "README.md"))' + NL) + old
# 太绕：改成只在 WRITE 时写
new = ('    if WRITE:' + NL +
       '        r26 = rd(E + "README.md")' + NL +
       '        _o = "recheck6-prompt.md 等 |"' + NL +
       '        _n = "recheck6-prompt.md；第七次复核之后（这个提交）：docs-r38n.py、patch-docs-n5 到 n15.py、msg-log2.txt、msg-log3.txt 等 |"' + NL +
       '        if _o in r26:' + NL + '            r26 = r26.replace(_o, _n)' + NL +
       '        else:' + NL + '            assert r26.count(_n) == 1, "26-2"' + NL +
       '        io.open(R + "/" + E + "README.md", "w", encoding="utf-8").write(r26)' + NL +
       '        print(E + "README.md 文件表那一行已改")' + NL) + old
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
