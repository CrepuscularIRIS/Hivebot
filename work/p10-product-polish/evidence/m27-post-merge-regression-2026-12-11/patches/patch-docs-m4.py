import io
p = "/tmp/r38-run/docs-r38m.py"
s = io.open(p, encoding="utf-8").read()
# 1) A2 这一处：只换成「整遍在合并之后的主线上跑过」这一句（不再重复「457 条的整遍」）
old1 = '"457 条的整遍在合并之后的主线上跑过：" + PY + "（" + T(M27.rstrip("/")) + "）。", "A1")'
assert s.count(old1) == 1, s.count(old1)
s = s.replace(old1, '"整遍在合并之后的主线上跑过：" + PY + "（" + T(M27.rstrip("/")) + "）。", "A1")')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
