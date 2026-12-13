#!/usr/bin/env python3
"""review46-1 的 B1：范围放宽之后红出来的几页补一句（m7-verdict、m8、m22 手写的 README；m35 是生成脚本）。
改之前先断言树里的文件和提交里的一样。用法：patch-readmes2.py"""
import io, subprocess
R = "/tmp/bot-wt/r46/"; E = "work/p10-product-polish/evidence/"; NL = chr(10); F = chr(96) * 3
def head(path):
    return subprocess.run(["git", "-C", R, "show", "HEAD:" + path], capture_output=True, check=True).stdout.decode("utf-8")
def patch(path, old, new):
    s = head(path)
    assert io.open(R + path, encoding="utf-8").read() == s, ("树里的和提交里的不一样", path)
    assert s.count(old) == 1, (path, s.count(old), old[:50])
    io.open(R + path, "w", encoding="utf-8").write(s.replace(old, new)); print("改了", path)
patch(E + "m22-criteria-race-fix-2026-12-10/README.md",
      "patches/rerun2.sh <检出> <soak 试验目录> <演示运行目录> <输出目录>" + NL + F + NL,
      "patches/rerun2.sh <检出> <soak 试验目录> <演示运行目录> <输出目录>" + NL + F + NL + NL +
      "rerun2.sh 里写死了 /tmp/bot-demo-047：0.4.7 的 AppImage 和它的解包目录（squashfs-root）都要在这一目录下面（给 soak 试验目录做软链、给演示当安装包）。" + NL)
patch(E + "m8-upstream-049-2026-12-09/README.md",
      "评估脚本里的路径写的是当时开发机的位置（/tmp/bot-demo-049 等），换机器要改。",
      "评估脚本里的路径写的是当时开发机的位置，换机器要改：/tmp/bot-demo-049（0.4.9 的 AppImage 和解包目录）、/tmp/dsbot-trial-049（试验目录）；还借用 /tmp/bot-demo-047 下 0.4.7 自带的 node。")
patch(E + "m7-verdict-2026-12-09/README.md",
      "python3 -m pytest -q scripts/tests/verdict_library_test.py" + NL + F + NL,
      "python3 -m pytest -q scripts/tests/verdict_library_test.py" + NL + F + NL + NL +
      "negmatrix.sh 自己建 /tmp/negmatrix-nope 当「不存在的试验目录」，每次先 rm -rf 它：别把东西放在这个名字下面。" + NL)
m35 = E + "m35-post-merge-77-2026-12-12/patches/mk35.py"
o = 'A("m35 里的文件重出：" + T("python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/mk35.py .") + "（不带 --write 只比对）。")' + NL + 'A("")' + NL
n = o + 'A("清单的驱动 " + T("patches/accept-run.sh") + " 写死了 /tmp/bot-demo-047 下的 0.4.7 AppImage 和它的解包目录（squashfs-root）；上面跑清单那一条命令要它们在。")' + NL + 'A("")' + NL
patch(m35, o, n)
assert io.open("/tmp/r43-run/mk35.py", encoding="utf-8").read() == head(m35), "原件和提交里的不一样"
io.open("/tmp/r43-run/mk35.py", "w", encoding="utf-8").write(io.open(R + m35, encoding="utf-8").read()); print("原件同步")
