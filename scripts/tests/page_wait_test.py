#!/usr/bin/env python3
"""等页面文字出现再读（scripts/lib/page-wait.sh 的 page_wait_text）。

背景（2026-12-11 第 37 轮，K-073）：入库的验收清单第 07 步「界面三处核对」打开 Plugins 页只等 2.5 秒、只读一次页面文字。
PR #66 合并后的回测里那一次读早了（读到的文字里没有「Installed plugins」），同一个 home 单独重跑 3 遍都过。
这里用假的探针喂一串页面文字，守着：
  · 等到那一段出现才返回 0，并把读到的页面文字留在 PAGE_TEXT 里；
  · 一直没出现就等到上限、返回 1；
  · 探针出错或输出是空的那些次不算出现；
  · 界面三处核对（R1、R2）读之前先等，不再等固定秒数。
下半（同一天，R3）：读 Team 页的成员行、Bot 详情里的下拉、下拉的选项，都是「等到有再读」（page_wait_eval），
  不再是点完等固定秒数读一次。
"""
import os
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "scripts/lib/page-wait.sh"
FOOT = ROOT / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"

PROBE = textwrap.dedent("""
    #!/usr/bin/env bash
    # 假的探针：每被调一次，打印序列里的下一行；用完后反复给最后一行。FAKE_EMPTY 是开头输出空行的次数。
    n=$(cat "$FAKE_N" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE_N"
    [ "$n" = "${FAKE_FAIL_AT:-}" ] && { echo "boom" >&2; exit 3; }
    if [ "$n" -le "$FAKE_EMPTY" ]; then echo ""; exit 0; fi
    total=$(wc -l < "$FAKE_SEQ")
    if [ "$n" -gt "$total" ]; then n=$total; fi
    sed -n "$n"p "$FAKE_SEQ"
""")


def run_bash(body, *args, env=None):
    """bash -c <body> <名字> <参数…>；body 里的 $1、$2 就是 args（bash -c 的第一个参数是 command_string，之后才是位置参数）。"""
    e = dict(os.environ)
    e.update(env or {})
    return subprocess.run(["bash", "-c", body, *args], capture_output=True, text=True, env=e, timeout=60)


