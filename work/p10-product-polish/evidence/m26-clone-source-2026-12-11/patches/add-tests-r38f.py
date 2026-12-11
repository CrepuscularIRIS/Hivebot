#!/usr/bin/env python3
"""第二次复核（review-r38b）不阻塞第 6、8 条：给 K-081 那三处改动补用例（先红后绿的第一步——只加测试）。
用法：python3 add-tests-r38f.py <分支工作树>"""
import io, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve()


def patch(rel, pairs):
    p = R / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:60])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
    compile(s, rel, "exec")


patch("scripts/tests/fresh_boot_evidence_test.py", [
    # 假的 probe 认得 4（读不到）
    ("[ \"$n\" = 3 ] && { echo \"W1=waiting\"; return 3; }; echo \"W1=done\"; return \"${n:-0}\"; }",
     "[ \"$n\" = 3 ] && { echo \"W1=waiting\"; return 3; }; "
     "[ \"$n\" = 4 ] && { echo \"work-status=unknown reason=no-such-work（协调库里没有 W1 这件委派）\"; return 4; }; "
     "echo \"W1=done\"; return \"${n:-0}\"; }"),
    ('\n        self.assertIn("K-081", r.stdout)\n',
     '\n        self.assertIn("K-081", r.stdout)\n'
     '\n'
     '    def test_the_wait_loop_says_when_it_cannot_read_the_work(self):\n'
     '        """读不到这件委派的状态（退出码 4）时那一行要说「读不到」并带上原因，不能说成「还没有做完」。"""\n'
     '        r = self.run_loop("4")\n'
     '        self.assertEqual(r.returncode, 0, r.stderr)\n'
     '        self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)\n'
     '        self.assertTrue(r.stdout.startswith("注意（A4.1）：读不到"), r.stdout)\n'
     '        self.assertIn("no-such-work", r.stdout)\n'
     '        self.assertNotIn("还没有做完", r.stdout)\n'
     '\n'
     '    def test_the_wait_is_at_most_two_minutes(self):\n'
     '        """最多 40 次、每次 3 秒（说明里写的「最多等 120 秒」）：两个数都钉住。"""\n'
     '        text = (Path(__file__).resolve().parent.parent / "fresh-boot.sh").read_text(encoding="utf-8")\n'
     '        a = text.index("# A4.1（")\n'
     '        piece = text[a:text.index("kill_own # 先停引擎", a)]\n'
     '        self.assertIn("for i in $(seq 1 40)", piece)\n'
     '        self.assertIn("  sleep 3\\n", piece)\n'
     '\n'
     '    def test_a_database_that_cannot_be_opened_is_4_and_says_why(self):\n'
     '        """连接本身就出错（比如 -shm 建不了）也是 4 并说出原因，不是一段 traceback、退出码 1。"""\n'
     '        import sqlite3 as s3\n'
     '        import types\n'
     '        from unittest import mock\n'
     '        root = self.trial([("W1", "done")])\n'
     '\n'
     '        def boom(*args, **kwargs):\n'
     '            raise s3.OperationalError("unable to open database file")\n'
     '        stub = types.SimpleNamespace(connect=boom, Error=s3.Error)\n'
     '        with mock.patch.object(evidence, "sqlite3", stub):\n'
     '            rc, out = self.run_main(root)\n'
     '        self.assertEqual(rc, 4)\n'
     '        self.assertIn("coordination-db-error", out)\n'
     '        self.assertIn("unable to open database file", out)\n'),
])
patch("scripts/tests/crash_probe_test.py", [
    ("    def test_the_old_timeout_wording_is_gone(self):",
     "    def test_timeout_keeps_the_last_answer_even_if_the_last_evaluation_failed(self):\n"
     "        \"\"\"先被拒、后来页面求值出错：最后一次的返回和最后一次的出错都要带出来（返回不能被后一次出错清掉）。\"\"\"\n"
     "        got = self.run_probe([REFUSED] + [\"__ERR__\"] * 60, 60)      # 答案要够用完整个期限\n"
     "        self.assertEqual(got[\"code\"], 4)\n"
     "        self.assertIn(\"（最后一次 new-part 的返回：\" + REFUSED + \"）\", got[\"out\"])\n"
     "        self.assertIn(\"（最后一次页面求值出错：fetch failed）\", got[\"out\"])\n"
     "\n"
     "    def test_the_poll_interval_and_the_default_timeout_are_pinned(self):\n"
     "        \"\"\"每 3 秒试一次、默认 60 秒：这两个数写在说明里（测试里为了快自己定成 5 毫秒，所以这里对原文断言）。\"\"\"\n"
     "        text = PROBE.read_text(encoding=\"utf-8\")\n"
     "        self.assertIn(\"const NEWPART_POLL_MS = 3000\", text)\n"
     "        self.assertIn(\"Number(a2 || 60000)\", text)\n"
     "\n"
     "    def test_the_old_timeout_wording_is_gone(self):"),
])
print("tests added")
