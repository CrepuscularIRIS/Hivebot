import io
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
i = s.find('    a = "- 合并后的回测（m27）和 457 条的整遍是作者做的，没有再请复核。"')
assert i > 0
j = s.find(chr(10) + chr(10), i)
seg = s[i:j]
lines = seg.split(chr(10))
assert lines[0].startswith("    a = ") and lines[1].startswith("b = ") and lines[2].startswith("if a in r26:") and lines[4].startswith("else:") and lines[5].startswith("    assert r26.count(b)"), lines
lines[1] = "    " + lines[1]
lines[2] = "    " + lines[2]
lines[3] = "        " + lines[3].strip()
lines[4] = "    " + lines[4]
s = s[:i] + chr(10).join(lines) + s[j:]
old = '"合并后的回测（" + T("work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11") + "）是作者做的，记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "A1")'
assert s.count(old) == 1, s.count(old)
s = s.replace(old, '"合并后的回测（" + T("work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11") + "）是作者做的；记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "A1")')
old = "和最后的目录对不上（run/ 下 65 个、整个 93 个）"
assert s.count(old) == 1, s.count(old)
s = s.replace(old, "和 run/ 下实有的 65 个（输出 41、截图 24）对不上")
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
i = s.find('    a = "- 合并后的回测（m27）')
print(s[i:i + 420])
