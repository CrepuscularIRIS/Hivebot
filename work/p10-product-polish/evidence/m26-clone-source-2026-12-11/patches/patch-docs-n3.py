import io
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
# 1) m26 的那一句：改成不依赖「是不是第一次跑」——两种写法都认（脚本可能被跑过一遍）
old = 'r26 = rep(r26, "- 合并后的回测（m27）和 457 条的整遍是作者做的，没有再请复核。",\n              "- 合并后的回测（m27）和 457 条的整遍是作者做的；日志提交请同一位审查者看过一次（第七次复核：通过，必改 0 条、不阻塞 2 条，都处置了，见 m27 的「只读审查」）。", "26-1")'
assert s.count(old) == 1, s.count(old)
new = ('a = "- 合并后的回测（m27）和 457 条的整遍是作者做的，没有再请复核。"\n'
       'b = "- 合并后的回测（m27）和 457 条的整遍是作者做的；日志提交请同一位审查者看过一次（第七次复核：通过，必改 0 条、不阻塞 2 条，都处置了，见 m27 的「只读审查」）。"\n'
       'if a in r26:\n'
       '    r26 = rep(r26, a, b, "26-1")\n'
       'else:\n'
       '    assert r26.count(b) == 1, "26-1"\n')
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
