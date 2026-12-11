"""这一轮的变异脚本：审查者的 45 项和上一轮的 24 项各留一份（只换两处过期的锚点），再加这一轮新改的地方。"""
from pathlib import Path
M22 = Path("work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10")
OUT = Path("/tmp/r37-run")

# 1) 审查者的 45 项：S11、S17 的锚点改成本轮改完之后的原文（那两行这一轮改了）
s = (M22 / "reviews/mutate-reviewer.py").read_text(encoding="utf-8")
a1 = """     "  if ((await waitTails(state, [chief, worker.id], 30000)) < 0) fail('单元 ' + i + '：收尾时会话尾没加载出来')\\n",
     "", T_SOAK),"""
b1 = """     "  rec.tailsAtEnd = (await waitTails(state, [chief, worker.id], 30000)) >= 0",
     "  rec.tailsAtEnd = true", T_SOAK),"""
assert s.count(a1) == 1, s.count(a1)
s = s.replace(a1, b1)
a2 = """     "  await waitQuiet(chief, 120000, '暖场前')\\n", "", T_SOAK),"""
b2 = """     "if ((await waitQuiet(chief, 120000, '暖场前')) < 0) { fail('暖场：Chief 120 秒内没有空下来'); log('RESULT: FAIL (1)'); process.exit(2) }\\n", "await waitQuiet(chief, 120000, '暖场前')\\n", T_SOAK),"""
assert s.count(a2) == 1, s.count(a2)
s = s.replace(a2, b2)
s = s.replace('"""review-r36 自己的变异检查：', '"""review-r36 的 45 项变异（第 37 轮的副本：只把 S11、S17 两处过期的锚点换成本轮改完之后的原文，其余没动）。\n原说明：', 1)
(OUT / "mutate-reviewer-r37.py").write_text(s, encoding="utf-8")

# 2) 上一轮的 24 项：N5 的锚点改了
m = (M22 / "patches/mutate.py").read_text(encoding="utf-8")
a3 = """ ("N5", SOAKD+"soak.mjs", "  if ((await waitTails(state, [chief, worker.id], 30000)) < 0) fail('单元 ' + i + '：收尾时会话尾没加载出来')\\n", "", SOAK_T, "单元收尾前不等会话尾"),"""
b3 = """ ("N5", SOAKD+"soak.mjs", "  rec.tailsAtEnd = (await waitTails(state, [chief, worker.id], 30000)) >= 0", "", SOAK_T, "单元收尾前不等会话尾"),"""
assert m.count(a3) == 1, m.count(a3)
m = m.replace(a3, b3)
m = m.replace('"""K-067、K-068 修复的变异检查：', '"""上一轮的 24 项变异（第 37 轮的副本：只把 N5 过期的锚点换掉，其余没动）。\n原说明：', 1)
(OUT / "mutate-mine-r37.py").write_text(m, encoding="utf-8")
print("ok")
