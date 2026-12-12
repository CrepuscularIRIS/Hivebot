import io
NL = chr(10)
p = '/tmp/r38-run/mk26h.py'
s = io.open(p, encoding='utf-8').read()
old = '    ("/tmp/r38-run/msg-log2.txt", "patches/msg-log2.txt"),' + NL
assert s.count(old) == 1, s.count(old)
if 'msg-log4.txt' not in s:
    s = s.replace(old, old + '    ("/tmp/r38-run/msg-log4.txt", "patches/msg-log4.txt"),' + NL)
io.open(p, 'w', encoding='utf-8').write(s)
compile(s, p, 'exec')
print('ok')