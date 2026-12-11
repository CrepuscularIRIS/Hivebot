"""第 37 轮复核（通过，不阻塞 5 条）的返修，第一步：补两处测试缺口（复核不阻塞的第 1、2 条），改五处写坏的路径（第 3 条；复核说 6 处，实际是 5 处）。
第 4、5 条（PLAN 的变异数、README 标题的时间、多出来的空格）和占位、复核记录入库在下一步（docs-r37g2.py）。
用法：python3 fix-g1.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
EV = REPO / "work/p10-product-polish/evidence"
RUN = Path("/tmp/r37-run")
BT = chr(96)
BAD = BT + BT + "m24-criteria-residue-2026-12-11" + BT + "/"
GOOD = BT + "m24-criteria-residue-2026-12-11/"
out = {}


def rep(t, old, new, n=1):
    assert t.count(old) == n, (t.count(old), old[:60])
    return t.replace(old, new)


# 1. 界面三处核对：调用处把「页面出错」和「找不到」分开
p = REPO / "scripts/tests/page_wait_test.py"; t = p.read_text(encoding="utf-8")
END = '\n\nif __name__ == "__main__":\n    unittest.main()\n'
assert t.endswith(END) and t.count(END) == 1
t = t[:-len(END)] + "\n" + (RUN / "t-page-add.py").read_text(encoding="utf-8") + END
t = rep(t, "  不再是点完等固定秒数读一次。\n",
        "  不再是点完等固定秒数读一次。\n"
        "  · 读不到的时候说「页面出错」还是「找不到」，调用处也分得开（第 37 轮复核：库函数分开了，调用处没有测试守）。\n")
out[p] = t

# 2. 20 单元判据：没做成那一步之后，先清旧 launcher、再起新引擎
p = REPO / "scripts/tests/soak_wait_test.py"; t = p.read_text(encoding="utf-8")
A = "    def test_the_engines_left_behind_are_counted_as_a_failure_once(self):\n"
t = rep(t, A, (RUN / "t-soak-add.py").read_text(encoding="utf-8") + A)
out[p] = t

# 3. 五个证据页的第 37 轮补记里，路径写成了两个反引号开头、后面单反引号（补丁脚本的占位符换坏了）
n_all = 0
for d in ("m1-main-path-2026-12-09", "m21-independent-rerun-2026-12-10", "m22-criteria-race-fix-2026-12-10",
          "m23-post-merge-regression-2026-12-11", "m3-soak-20-2026-12-08"):
    p = EV / d / "README.md"; t = p.read_text(encoding="utf-8")
    n = t.count(BAD)
    print(d, "写坏的路径", n, "处")
    n_all += n
    assert n >= 1, d
    out[p] = t.replace(BAD, GOOD)
    assert BAD not in out[p], d
assert n_all == 5, n_all   # 复核说「6 处」，它列出的是五个文件各一处；数出来是 5

for p, t in out.items():
    if WRITE:
        p.write_text(t, encoding="utf-8")
    print(p.name, "ok")
