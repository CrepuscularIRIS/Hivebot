import io
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
old = 'ac = rep(ac, "合并后的回测（" + T("m27-post-merge-regression-2026-12-11") + "）没有再请复核。",\n             "合并后的回测（" + T("m27-post-merge-regression-2026-12-11") + "）是作者做的，记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "A1")'
assert s.count(old) == 1, s.count(old)
new = 'ac = rep(ac, "合并后的回测（" + T("work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11") + "）没有再请复核。",\n             "合并后的回测（" + T("work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11") + "）是作者做的，记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "A1")'
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
