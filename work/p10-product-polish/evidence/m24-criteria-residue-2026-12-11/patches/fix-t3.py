"""第 37 轮测试第三段：把前两段里写错的地方改对，再补 K-071 剩下的钉子（T2、T6、T7、T14）和 K-072 ② 的钉子。"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        c = s.count(old); assert c == 1, (rel, c, old[:70]); s = s.replace(old, new)
    print("ok", rel, len(pairs))
    if WRITE: p.write_text(s, encoding="utf-8")

# 前两段写错的：空闲读数的期望值、类头、诱饵
patch("scripts/tests/soak_wait_test.py", [
    ('        self.assertEqual(got["reads"], 4, "忙过一次之后要重新连着读到两次空闲", got)\n',
     '        # 忙过一次之后，要接着读到两次空闲才收工（第 2、3 次读数）；连着 1 次就算的写法会在第 2 次就收工\n'
     '        self.assertEqual(got["reads"], 3, "忙过一次之后要接着读到两次空闲：" + str(got))\n'),
    ('        got = call("waitIdle", [CHIEF], [state(), state(activity="busy"), state(), state(), state()], 30000)\n        self.assertEqual(got["reads"], 6, got)\n',
     '        # 空闲、忙、空闲、空闲：忙那一次把连着的计数清零，第 4 次读数才收工（连着 1 次就算的写法在第 1 次就收工）\n'
     '        got = call("waitIdle", [CHIEF], [state(), state(activity="busy"), state(), state(), state()], 30000)\n'
     '        self.assertEqual(got["reads"], 4, got)\n        self.assertEqual(got["out"], 3000, got)\n'),
])
patch("scripts/tests/verdict_rerun_findings_test.py", [
    ('        self.assertNotIn("engines=$(pgrep -f \'[e]ngine-host[.]mjs\' | wc -l)", text)\n        self.assertNotRegex(text, r"\\bnode\\b.*comm=")\n    def test_the_health_check_gets_the_trial_home_and_no_inherited_dsh_home(self):\n',
     '        self.assertNotIn("engines=$(pgrep -f \'[e]ngine-host[.]mjs\' | wc -l)", text)\n\n\n'
     'class SoakHealthCheckHome(unittest.TestCase):\n    def test_the_health_check_gets_the_trial_home_and_no_inherited_dsh_home(self):\n'),
])
patch("scripts/tests/engine_pids_test.py", [
    ('        decoy3 = self.start("MainThread", "/x/tools/hostXmjs " + PATTERN[:12] + "/src/hostXmjs")  # 命令行里的点要按字面匹配\n',
     '        decoy3 = self.start("MainThread", "/x/resources/app/src/hostXmjs --inspect")  # 命令行像、只差一个字符（点变成了 X）：要按字面匹配那个点\n'),
])

# K-071：T2、T6、T7（建群后读群名）
patch("scripts/tests/mp_group_title_test.py", [
    ("  · 走查脚本不把空的群名写成「None」，记一条不过（走查脚本后面还留着基线的默认群名，「自己认群」在走查里走不到，K-072）；\n",
     "  · 走查脚本不把空的群名写成「None」，记一条不过，在下一个检查点就停——不带着猜的群名去找证据（第 37 轮去掉了基线留下的默认群名那一行，K-072）；\n"
     "  · 读到的第一下就要等它读完、等标题只用剩下的时间、没等到要记下原因（第 36 轮只读审查的变异 T2、T6、T7 存活过）。\n"),
    ("    def test_it_gives_up_with_an_empty_title_and_says_what_it_saw(self):\n",
     "    def test_the_first_reading_is_awaited(self):\n"
     "        # 标题一开始就是新群：读一次就该收工（不等第一下的写法会先拿到「[object Promise]」，多读一次、多等 150 毫秒）\n"
     "        got = settle([GROUP + \" — DS Bot\"])\n"
     "        self.assertEqual(got[\"out\"][\"title\"], GROUP, got)\n"
     "        self.assertEqual(got[\"reads\"], 1, got)\n"
     "        self.assertEqual(got[\"out\"][\"titleMs\"], 0, got)\n\n"
     "    def test_it_gives_up_with_an_empty_title_and_says_what_it_saw(self):\n"),
    ("        self.assertTrue(\"o.titleSeen = st.seen\" in text, \"没等到标题时没记下读到的是什么\")\n",
     "        self.assertTrue(\"o.titleSeen = st.seen\" in text, \"没等到标题时没记下读到的是什么\")\n"
     "        self.assertTrue(\"o.why = 'window title is not the new group'\" in text, \"没等到标题时没记下原因\")\n"
     "        # 等标题只用这一步剩下的时间（从点「Create group chat」起算），不是整段上限\n"
     "        self.assertTrue(\"settleTitle(() => ev('document.title'), [a1, a2], Math.max(0, ms - (Date.now() - t0)))\" in text, \"等标题没有用剩下的时间\")\n"),
    ("        self.assertTrue('if [ -n \"$GROUP\" ]; then ok \"建好了' in text, \"群名是空的时候不能说建好了\")\n",
     "        self.assertTrue('if [ -n \"$GROUP\" ]; then ok \"建好了' in text, \"群名是空的时候不能说建好了\")\n"
     "        self.assertTrue('GROUP=\"You, Chief, $BOT\"' not in text, \"走查脚本还留着基线的默认群名：标题没读到时它会把猜的群名传给会话证据脚本\")\n"
     "        self.assertTrue(\"不带着猜的群名去找证据\" in text, \"没读到标题时要说明走查到此为止\")\n"),
])
# K-071：T14（交活那一行限首行）
patch("scripts/tests/main_path_evidence_test.py", [
    ("    \"\"\"第 35 轮：Chief 的收尾措辞会变（6 遍演示里有过 1 遍只回「[PASS]」，K-064）。收尾看的是「成员交活之后 Chief 回过话」，不看措辞。\"\"\"\n",
     "    \"\"\"第 35 轮：Chief 的收尾措辞会变（6 遍演示里有过 1 遍没有出声——会话里是一句界面不显示的静默话「[PASS]」，K-064）。\n"
     "    收尾看的是「成员交活之后，Chief 在这个群的会话记录里回过话」，不看措辞。\"\"\"\n"),
    ("    def test_the_reading_still_counts_the_wrapups_that_name_the_file(self):\n",
     "    def test_only_a_relay_whose_first_line_announces_the_handoff_counts(self):\n"
     "        # 「finished the work you asked for」出现在成员说的话里、但不在转投的首行：那不是交活通知，之后 Chief 回的话不算收尾\n"
     "        s = scene()\n"
     "        evs = s[CHIEF_G]\n"
     "        i = max(k for k, ev in enumerate(evs) if \"finished the work you asked for\" in (mp_evidence._relay_text(ev) or \"\"))\n"
     "        s[CHIEF_G] = evs[:i] + [relay('[Group chat \"' + GROUP + '\" · Recorder-A]' + NL + \"done — Recorder-A finished the work you asked for\")] + evs[i + 1:]\n"
     "        self.assertEqual(bad_names(s), [\"wrapup\"])\n\n"
     "    def test_the_reading_still_counts_the_wrapups_that_name_the_file(self):\n"),
])
print("done")
