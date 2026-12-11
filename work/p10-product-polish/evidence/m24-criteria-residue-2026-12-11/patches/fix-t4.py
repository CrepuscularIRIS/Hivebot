"""K-070、K-069 的结构钉子：这几处是 soak.mjs 主流程里的分支，没法单独跑，钉住调用形状。"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
p = R / "scripts/tests/soak_wait_test.py"; s = p.read_text(encoding="utf-8")
old = "    def test_units_take_their_baseline_only_after_both_tails_are_loaded(self):\n"
new = (
"    def test_an_interrupted_unit_only_counts_when_the_interruption_really_happened(self):\n"
"        # K-070（验收子代理读脚本时指出）：没等到 worker 开工「照样中断」只打一行日志；正常退出、崩溃这两步没做成也接着往下走。\n"
"        # 现在三处都是这一步没测到：记一条不过、这个单元不计通过\n"
"        self.has(\"if (rec.busyMs < 0) { fail('单元 ' + i + '：150 秒内 worker 没有开新一轮，没有中断'); return }\")\n"
"        self.assertTrue(\"照样中断\" not in self.text, \"没等到 worker 开工还在照样中断\")\n"
"        self.has(\"if (!stopped) { fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）'); return }\")\n"
"        self.has(\"const stopped = rec.kind === 'graceful-stop' ? await stopGracefully(\")\n\n"
"    def test_the_engines_left_behind_are_counted_as_a_failure_once(self):\n"
"        # K-072：单元收尾等会话尾超时原来记两条 FAIL（fail() 一次、rec.ok=false 一次）；现在只让这个单元不过\n"
"        self.has(\"rec.tailsAtEnd = (await waitTails(state, [chief, worker.id], 30000)) >= 0\")\n"
"        self.has(\"!rec.leftoverPaused && rec.tailsAtEnd\")\n\n"
"    def test_units_take_their_baseline_only_after_both_tails_are_loaded(self):\n")
assert s.count(old) == 1; s = s.replace(old, new)
old2 = '        self.assertNotIn("const med = (arr) => (arr.length ? arr[Math.floor(arr.length / 2)] : 0)", text)\n'
new2 = old2 + (
'        # 「后半段有没有变慢」那一步也用它（前后两半各取真中位数）\n'
'        self.assertIn("const first = median(normal.slice(0, half)), last = median(normal.slice(-half))", text)\n'
'        self.assertIn("ms(median(normal))", text)\n')
assert s.count(old2) == 1; s = s.replace(old2, new2)
print("ok")
if WRITE: p.write_text(s, encoding="utf-8")
