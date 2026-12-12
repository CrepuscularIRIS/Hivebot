#!/usr/bin/env python3
"""给 fresh_boot_evidence_test.py 加 WorkStatus 一类（先红）。用法：python3 add-work-status-tests.py <检出>"""
import io, sys
p = sys.argv[1] + "/scripts/tests/fresh_boot_evidence_test.py"
s = io.open(p, encoding="utf-8").read()
NEW = r'''
class WorkStatus(unittest.TestCase):
    """K-081（第 38 轮）：fresh-boot.sh 在标记文件出现之后、停引擎之前，要等 worker 接的第一件委派（W1）离开 waiting。
    第 4 遍入库的验收清单（¤b9abbf4e¤）：worker 在问候那一轮用 ask_user 提了一个没人回答的问题；标记一出现判据就停了引擎，
    它的那一轮被切断，这件委派之后一直停在 waiting，下一次启动也不续跑（有没回答的提问），第 5 步 Chief 的 New part 因此被拒。"""

    def trial(self, works):
        import shutil
        import sqlite3
        import tempfile
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        home = os.path.join(root, "home-fresh", ".ds-bot", "bot")
        os.makedirs(home)
        con = sqlite3.connect(os.path.join(home, "coordination.sqlite"))
        con.execute("create table works (work_id text primary key, work_ref text, status text)")
        for i, (ref, status) in enumerate(works):
            con.execute("insert into works values (?, ?, ?)", ("w%d" % i, ref, status))
        con.commit()
        con.close()
        return root

    def run_main(self, root, ref="W1"):
        import contextlib
        import io
        from unittest import mock
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"DSBOT_TRIAL": root}), contextlib.redirect_stdout(out):
            rc = evidence.main(["--work-status", ref])
        return rc, out.getvalue().strip()

    def test_a_finished_work_is_0(self):
        for status in ("done", "failed", "stopped"):
            rc, out = self.run_main(self.trial([("W1", status)]))
            self.assertEqual((rc, out), (0, "W1=" + status))

    def test_a_work_still_waiting_is_3(self):
        rc, out = self.run_main(self.trial([("W1", "waiting")]))
        self.assertEqual((rc, out), (3, "W1=waiting"))

    def test_a_work_that_is_not_there_is_4_and_says_so(self):
        rc, out = self.run_main(self.trial([("W2", "done")]))
        self.assertEqual(rc, 4)
        self.assertIn("no-such-work", out)

    def test_a_missing_database_is_4_and_says_so(self):
        root = self.trial([])
        os.remove(os.path.join(root, "home-fresh", ".ds-bot", "bot", "coordination.sqlite"))
        rc, out = self.run_main(root)
        self.assertEqual(rc, 4)
        self.assertIn("no-coordination-db", out)

    def test_fresh_boot_waits_for_the_work_before_stopping_the_engine(self):
        text = (Path(__file__).resolve().parent.parent / "fresh-boot.sh").read_text(encoding="utf-8")
        a = text.index('echo "boot-check exit: $RC"')
        b = text.index("kill_own # 先停引擎", a)
        piece = text[a:b]
        self.assertIn("probe --work-status W1", piece)
        self.assertIn("注意（A4.1）", piece)      # 等不到只打注意，不算这一步不过：这一步判的是启动
        self.assertNotIn("RC=1", piece[piece.index("A4.1（"):])

    def run_loop(self, answers):
        import subprocess
        import tempfile
        text = (Path(__file__).resolve().parent.parent / "fresh-boot.sh").read_text(encoding="utf-8")
        a = text.index("# A4.1（")
        b = text.index("kill_own # 先停引擎", a)
        loop = text[a:b].replace("sleep 3", "true")
        with tempfile.TemporaryDirectory() as tmp:
            ans = os.path.join(tmp, "answers")
            with open(ans, "w", encoding="utf-8") as fh:
                fh.write(answers)
            fake = (
                "probe() { n=$(head -n 1 " + ans + "); sed -i '1d' " + ans + "; "
                '[ "$n" = 3 ] && { echo "W1=waiting"; return 3; }; echo "W1=done"; return "¤{n:-0}"; }' + "\n")
            return subprocess.run(["bash", "-c", fake + loop], capture_output=True, text=True, env={"PATH": os.environ["PATH"]})

    def test_the_wait_loop_stops_waiting_once_the_work_is_done(self):
        r = self.run_loop("3 3 0 3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
        self.assertTrue(r.stdout.startswith("A4.1 OK: W1=done"), r.stdout)

    def test_the_wait_loop_only_notes_when_the_work_never_finishes(self):
        r = self.run_loop("3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
        self.assertTrue(r.stdout.startswith("注意（A4.1）：W1=waiting"), r.stdout)
        self.assertIn("K-081", r.stdout)
'''.replace(chr(164), chr(96)).replace("¤{", "$" + "{")
tail = chr(10) * 2 + 'if __name__ == "__main__":'
assert s.count(tail) == 1, s.count(tail)
s = s.replace(tail, chr(10) + NEW + tail)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
