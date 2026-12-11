#!/usr/bin/env python3
"""等页面文字出现再读（scripts/lib/page-wait.sh 的 page_wait_text）。

背景（2026-12-11 第 37 轮，K-073）：入库的验收清单第 07 步「界面三处核对」打开 Plugins 页只等 2.5 秒、只读一次页面文字。
PR #66 合并后的回测里那一次读早了（读到的文字里没有「Installed plugins」），同一个 home 单独重跑 3 遍都过。
这里用假的探针喂一串页面文字，守着：
  · 等到那一段出现才返回 0，并把读到的页面文字留在 PAGE_TEXT 里；
  · 一直没出现就等到上限、返回 1；
  · 探针出错或输出是空的那些次不算出现；
  · 界面三处核对（R1、R2）读之前先等，不再等固定秒数。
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


if __name__ == "__main__":
    unittest.main()
