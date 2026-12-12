import io
NL = chr(10)
p = '/tmp/r38-run/docs-r38o.py'
s = io.open(p, encoding='utf-8').read()
old = 'old = rd(M27 + ' + chr(34) + 'README.md' + chr(34) + ')                                                  # 现在库里的那一份（第七、八次的文字从这里原样取）'
assert s.count(old) == 1, s.count(old)
new = 'old = io.open(' + chr(34) + '/tmp/r38-run/m27-README-HEAD.md' + chr(34) + ', encoding=' + chr(34) + 'utf-8' + chr(34) + ').read()   # d70740c8 里的那一份（第七、八次的文字从这里原样取；git show HEAD:… > 这个文件）'
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
compile(s, p, 'exec')
print('ok')