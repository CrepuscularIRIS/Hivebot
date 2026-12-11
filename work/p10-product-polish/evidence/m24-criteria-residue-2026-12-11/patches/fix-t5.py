#!/usr/bin/env python3
"""第 37 轮 K-073 的后半（R3）：先写测试。用法：python3 fix-t5.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
BT = chr(96)
Q = chr(34) * 3


def sub(old, new, count=1):
    global t
    old, new = old.replace("¤", BT), new.replace("¤", BT)
    n = t.count(old)
    assert n == count, (n, old[:80])
    t = t.replace(old, new)


# 文档串：补上这一半守着什么
sub("  · 界面三处核对（R1、R2）读之前先等，不再等固定秒数。\n" + Q,
    "  · 界面三处核对（R1、R2）读之前先等，不再等固定秒数。\n"
    "下半（同一天，R3）：读 Team 页的成员行、Bot 详情里的下拉、下拉的选项，都是「等到有再读」（page_wait_eval），\n"
    "  不再是点完等固定秒数读一次。\n" + Q)
# 假探针：FAKE_FAIL_AT 是第几次被调时出错（退出码 3，stderr 一行）
sub('    n=$(cat "$FAKE_N" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE_N"\n',
    '    n=$(cat "$FAKE_N" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE_N"\n'
    '    [ "$n" = "${FAKE_FAIL_AT:-}" ] && { echo "boom" >&2; exit 3; }\n')

NEW_CLASS = '''

class PageWaitEval(unittest.TestCase):
    """page_wait_eval：等探针求出来的值不是空的再回显。R3 读成员行、读下拉、读选项都靠它。"""

    def setUp(self):
        self.d = tempfile.TemporaryDirectory(prefix="page-wait-eval-test-")
        self.dir = Path(self.d.name)
        self.p = self.dir / "fake-probe"
        self.p.write_text(PROBE, encoding="utf-8")
        self.p.chmod(0o755)
        self.seq = self.dir / "seq.txt"
        self.n = self.dir / "n.txt"
        self.err = self.dir / "err.txt"

    def tearDown(self):
        self.d.cleanup()

    def ev(self, lines, limit, probe=None, fail_at=""):
        self.seq.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
        self.n.write_text("0\\n", encoding="utf-8")
        self.err.write_text("", encoding="utf-8")
        env = {"FAKE_SEQ": str(self.seq), "FAKE_N": str(self.n), "FAKE_FAIL_AT": fail_at, "PW_LIB": str(LIB),
               "PW_PROBE": probe or str(self.p), "PW_ERR": str(self.err)}
        body = '. "$PW_LIB"; out="$(page_wait_eval "$1" "document.title" "$PW_PROBE" 2>"$PW_ERR")"; echo "rc=$?"; echo "out=[$out]"; echo "calls=$(cat "$FAKE_N")"; echo "err=[$(cat "$PW_ERR")]"'
        cmd = subprocess.run(["bash", "-c", body, "page-wait-eval-test", str(limit)],
                             capture_output=True, text=True, env=dict(os.environ, **env), timeout=60)
        self.assertEqual(cmd.returncode, 0, cmd.stderr)
        return cmd.stdout.splitlines()[-4:]

    def test_it_waits_until_the_value_is_not_empty(self):
        rc, out, calls, err = self.ev(["", "", "75 830"], 10)
        self.assertEqual((rc, out, calls), ("rc=0", "out=[75 830]", "calls=3"))

    def test_empty_values_do_not_count(self):
        # 成员行还没画出来时表达式求出来是空串：不算有，接着等
        rc, out, calls, err = self.ev(["", "x=1"], 10)
        self.assertEqual((rc, out, calls), ("rc=0", "out=[x=1]", "calls=2"))

    def test_it_gives_up_at_the_limit_with_1(self):
        rc, out, calls, err = self.ev([""], 2)
        self.assertEqual((rc, out), ("rc=1", "out=[]"))

    def test_a_failing_call_in_the_middle_does_not_end_the_wait(self):
        rc, out, calls, err = self.ev(["", "found"], 10, fail_at="1")
        self.assertEqual((rc, out, calls), ("rc=0", "out=[found]", "calls=2"), err)

    def test_a_probe_that_keeps_failing_gives_its_own_exit_code(self):
        # 探针一直出错：等到上限，返回它自己的退出码（判据据此报「页面出错」），不是「找不到」的 1
        rc, out, calls, err = self.ev([""], 2, probe="/nonexistent/probe")
        self.assertEqual((rc, out), ("rc=127", "out=[]"))

    def test_the_expression_reaches_the_probe_as_one_argument(self):
        # 表达式里有空格、括号、引号：必须是探针「eval」后面的那一个参数
        fake = self.dir / "fake-probe2"
        fake.write_text('#!/usr/bin/env bash\\necho "argc=$# first=$1 second=[$2]"\\n', encoding="utf-8")
        fake.chmod(0o755)
        body = '. "$PW_LIB"; page_wait_eval 5 "(() => 1 + 1)()" "$1"; echo "rc=$?"'
        cmd = subprocess.run(["bash", "-c", body, "t", str(fake)], capture_output=True, text=True, timeout=60)
        self.assertEqual(cmd.stdout.splitlines(), ["argc=2 first=eval second=[(() => 1 + 1)()]", "rc=0"], cmd.stdout + cmd.stderr)
'''
sub('''

class TheFootprintCheckWaits(unittest.TestCase):
    def test_r1_and_r2_read_only_after_the_page_text_is_there(self):''',
    NEW_CLASS + '''

class TheFootprintCheckWaits(unittest.TestCase):
    def test_r1_and_r2_read_only_after_the_page_text_is_there(self):''')
sub('''        self.assertLess(text.index('page_wait_text 15 "Agent presets" $P'), text.index('R1="$('), "等的那一行要排在读 R1 之前")
''', '''        self.assertLess(text.index('page_wait_text 15 "Agent presets" $P'), text.index('R1="$('), "等的那一行要排在读 R1 之前")

    def test_r3_waits_for_the_row_the_dropdown_and_the_options(self):
        # 点完成员行、点开下拉之后，原来各等固定秒数（2.5 秒、1.5 秒）读一次；页面慢一点就判「找不到下拉」或 R3 FAIL
        text = FOOT.read_text(encoding="utf-8")
        self.assertIn("declare -F page_wait_eval", text)
        self.assertIn('XYR="$(page_wait_eval 15 ', text, "读 Team 页成员行要等到有")
        self.assertIn('XYB="$(page_wait_eval 15 ', text, "读 Bot 详情里的下拉要等到有")
        self.assertNotIn("$P xy $XYR >/dev/null; sleep 2.5", text, "点完成员行还在等固定秒数")
        self.assertNotIn("$P xy $XYB >/dev/null; sleep 1.5", text, "点开下拉还在等固定秒数")
        i_click = text.index("$P xy $XYB >/dev/null")
        i_wait = text.index("page_wait_eval 15", i_click)
        i_read = text.index('R3="$(', i_click)
        self.assertLess(i_click, i_wait, "先点下拉")
        self.assertLess(i_wait, i_read, "等到选项出来再读")
        body = text[i_wait:i_read]
        self.assertIn('[role=option]', body, "等的是下拉的选项已经画出来")
''')
print("ok", len(t.split("\n")), "lines")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
