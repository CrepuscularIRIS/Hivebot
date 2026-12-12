import io
p = "/tmp/r38-run/docs-r38m.py"
s = io.open(p, encoding="utf-8").read()
for old, new in [
    ('| 记成 K-084，合并前没有再改；以后在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来 | 只靠纪律（记在 K-084 里）；钉法还没有落成 | work/LOG.md 第 38 轮「第六次复核」「又出的错」；m26 的 reviews/recheck-6.md |',
     '| 记成 K-084，合并前没有再改；以后在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来（钉法还没有落成，只靠纪律，记在 K-084 里） | work/LOG.md 第 38 轮「第六次复核」「又出的错」；m26 的 reviews/recheck-6.md |'),
    ('| 这一条重写清楚（三处改正），后面接上合并后的回测 | 只靠纪律：往一条长句后面接新句之前，先把这一条从头读一遍 | work/LOG.md 第 38 轮「又出的错」；docs-public/RELEASE-NOTES.md 最上面一节的「重跑」 |',
     '| 这一条重写清楚（三处改正），后面接上合并后的回测；只靠纪律：往一条长句后面接新句之前，先把这一条从头读一遍 | work/LOG.md 第 38 轮「又出的错」；docs-public/RELEASE-NOTES.md 最上面一节的「重跑」 |'),
]:
    assert s.count(old) == 1, old[:30]
    s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
