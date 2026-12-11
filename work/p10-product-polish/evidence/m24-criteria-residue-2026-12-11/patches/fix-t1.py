"""第 37 轮（K-069 到 K-073）测试第一段：先写测试，改实现之前看它红。"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        c = s.count(old); assert c == 1, (rel, c, old[:60]); s = s.replace(old, new)
    print("ok", rel, len(pairs))
    if WRITE: p.write_text(s, encoding="utf-8")
def insert_before(rel, starts_with, new_lines):
    p = R / rel; L = p.read_text(encoding="utf-8").split("\n")
    idx = [i for i, l in enumerate(L) if l.startswith(starts_with)]
    assert len(idx) == 1 and not any(l == new_lines[0] for l in L), (rel, starts_with, len(idx))
    L[idx[0]:idx[0]] = new_lines; print("ok insert-before", rel, len(new_lines))
    if WRITE: p.write_text("\n".join(L), encoding="utf-8")

insert_before("scripts/tests/soak_wait_test.py", "class SoakUsesTheSharedWaits(unittest.TestCase):", [
    "class IdleNeedsTwoReadings(unittest.TestCase):",
    "    def test_one_idle_reading_is_not_enough_and_two_in_a_row_are(self):",
    "        got = call(\"waitIdle\", [CHIEF], [state()] * 2, 30000)",
    "        self.assertGreaterEqual(got[\"out\"], 0, got)",
    "        self.assertEqual(got[\"reads\"], 2, got)",
    "        got = call(\"waitIdle\", [CHIEF], [state(activity=\"busy\")] + [state()] * 3, 30000)",
    "        self.assertEqual(got[\"reads\"], 4, \"忙过一次之后要重新连着读到两次空闲\", got)",
    "",
    "    def test_a_busy_reading_in_between_resets_the_count(self):",
    "        got = call(\"waitIdle\", [CHIEF], [state(), state(activity=\"busy\"), state(), state(), state()], 30000)",
    "        self.assertEqual(got[\"reads\"], 6, got)",
    "",
    "    def test_idle_gives_up_at_the_limit(self):",
    "        got = call(\"waitIdle\", [CHIEF], [state(activity=\"busy\")], 5000)",
    "        self.assertEqual(got[\"out\"], -1, got)",
    "",
    "",
])
patch("scripts/tests/soak_wait_test.py", [
    ("        self.assertEqual(self.text.count(\"await waitTails(state, [chief, worker.id], 30000)\"), 2)\n        self.has(\"await waitTurn(state, worker.id, w0, 150000)\")\n",
     "        self.assertEqual(self.text.count(\"await waitTails(state, [chief, worker.id], 30000)\"), 2)\n        self.has(\"await waitTurn(state, worker.id, w0, 150000)\")\n"
     "        # 先等会话尾、再记起点（K-067 在单元里的那一处；第 36 轮只读审查的 S15：顺序对调了，只数出现次数的测试照旧绿）\n"
     "        unit_body = self.text[self.text.index(\"async function unit(\"):self.text.index(\"async function main(\")]\n"
     "        self.assertLess(unit_body.index(\"await waitTails(state, [chief, worker.id], 30000)\"), unit_body.index(\"const w0 = lastTurn(v0, worker.id), c0 = lastTurn(v0, chief)\"))\n"
     "        self.assertLess(unit_body.index(\"const w0 = lastTurn(v0, worker.id)\"), unit_body.index(\"const text = 'Task ' + i + ' of ' \"), \"起点要在发话之前记\")\n"),
    ("        self.has(\"await waitQuiet(chief, 120000, '暖场前')\")\n",
     "        self.has(\"if ((await waitQuiet(chief, 120000, '暖场前')) < 0) { fail('暖场：Chief 120 秒内没有空下来')\")\n"),
    ("    def test_units_take_their_baseline_only_after_both_tails_are_loaded(self):\n",
     "    def test_a_timeout_waiting_for_the_tails_at_the_end_of_a_unit_is_counted_once(self):\n"
     "        # 单元收尾等会话尾超时：旧写法记两条 FAIL（fail() 一次、rec.ok=false 一次）。守住「只记一条」：收尾那一步不再用 fail()\n"
     "        unit_body = self.text[self.text.index(\"async function unit(\"):self.text.index(\"async function main(\")]\n"
     "        self.assertNotIn(\"fail('单元 ' + i + '：收尾时会话尾没加载出来')\", unit_body)\n\n"
     "    def test_units_take_their_baseline_only_after_both_tails_are_loaded(self):\n"),
])
print("done")