class PageWaitText(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(prefix="page-wait-test-")
        self.dir = Path(self.d.name)
        self.p = self.dir / "fake-probe"
        self.p.write_text(PROBE, encoding="utf-8")
        self.p.chmod(0o755)
        self.seq = self.dir / "seq.txt"
        self.n = self.dir / "n.txt"

    def tearDown(self):
        self.d.cleanup()

    def wait(self, lines, limit, needle="Installed plugins", empty=0):
        self.seq.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.n.write_text("0\n", encoding="utf-8")
        env = {"FAKE_SEQ": str(self.seq), "FAKE_N": str(self.n), "FAKE_EMPTY": str(empty), "PW_LIB": str(LIB), "PW_PROBE": str(self.p)}
        # bash -c 的位置参数要跟在 command_string 后面：$0 是名字，$1、$2 是上限和要等的文字
        out = run_bash('. "$PW_LIB"; page_wait_text "$1" "$2" "$PW_PROBE"; echo "rc=$?"; echo "calls=$(cat "$FAKE_N")"; echo "page=[$PAGE_TEXT]"',
                       "page-wait-test", str(limit), needle, env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        lines_out = out.stdout.splitlines()[-3:]
        return {"rc": lines_out[0], "calls": int(lines_out[1].split("=")[1]), "page": lines_out[2][len("page=["):-1], "raw": out.stdout}

    def test_it_waits_until_the_text_is_there(self):
        got = self.wait(["Settings", "Settings", "Settings", "Settings Installed plugins", "x"], 10)
        self.assertEqual(got["rc"], "rc=0", got["raw"])
        self.assertEqual(got["calls"], 4, got["raw"])
        self.assertEqual(got["page"], "Settings Installed plugins", got["raw"])

    def test_empty_readings_do_not_count_as_the_text(self):
        # 前三次探针什么都没读到（页面还没渲染出来、或者探针出错）：不算出现，接着等
        got = self.wait(["Installed plugins", "Installed plugins"], 10, empty=3)
        self.assertEqual(got["rc"], "rc=0", got["raw"])
        self.assertEqual(got["calls"], 4, got["raw"])
        self.assertEqual(got["page"], "Installed plugins", got["raw"])

    def test_it_gives_up_at_the_limit(self):
        got = self.wait(["Settings"], 2)
        self.assertEqual(got["rc"], "rc=1", got["raw"])
        self.assertEqual(got["page"], "Settings", got["raw"])

    def test_a_broken_probe_does_not_end_the_wait(self):
        env = {"PW_LIB": str(LIB), "PW_PROBE": "/nonexistent/probe"}
        out = run_bash('. "$PW_LIB"; page_wait_text 2 "Installed plugins" "$PW_PROBE"; echo "rc=$?"; echo "page=[$PAGE_TEXT]"', env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.splitlines()[-2:], ["rc=1", "page=[]"], out.stdout + out.stderr)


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
        self.seq.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.n.write_text("0\n", encoding="utf-8")
        self.err.write_text("", encoding="utf-8")
        env = {"FAKE_SEQ": str(self.seq), "FAKE_N": str(self.n), "FAKE_FAIL_AT": fail_at, "PW_LIB": str(LIB),
               "PW_PROBE": probe or str(self.p), "PW_ERR": str(self.err)}
        body = '. "$PW_LIB"; out="$(page_wait_eval "$1" "document.title" "$PW_PROBE" 2>"$PW_ERR")"; echo "rc=$?"; echo "out=[$out]"; echo "calls=$(cat "$FAKE_N")"; echo "err=[$(tr "\\n" "|" < "$PW_ERR" | cut -c1-160)]"'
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
        self.assertIn("No such file or directory", err, "探针的 stderr 要原样交给判据（判据据此写「页面出错」的原因）")

    def test_the_expression_reaches_the_probe_as_one_argument(self):
        # 表达式里有空格、括号、引号：必须是探针「eval」后面的那一个参数
        fake = self.dir / "fake-probe2"
        fake.write_text('#!/usr/bin/env bash\necho "argc=$# first=$1 second=[$2]"\n', encoding="utf-8")
        fake.chmod(0o755)
        body = '. "$PW_LIB"; page_wait_eval 5 "(() => 1 + 1)()" "$1"; echo "rc=$?"'
        cmd = subprocess.run(["bash", "-c", body, "t", str(fake)], capture_output=True, text=True, env=dict(os.environ, PW_LIB=str(LIB)), timeout=60)
        self.assertEqual(cmd.stdout.splitlines(), ["argc=2 first=eval second=[(() => 1 + 1)()]", "rc=0"], cmd.stdout + cmd.stderr)


class TheFootprintCheckWaits(unittest.TestCase):
    def test_r1_and_r2_read_only_after_the_page_text_is_there(self):
        text = FOOT.read_text(encoding="utf-8")
        self.assertIn('scripts/lib/page-wait.sh', text)
        self.assertIn("declare -F page_wait_text", text)
        self.assertIn('page_wait_text 15 "Agent presets" $P', text)
        self.assertIn('page_wait_text 15 "Installed plugins" $P', text)
        self.assertNotIn("sleep 2.5   # 底栏的插头 = Plugins", text, "还在等固定秒数")
        self.assertLess(text.index('page_wait_text 15 "Installed plugins" $P'), text.index('R2="$('), "等的那一行要排在读 R2 之前")
        self.assertLess(text.index('page_wait_text 15 "Agent presets" $P'), text.index('R1="$('), "等的那一行要排在读 R1 之前")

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
        self.assertIn("return o.length ? 'open' : ''", body, "选项没画出来就不能说画好了")


if __name__ == "__main__":
    unittest.main()
