"""第 37 轮复核之后的返修，第二步：界面三处核对的前两处读，调用处真的把「页面出错」和「找不到」分开。
为什么还要改：返修提交 3a851ca0 只改了库函数（探针自己退出 1 时 page_wait_eval 回 125），调用处还是「退出码不是 0 就算页面出错」——
1 不等于 0，「没等到」仍然被说成「页面出错」加一段空的报错。复核也读错了（它说 1 会落到「找不到」那一支）。
给调用处补行为测试（fix-g1.py）之后一跑就红：/tmp/r37-run/tdd-red-9.txt。
用法：python3 fix-g1b.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
p = REPO / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
t = p.read_text(encoding="utf-8")


def rep(t, old, new, n=1):
    assert t.count(old) == n, (t.count(old), old[:70])
    return t.replace(old, new)


t = rep(t,
        "  # 页面出错和「找不到」分开判：探针出错时不看返回是不是空；探针自己的退出码是 1 时 page_wait_eval 回 125（1 只表示「没等到」），下面按退出码分。\n",
        "  # 页面出错和「找不到」分开判：page_wait_eval 回 0 并且有输出才算读到；回 1 是等到上限也没有（「找不到」）；\n"
        "  #   其余（探针自己退出 1 时它回 125、超时 3、no page 2……）是「页面出错」。所以先判「大于 1」，再判「不是 0、或者输出是空的」。\n"
        "  #   （第 37 轮返修只改了库函数，这里还是「不是 0」：1 仍然被说成「页面出错」。复核之后给这两处补了行为测试才看到。）\n")
t = rep(t, '  if [ "$XYRC" != 0 ]; then echo "R3 FAIL: 读 Team 页时页面出错：',
        '  if [ "$XYRC" -gt 1 ]; then echo "R3 FAIL: 读 Team 页时页面出错：')
t = rep(t, '  elif [ -z "$XYR" ]; then echo "R3 FAIL: 设置窗的 Team 页上找不到名字是',
        '  elif [ "$XYRC" != 0 ] || [ -z "$XYR" ]; then echo "R3 FAIL: 设置窗的 Team 页上找不到名字是')
t = rep(t, '    if [ "$XYBC" != 0 ]; then echo "R3 FAIL: 读 Bot 详情时页面出错：',
        '    if [ "$XYBC" -gt 1 ]; then echo "R3 FAIL: 读 Bot 详情时页面出错：')
t = rep(t, '    elif [ -z "$XYB" ]; then echo "R3 FAIL: Bot 详情里找不到 Agent preset 下拉"; FAIL=1\n',
        '    elif [ "$XYBC" != 0 ] || [ -z "$XYB" ]; then echo "R3 FAIL: Bot 详情里找不到 Agent preset 下拉"; FAIL=1\n')
# 第三处读（下拉的选项）直接问探针，不经 page_wait_eval：探针只要不是 0 就是出错，那一行不用改
assert t.count('if [ "$R3RC" != 0 ]; then') == 1
if WRITE:
    p.write_text(t, encoding="utf-8")
print(p.name, "ok")
