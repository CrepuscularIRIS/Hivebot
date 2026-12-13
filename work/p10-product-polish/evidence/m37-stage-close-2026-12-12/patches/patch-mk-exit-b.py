#!/usr/bin/env python3
"""mk33.py、mk34.py 的收尾（它们的 if WRITE 里多一行 os.makedirs）。树里的和 /tmp 下重出用的原件一起改。"""
import io, subprocess
R = "/tmp/bot-wt/r46/"; E = "work/p10-product-polish/evidence/"; NL = chr(10)
OLD = ('else:' + NL + '    print("这一页写了（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")' + NL +
       '    if WRITE:' + NL + '        os.makedirs(D, exist_ok=True)' + NL + '        io.open(D + "README.md", "w", encoding="utf-8").write(text)' + NL)
NEW = ('else:' + NL + '    print("这一页%s（%d 行，%d 个文件）" % ("写了" if WRITE else "和重出来的不一样", len(text.splitlines()), n))' + NL +
       '    if not WRITE:' + NL + '        sys.exit(1)      # 只比对而不一致：退出码不能是 0（第 45 轮只读审查的 B9）' + NL +
       '    os.makedirs(D, exist_ok=True)' + NL + '    io.open(D + "README.md", "w", encoding="utf-8").write(text)' + NL)
for rel, orig in [(E + "m33-post-merge-76-2026-12-12/patches/mk33.py", "/tmp/r43-run/mk33.py"), (E + "m34-k083-2026-12-12/patches/mk34.py", "/tmp/r43-run/mk34.py")]:
    s = io.open(R + rel, encoding="utf-8").read()
    head = subprocess.run(["git", "-C", R, "show", "HEAD:" + rel], capture_output=True, check=True).stdout.decode("utf-8")
    assert s == head and s == io.open(orig, encoding="utf-8").read(), (rel, "不是提交里的那一份")
    assert s.count(OLD) == 1, (rel, s.count(OLD))
    n = s.replace(OLD, NEW)
    io.open(R + rel, "w", encoding="utf-8").write(n); io.open(orig, "w", encoding="utf-8").write(n); print("改了", rel, "和", orig)
