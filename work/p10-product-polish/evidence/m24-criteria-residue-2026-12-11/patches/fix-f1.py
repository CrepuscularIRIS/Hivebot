#!/usr/bin/env python3
"""第 37 轮返修（只读审查不阻塞的 5 条：补测试）。用法：python3 fix-f1.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
n = 0


def rep(rel, old, new, times=1):
    global n
    p = REPO / rel; t = p.read_text(encoding="utf-8")
    assert t.count(old) == times, (rel, t.count(old), old[:70])
    t = t.replace(old, new); n += 1
    if WRITE:
        p.write_text(t, encoding="utf-8")


# ---------- page_wait_test.py ----------
T = "scripts/tests/page_wait_test.py"
rep(T, '''        self.assertIn("page_wait_eval 3 ", body, "菜单里的 Settings 最多等 3 秒（等不到就再点一次左下角）")
''', '''        # 第 37 轮只读审查：3 秒不宽裕（nav-dump 那一遍点了 2 秒菜单还没出来）；菜单慢过上限就一开一关、永远等不到。下限 5 秒
        import re
        m = re.search(r"page_wait_eval ([0-9]+) ", body)
        self.assertTrue(m and int(m.group(1)) >= 5, body)
''')
rep(T, '''        self.assertIn("page_wait_eval 15", body, "点了之后要等设置窗的左栏")
''', '''        self.assertIn("page_wait_eval 15", body, "点了之后要等设置窗的左栏")
        # 等不到的时候要留一行痕迹（第 37 轮只读审查存活的变异：这一行整行去掉，没有测试变红）
        self.assertIn('|| echo "注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）"', body)
''')
rep(T, '''        self.assertIn("page_wait_eval 15", close)
''', '''        self.assertIn("page_wait_eval 15", close)
        self.assertIn('|| echo "注意：15 秒内设置窗还没有关（下面照常判）"', close)
''')
rep(T, '''    def test_the_expression_reaches_the_probe_as_one_argument(self):
''', '''    def test_a_probe_that_exits_with_1_is_told_apart_from_not_found(self):
        # 第 37 轮只读审查：探针出错退出 1 时，和「没等到」的 1 分不开——判据先看退出码，把「找不到成员 Bot」说成「页面出错」。
        # 探针自己退出 1 时返回 125（1 只留给「没等到」）
        fake = self.dir / "fake-probe-exit1"
        fake.write_text('#!/usr/bin/env bash\\necho "boom" >&2; exit 1\\n', encoding="utf-8")
        fake.chmod(0o755)
        rc, out, calls, err = self.ev([""], 2, probe=str(fake))
        self.assertEqual((rc, out), ("rc=125", "out=[]"), (rc, out, err))
        self.assertIn("boom", err)

    def test_output_from_a_failed_call_does_not_count_as_found(self):
        # 第 37 轮只读审查存活的变异：去掉「退出码是 0」这一半以后，出错那一次探针打印的东西会被当成读到了。
        # 这里探针每次都打印一个值、可是退出码是 1：不算有，等到上限；返回的是「页面出错」那一边的码，不是 0
        fake = self.dir / "fake-probe-out-rc1"
        fake.write_text('#!/usr/bin/env bash\\necho "75 830"; exit 1\\n', encoding="utf-8")
        fake.chmod(0o755)
        rc, out, calls, err = self.ev([""], 2, probe=str(fake))
        self.assertEqual(rc, "rc=125", (rc, out, calls))
        self.assertGreaterEqual(int(calls.split("=")[1]), 2, "出错那一次不算有，要接着等")

    def test_the_expression_reaches_the_probe_as_one_argument(self):
''')

# ---------- soak_wait_test.py ----------
S = "scripts/tests/soak_wait_test.py"
rep(S, '''    def test_soak_uses_it_for_the_summary_and_the_slowdown_check(self):
''', '''    def test_the_median_ignores_values_that_are_not_finite_numbers(self):
        # 第 37 轮只读审查存活的变异：去掉 Number.isFinite 那一层过滤，没有测试变红。NaN、Infinity 排不进序，会把中位数带坏
        code = ("import { median } from " + json.dumps(WAIT.as_uri()) + "; "
                "console.log(JSON.stringify([[NaN, 3000, 1000], [NaN, Infinity], [Infinity, -Infinity, 4000]].map((a) => median(a))))")
        proc = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertEqual(json.loads(proc.stdout), [2000, 0, 4000])

    def test_soak_uses_it_for_the_summary_and_the_slowdown_check(self):
''')
rep(S, '''        self.has("if (!stopped) { fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）'); return }")
''', '''        # 没做成那一步：记一条不过，这个单元就到这里（不接着当它重启过了）。但引擎这时多半已经停了——先把旧的清掉、把引擎拉起来，
        # 后面的单元才不会都报「会话尾没加载出来」（第 37 轮只读审查）。拉不起来就停，和下面重启失败一样。
        unit = self.text[self.text.index("async function unit("):self.text.index("async function main(")]
        block = unit[unit.index("if (!stopped) {"):]
        block = block[:block.index("\\n    }\\n") + len("\\n    }\\n")]
        self.assertIn("fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）')", block)
        self.assertIn("if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }", block)
        self.assertIn("if (!(await startEngine('没做成那一步之后'))) throw new Error('ENGINE_DOWN')", block)
        self.assertTrue(block.rstrip().endswith("return\\n    }"), block)
        self.assertNotIn("waitPausedOrFile(", block, "这一步没做成的单元不接着测中断之后的事")
        self.assertNotIn("if (!stopped) { fail(", self.text, "没做成就直接 return、不起引擎的旧写法")
        # 重启没起来就停（第 37 轮只读审查存活的变异：这一行不等结果，没有测试变红）
        self.has("if (!(await startEngine('正常退出之后'))) throw new Error('ENGINE_DOWN')")
''')
rep(S, '''    def test_units_take_their_baseline_only_after_both_tails_are_loaded(self):
''', '''    def test_rotation_records_when_the_chief_never_quiets_down_first(self):
        # 第 37 轮只读审查：轮转前等 Chief 空下来的返回值原来没人接（基线就有）——超时了也不记
        self.has("if ((await waitQuiet(chief, 120000, '轮转前等 Chief')) < 0) fail('轮转：轮转前 Chief 120 秒内没有空下来')")
        self.assertNotIn("  await waitQuiet(chief, 120000, '轮转前等 Chief')\\n", self.text, "轮转前等 Chief 的结果还是没人接")

    def test_units_take_their_baseline_only_after_both_tails_are_loaded(self):
''')

# ---------- verdict_library_test.py ----------
V = "scripts/tests/verdict_library_test.py"
rep(V, '''def _under_a_harness_whose_command_line_mentions_the_app(script):
''', '''def test_the_walk_marks_the_app_as_up_right_after_starting_it():
    # 写法（第 37 轮只读审查存活的变异）：APP_UP=1 紧跟在启动那一行后面。挪到「等应用就绪」之后的话，
    # 应用起来了、却没等到就绪的那条路上，收尾会当成没起过应用，不去等它退出。
    text = (REPO / MP).read_text(encoding='utf-8')
    lines = text.split('\\n')
    start = next(i for i, l in enumerate(lines) if 'setsid nohup ./squashfs-root/AppRun --remote-debugging-port="$PORT"' in l)
    assert lines[start + 1].strip() == 'APP_UP=1', lines[start:start + 2]
    ready = next(i for i, l in enumerate(lines) if 'hands ready 60000' in l)
    assert start + 1 < ready, (start, ready)
    assert sum(1 for l in lines if l.strip() == 'APP_UP=1') == 1


def _under_a_harness_whose_command_line_mentions_the_app(script):
''')
print(("wrote " if WRITE else "dry-run ok ") + str(n) + " edits")

