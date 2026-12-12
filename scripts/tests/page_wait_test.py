#!/usr/bin/env python3
"""等页面文字出现再读（scripts/lib/page-wait.sh 的 page_wait_text）。

背景（2026-12-11 第 37 轮，K-073）：入库的验收清单第 07 步「界面三处核对」打开 Plugins 页只等 2.5 秒、只读一次页面文字。
PR #66 合并后的回测里那一次读早了（读到的文字里没有「Installed plugins」），同一个 home 单独重跑 3 遍都过。
这里用假的探针喂一串页面文字，守着：
  · 等到那一段出现才返回 0，并把读到的页面文字留在 PAGE_TEXT 里；
  · 一直没出现就等到上限、返回 1；
  · 探针出错或输出是空的那些次不算出现；
  · 界面三处核对（R1、R2）读之前先等，不再等固定秒数；等的是页面内容（预设卡片、我们那一行插件），不是设置窗一开就在的左栏文字；
  · R1 判「没有插件的预设」之前，带「Set as new task default」的卡片至少要有一张（卡片没画出来时文字里当然没有插件）；
  · 开、关设置窗都是等到为止，不再数秒；
下半（同一天，R3）：读 Team 页的成员行、Bot 详情里的下拉、下拉的选项，都是「等到有再读」（page_wait_eval），
  不再是点完等固定秒数读一次。
  · 读不到的时候说「页面出错」还是「找不到」，调用处也分得开（第 37 轮复核：库函数分开了，调用处没有测试守）。
"""
import os
import shutil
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

    def test_a_probe_that_exits_with_1_is_told_apart_from_not_found(self):
        # 第 37 轮只读审查：探针出错退出 1 时，和「没等到」的 1 分不开——判据先看退出码，把「找不到成员 Bot」说成「页面出错」。
        # 探针自己退出 1 时返回 125（1 只留给「没等到」）
        fake = self.dir / "fake-probe-exit1"
        fake.write_text('#!/usr/bin/env bash\necho "boom" >&2; exit 1\n', encoding="utf-8")
        fake.chmod(0o755)
        rc, out, calls, err = self.ev([""], 2, probe=str(fake))
        self.assertEqual((rc, out), ("rc=125", "out=[]"), (rc, out, err))
        self.assertIn("boom", err)

    def test_output_from_a_failed_call_does_not_count_as_found(self):
        # 第 37 轮只读审查存活的变异：去掉「退出码是 0」这一半以后，出错那一次探针打印的东西会被当成读到了。
        # 这里探针每次都打印一个值、可是退出码是 1：不算有，等到上限；返回的是「页面出错」那一边的码，不是 0
        fake = self.dir / "fake-probe-out-rc1"
        # 这个假探针自己数被调了几次（写进 <脚本>.n）
        fake.write_text('#!/usr/bin/env bash\nn=$(cat "$0.n" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$0.n"; echo "75 830"; exit 1\n', encoding="utf-8")
        fake.chmod(0o755)
        rc, out, calls, err = self.ev([""], 2, probe=str(fake))
        self.assertEqual(rc, "rc=125", (rc, out, err))
        self.assertGreaterEqual(int(Path(str(fake) + ".n").read_text()), 2, "出错那一次不算有，要接着等")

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
        # 等的必须是「内容画出来了才有」的那一段：左栏的「Agent presets」设置窗一开就在，等它等于没等（第一版就错在这里）
        self.assertIn('page_wait_text 15 "New task default" $P', text)
        self.assertIn('page_wait_text 15 "record-keeping plugin" $P', text)
        self.assertNotIn('page_wait_text 15 "Agent presets" $P', text, "左栏的文字设置窗一开就在，等它等于没等")
        self.assertNotIn('page_wait_text 15 "Installed plugins" $P', text, "标题比列表先出来：要等的是我们那一行")
        self.assertNotIn("sleep 2.5   # 底栏的插头 = Plugins", text, "还在等固定秒数")
        self.assertLess(text.index('page_wait_text 15 "record-keeping plugin" $P'), text.index('R2="$('), "等的那一行要排在读 R2 之前")
        self.assertLess(text.index('page_wait_text 15 "New task default" $P'), text.index('R1="$('), "等的那一行要排在读 R1 之前")

    def test_r1_does_not_pass_before_the_cards_are_drawn(self):
        # R1 判的是「预设页的文字里没有插件的预设」：卡片还没画出来的时候，文字里当然没有——那不算数。
        # 带 「Set as new task default」的卡片至少要有一张。
        text = FOOT.read_text(encoding="utf-8")
        lines = text.split("\n")
        start = [i for i, l in enumerate(lines) if l.startswith('R1CARDS="$(printf')]
        self.assertEqual(len(start), 1, "R1 读出来之后要把卡片数取出来")
        i = start[0]
        j = next(k for k in range(i, len(lines)) if lines[k] == "esac")
        block = "\n".join(lines[i:j + 1])
        self.assertIn('"setDefaultCards":', block)
        good = '{"page":true,"hasWorkerPreset":false,"hasRouterPreset":false,"hasSuperagent":false,"setDefaultCards":3}'
        early = '{"page":true,"hasWorkerPreset":false,"hasRouterPreset":false,"hasSuperagent":false,"setDefaultCards":0}'
        ours = '{"page":true,"hasWorkerPreset":true,"hasRouterPreset":false,"hasSuperagent":true,"setDefaultCards":4}'
        for name, r1, want in (("卡片画出来了、没有插件的", good, "R1 OK"), ("卡片还没画出来", early, "R1 FAIL: 预设页的卡片还没有画出来"), ("有插件的预设", ours, "R1 FAIL")):
            cmd = subprocess.run(["bash", "-c", 'FAIL=0; R1="$1"; ' + block + '; echo "FAIL=$FAIL"', "t", r1],
                                 capture_output=True, text=True, timeout=30)
            self.assertEqual(cmd.returncode, 0, cmd.stderr)
            got = cmd.stdout.splitlines()
            self.assertTrue(got[0].startswith(want), (name, got, cmd.stderr))
            self.assertEqual(got[1], "FAIL=0" if want == "R1 OK" else "FAIL=1", (name, got))

    def test_opening_and_closing_the_settings_window_waits_instead_of_counting_seconds(self):
        # 原来是：点左下角、sleep 1.5、点 Settings、sleep 3；关的时候 sleep 1。机器慢的时候设置窗还没开就去点下一项了。
        text = FOOT.read_text(encoding="utf-8")
        self.assertNotIn("sleep 1.5; $P click button 'Settings' >/dev/null; sleep 3", text)
        body = text[text.index("open_settings() {"):text.index("# 关：")]
        self.assertNotIn("sleep ", body, "开设置窗不再靠固定秒数")
        self.assertIn("for i in $(seq 1 8); do", body, "左下角的菜单没出来就再点一次，有上限")
        self.assertIn("$P click button 'Settings' >/dev/null 2>&1", body)
        # 第 37 轮只读审查：3 秒不宽裕（nav-dump 那一遍点了 2 秒菜单还没出来）；菜单慢过上限就一开一关、永远等不到。下限 5 秒
        import re
        m = re.search(r"page_wait_eval ([0-9]+) ", body)
        self.assertTrue(m and int(m.group(1)) >= 5, body)
        self.assertIn("page_wait_eval 15", body, "点了之后要等设置窗的左栏")
        # 等不到的时候要留一行痕迹（第 37 轮只读审查存活的变异：这一行整行去掉，没有测试变红）
        self.assertIn('|| echo "注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）"', body)
        close = text[text.index("close_settings() {"):text.index("# 打开设置窗的 Team 页")]
        self.assertIn("page_wait_eval 15", close)
        self.assertIn('|| echo "注意：15 秒内设置窗还没有关（下面照常判）"', close)
        self.assertNotIn("sleep ", close, "关设置窗不再靠固定秒数")
        # 三条等待各等的是哪一个钮
        waits = [l for l in text.split("\n") if l.strip().startswith("page_wait_eval ") and "role=option" not in l]   # 不算 R3 等下拉选项的那一行
        self.assertEqual([self._label(l) for l in waits], ["Settings", "Team", "Close settings"], waits)

    @staticmethod
    def _label(line):
        # 那一行里 trim() === 后面跟着的名字
        import re
        m = re.search(r"trim\(\) === '([^']+)'", line)
        return m and m.group(1)

    def test_the_three_settings_window_waits_are_non_empty_only_when_that_button_is_there(self):
        # 让 bash 自己解析那一行的引号（假探针把它收到的参数原样写出来），再把表达式交给 node、配一个假的 document 求值。
        # 第一版把表达式内外都写成双引号，bash 把它切碎了——找子串的写法检查查不出来，这里会。
        text = FOOT.read_text(encoding="utf-8")
        waits = [l.strip() for l in text.split("\n") if l.strip().startswith("page_wait_eval ") and "role=option" not in l]   # 不算 R3 等下拉选项的那一行
        self.assertEqual(len(waits), 3, waits)
        with tempfile.TemporaryDirectory(prefix="page-wait-expr-") as d:
            fake = Path(d) / "fake-probe"
            cap = Path(d) / "args.txt"
            fake.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$@" > "' + str(cap) + '"\necho x\n', encoding="utf-8")
            fake.chmod(0o755)
            stub = Path(d) / "stub.mjs"
            stub.write_text(textwrap.dedent("""
                const expr = process.argv[2], LABEL = process.argv[3]
                const mk = (text, rects, attr, nav) => ({ innerText: text, getClientRects: () => rects, getAttribute: () => attr, inSettingsNav: nav })
                const visible = (text) => mk(text, [1], null, true)
                const hidden = (text) => mk(text, [], null, true)
                const ariaOnly = (label) => mk("", [1], label, true)
                const elsewhere = (text) => mk(text, [1], null, false)      // 同名的钮在页面的别处（侧栏里叫 Team 的成员的会话行、Overview 上它的卡片），不在设置窗的左栏里
                const cases = [
                  ["withIt", [visible("Overview"), ariaOnly(LABEL), visible("About DS Bot")]],
                  ["withItText", [visible(LABEL), visible("Overview")]],
                  ["withBadge", [visible(LABEL + "\\n2"), visible("Overview")]],
                  ["hiddenOnly", [hidden(LABEL), visible("Overview")]],
                  ["similar", [visible(LABEL + " x"), visible("Open settings file"), visible("About DS Bot"), visible("Overview")]],
                  ["none", []],
                  ["elsewhere", [elsewhere(LABEL), visible("Overview")]],
                  ["withItElsewhere", [elsewhere(LABEL), visible(LABEL + "\\n3")]],
                ]
                let BUTTONS = []
                globalThis.document = { querySelectorAll: (sel) => (sel === "button" ? BUTTONS : sel === "[role=dialog] nav[class*=settings-nav] button" ? BUTTONS.filter((b) => b.inSettingsNav) : []) }
                for (const [name, buttons] of cases) {
                  BUTTONS = buttons
                  try { console.log(name + "=" + JSON.stringify(eval(expr))) } catch (e) { console.log(name + "=ERR " + String(e.message).slice(0, 80)) }
                }
            """), encoding="utf-8")
            for line in waits:
                label = self._label(line)
                self.assertTrue(label, line)
                r = subprocess.run(["bash", "-c", 'P="$1"; . "$2"; ' + line.replace(" && break", ""), "t", str(fake), str(LIB)],
                                   capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 0, (line, r.stdout, r.stderr))
                args = cap.read_text(encoding="utf-8").split("\n")
                self.assertEqual((args[0], len(args)), ("eval", 3), (line, args))
                expr = args[1]
                out = subprocess.run(["node", str(stub), expr, label or ""], capture_output=True, text=True, timeout=30)
                self.assertEqual(out.returncode, 0, (label, out.stderr))
                got = dict(l.split("=", 1) for l in out.stdout.splitlines())
                self.assertNotIn("ERR", " ".join(got.values()), (label, got, expr))
                if "'closed'" in line:   # 关：钮在的时候回空串，钮不见了才回非空
                    for case in ("withIt", "withItText", "withBadge", "hiddenOnly", "similar", "none"):
                        self.assertEqual(got[case], '""' if case in ("withIt", "withItText", "withBadge") else '"closed"', (label, case, got))
                else:   # 开：钮在的时候回非空，不在回空串
                    for case in ("hiddenOnly", "similar", "none"):
                        self.assertEqual(got[case], '""', (label, "那个钮不在的时候要回空", case, got))
                    for case in ("withIt", "withItText", "withBadge"):
                        self.assertNotEqual(got[case], '""', (label, "那个钮在的时候要回非空", case, got))
                    if label == "Team":   # 第 43 轮，K-083：等设置窗左栏的那一条只在左栏里找——同名的钮只在别处，不算设置窗开了（按等的是哪个钮认这一条，不按选择器里的字：那一行退回整个页面上找时这里要红）
                        self.assertEqual(got["elsewhere"], '""', (label, "同名的钮只在别处时不能回非空", got))
                        self.assertNotEqual(got["withItElsewhere"], '""', (label, "左栏里有那一项时要回非空", got))



    def test_the_footprint_check_refuses_to_start_without_the_wait_functions(self):
        # 行为：page-wait.sh 在、里面是空的 → 什么都还没起就退出 2，话里点名 page_wait 的函数， stderr 上说
        import xvfb_reap_test as xr
        xr.need_reap_allowed()
        tmp = Path(tempfile.mkdtemp(prefix="page-wait-guard-"))
        try:
            bad = tmp / "badrepo/scripts/lib"
            bad.mkdir(parents=True)
            (bad / "xvfb.sh").write_text((ROOT / "scripts/lib/xvfb.sh").read_text(encoding="utf-8"), encoding="utf-8")
            (bad / "page-wait.sh").write_text("# 文件在，但是空的\n", encoding="utf-8")
            disp = xr.unique_display()
            env = {"PATH": os.environ["PATH"], "HIVEBOT_REPO": str(tmp / "badrepo"), "ACCEPT_APPIMAGE": __file__,
                   "ACCEPT_SQUASHFS_ROOT": str(ROOT), "ACCEPT_DIR": str(tmp / "acc")}
            r = subprocess.run(["bash", str(FOOT), str(tmp), str(tmp), str(tmp / "shots"), "File & shell"],
                               env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 2, (r.returncode, r.stdout[-300:], r.stderr[-300:]))
            self.assertIn("page-wait", r.stderr, r.stderr[-300:])
            self.assertIn("page_wait_text", r.stderr, r.stderr[-300:])
            self.assertIn("page_wait_eval", r.stderr, r.stderr[-300:])
            self.assertEqual(xr.xvfb_pids(disp), [], "说什么都没起，却起了东西")
            self.assertFalse((tmp / "acc").exists())
        finally:
            xr.kill_xvfb(disp)
            shutil.rmtree(tmp, ignore_errors=True)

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

    def _one(self, lines, prefix, after=-1):
        # 以 prefix 开头的那一行的行号（after 之后只能有一行）
        hit = [k for k, l in enumerate(lines) if k > after and l.lstrip().startswith(prefix)]
        self.assertEqual(len(hit), 1, (prefix, hit))
        return hit[0]

    def test_r3_tells_a_broken_page_from_a_row_or_a_dropdown_that_is_not_there(self):
        # 第 37 轮复核（存活的变异）：库函数 page_wait_eval 把「没等到」（1）和「探针出错」分开还不够，调用处也要分开。
        # 这里把调用处那两处读原样抽出来，用假的 page_wait_eval 喂结果：
        #   探针出错（自己退出 1，库函数回 125；超时退出 3；连不上、no page 退出 2）→ 说「页面出错」；
        #   没等到（1）→ 才说「找不到」；读到了 → 往下点。
        sites = (('XYR="$(page_wait_eval 15', "else $P xy $XYR >/dev/null",
                  "R3 FAIL: 读 Team 页时页面出错：", "R3 FAIL: 设置窗的 Team 页上找不到名字是「Recorder-A」的成员 Bot"),
                 ('XYB="$(page_wait_eval 15', "else $P xy $XYB >/dev/null",
                  "R3 FAIL: 读 Bot 详情时页面出错：", "R3 FAIL: Bot 详情里找不到 Agent preset 下拉"))
        lines = FOOT.read_text(encoding="utf-8").split("\n")
        for start, end, broken, missing in sites:
            i = self._one(lines, start)
            j = self._one(lines, end, i)
            block = "\n".join(lines[i:j])
            for rc, out, want in ((125, "", broken), (3, "", broken), (2, "", broken), (1, "", missing), (0, "417 265", "CLICKED")):
                body = ('FAIL=0; BOT=Recorder-A; WANT=\'""\'; XYERR="$(mktemp)"; P=true\n'
                        'page_wait_eval() { printf \'%s\\n\' "$FAKE_OUT"; return "$FAKE_RC"; }\n'
                        + block + '\n  else echo CLICKED; fi\necho "FAIL=$FAIL"')
                got = run_bash(body, "r3-call-site", env={"FAKE_RC": str(rc), "FAKE_OUT": out})
                self.assertEqual(got.returncode, 0, (start, rc, got.stderr))
                got_lines = got.stdout.splitlines()
                self.assertTrue(got_lines[0].startswith(want), (start, rc, got_lines, got.stderr))
                self.assertEqual(got_lines[-1], "FAIL=0" if want == "CLICKED" else "FAIL=1", (start, rc, got_lines))

    def test_r3_tells_a_broken_page_from_options_that_were_not_read(self):
        # 第三处读（下拉的选项）不经 page_wait_eval，直接问探针：探针出错（退出 1、2、3）要说「页面出错」，不能说成选项里没有我们的预设
        lines = FOOT.read_text(encoding="utf-8").split("\n")
        i = self._one(lines, 'R3="$($P eval')
        j = self._one(lines, 'case "$R3" in', i)
        self.assertEqual(lines[j + 1].strip(), "fi", "读到 case 那一行之后就是这个 if 的 fi")
        block = "\n".join(lines[i:j + 2])
        d = Path(tempfile.mkdtemp(prefix="r3-options-"))
        self.addCleanup(shutil.rmtree, d, True)
        probe = d / "probe"
        probe.write_text('#!/usr/bin/env bash\n[ "$1" = shot ] && { printf x > "$2"; exit 0; }\nprintf \'%s\\n\' "$FAKE_OUT"; exit "$FAKE_RC"\n',
                         encoding="utf-8")
        probe.chmod(0o755)
        broken = "R3 FAIL: 读下拉选项时页面出错："
        cases = ((3, "", broken), (2, "", broken), (1, "", broken),
                 (0, '{"options":["Creator mode","PTC mode"],"hasOurs":false}', "R3 OK: Bot 的预设下拉里没有插件的预设"),
                 (0, '{"options":["dsh-superagent"],"hasOurs":true}', "R3 FAIL"))
        for rc, out, want in cases:
            body = 'FAIL=0; SHOTS="$1"; XYERR="$(mktemp)"\n' + block + '\necho "FAIL=$FAIL"'
            got = run_bash(body, "r3-options", str(d), env={"FAKE_RC": str(rc), "FAKE_OUT": out, "P": str(probe)})
            self.assertEqual(got.returncode, 0, (rc, out, got.stderr))
            got_lines = got.stdout.splitlines()
            if want == broken:
                self.assertTrue(got_lines[0].startswith(want), (rc, out, got_lines, got.stderr))
            else:
                self.assertEqual([l for l in got_lines if l.startswith(("R3 OK", "R3 FAIL"))], [want], (rc, out, got_lines, got.stderr))
            self.assertEqual(got_lines[-1], "FAIL=0" if want.startswith("R3 OK") else "FAIL=1", (rc, out, got_lines))


if __name__ == "__main__":
    unittest.main()
