import io
NL = chr(10)
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
lines = s.split(NL)
k = [n for n, l in enumerate(lines) if l.startswith('    r27 = rep(r27, "| reviews/ | recheck-6.md（第六次复核的结论）')]
assert len(k) == 1, k
i = k[0]
assert lines[i + 1].rstrip().endswith('"27-2")'), lines[i + 1][-20:]
o = lines[i][len('    r27 = rep(r27, "'):-2]
n = lines[i + 1].strip()
assert n.startswith('"') and n.endswith('"27-2")'), n[-12:]
n = n[1:n.rfind('"27-2")')]
n = n.rstrip()
if n.endswith(","):
    n = n[:-1]
lines[i] = '    _o = "' + o + '"'
lines[i + 1] = ('    _n = "' + n + '"\n'
                '    if _o in r27:\n'
                '        r27 = r27.replace(_o, _n)\n'
                '    else:\n'
                '        assert r27.count(_n) == 1, "27-2"     # 这个脚本跑过一遍之后锚点就是新的了')
s = NL.join(lines)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
