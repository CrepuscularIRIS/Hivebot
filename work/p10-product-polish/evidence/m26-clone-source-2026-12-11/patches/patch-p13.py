import io
NL = chr(10)
p = '/tmp/r38-run/docs-r38o.py'
s = io.open(p, encoding='utf-8').read()
old = '另起 docs-r38o.py（m27 那一页改成「干净产物 + 三段复核」每次从头叠） | 落成工具的一半：出口处的内容比对在 docs-r38o.py 里；「跑完对着计划逐项数」还只靠纪律 | work/LOG.md 第 38 轮「第九次复核」；m27 的 reviews/recheck-9.md |'
assert s.count(old) == 1, s.count(old)
new = '另起 docs-r38o.py（m27 那一页改成「干净产物 + 三段复核」每次从头叠）。防再犯落成工具的一半：出口处的内容比对在 docs-r38o.py 里；「跑完对着计划逐项数」还只靠纪律 | work/LOG.md 第 38 轮「第九次复核」；m27 的 reviews/recheck-9.md |'
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
compile(s, p, 'exec')
print('ok')