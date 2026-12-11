"""主路径走查建群后读群名的那一处（main-path-walk.sh 的 P3 → mp-hands.mjs 的 newgroup）。

群窗口的标题就是群名，会话证据脚本（mp_evidence.py）拿它去找「Chief · <群名>」「<成员> · <群名>」那两段会话。
2026-12-10 第 35 轮第二次重跑：侧栏里群那一行一出现脚本就读了一次标题，窗口切得慢，读到的是上一个会话的「Recorder-A」，
3 遍里 2 遍跟着它认错了群、整遍判不过（K-068；产品本身是好的，文件照常落盘）。这里守着三处：
  · 标题等到就是新群（以「You, 」开头、带着两个成员的名字）为止；等不到就留空、记下读到的是什么；
  · 走查脚本不把空的群名写成「None」，记一条不过，在下一个检查点就停——不带着猜的群名去找证据（第 37 轮去掉了基线留下的默认群名那一行，K-072）；
  · 读到的第一下就要等它读完、等标题只用剩下的时间、没等到要记下原因（第 36 轮只读审查的变异 T2、T6、T7 存活过）。
  · 会话证据脚本拿到的名字不是群窗口标题的样子时，不拿它当群名。
"""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts"
TITLE = SCRIPTS / "mp-title.mjs"
HANDS = SCRIPTS / "mp-hands.mjs"
WALK = SCRIPTS / "main-path-walk.sh"
GROUP = "You, Chief, Recorder-A"
MEMBERS = ["Chief", "Recorder-A"]

NODE = """
import { settleTitle } from WAIT_URI;
const a = JSON.parse(process.argv[1]);
const titles = a.titles; let i = 0; let t = 0; let reads = 0;
// 和 mp-hands.mjs 里真正读标题的 ev() 一样是异步的（第一版测试用的是同步函数，漏掉了「没等它读完」这个错）
const read = async () => { reads += 1; const v = titles[Math.min(i, titles.length - 1)]; i += 1; return v; };
const out = await settleTitle(read, a.members, a.leftMs, { now: () => t, pause: async (ms) => { t += ms; } });
console.log(JSON.stringify({ out, reads, elapsed: t }));
"""


def settle(titles, left_ms=30000):
    code = NODE.replace("WAIT_URI", json.dumps(TITLE.as_uri()))
    argv = json.dumps({"titles": titles, "members": MEMBERS, "leftMs": left_ms})
    proc = subprocess.run(["node", "--input-type=module", "-e", code, argv], capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise AssertionError("node 退出码 " + str(proc.returncode) + "：" + proc.stderr.strip()[-600:])
    return json.loads(proc.stdout.strip().splitlines()[-1])


class TitleAfterNewGroup(unittest.TestCase):
    def test_the_title_read_right_after_the_row_appears_can_still_be_the_old_chat(self):
        # 侧栏里群那一行出来了，窗口还停在上一个会话上；4 次读数之后才切过来
        got = settle(["Recorder-A", "Recorder-A", "Recorder-A", "Recorder-A", GROUP + " — DS Bot"])
        self.assertEqual(got["out"]["title"], GROUP, got)
        self.assertEqual(got["reads"], 5, got)
        self.assertEqual(got["out"]["titleMs"], 600, got)

    def test_the_first_reading_is_awaited(self):
        # 标题一开始就是新群：读一次就该收工（不等第一下的写法会先拿到「[object Promise]」，多读一次、多等 150 毫秒）
        got = settle([GROUP + " — DS Bot"])
        self.assertEqual(got["out"]["title"], GROUP, got)
        self.assertEqual(got["reads"], 1, got)
        self.assertEqual(got["out"]["titleMs"], 0, got)

    def test_it_gives_up_with_an_empty_title_and_says_what_it_saw(self):
        got = settle(["Recorder-A"], 1000)
        self.assertEqual(got["out"]["title"], "", got)
        self.assertEqual(got["out"]["seen"], "Recorder-A", got)
        self.assertGreater(got["reads"], 1, "只读了一次就下了结论")
        self.assertGreaterEqual(got["elapsed"], 1000)

    def test_a_group_title_needs_you_and_both_members(self):
        # 「Group with Chief and Recorder-A」带着两个成员的名字，但不是群窗口标题的样子
        code = ("import { isGroupTitle, stripTitle } from " + json.dumps(TITLE.as_uri()) + "; "
                "const ok = (t) => isGroupTitle(t, " + json.dumps(MEMBERS) + "); "
                "console.log(JSON.stringify([ok(" + json.dumps(GROUP + " — DS Bot") + "), ok('Recorder-A'), ok('You, Chief'), ok('You, Chief, Someone else'), stripTitle(null), ok('Group with Chief and Recorder-A')]))")
        proc = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertEqual(json.loads(proc.stdout), [True, False, False, False, "", False])


class TheThreeFilesAgree(unittest.TestCase):
    def test_hands_waits_for_the_title_and_reports_what_it_saw(self):
        text = HANDS.read_text(encoding="utf-8")
        self.assertTrue("from './mp-title.mjs'" in text, "mp-hands.mjs 没有用 mp-title.mjs")
        self.assertTrue("await settleTitle(" in text)
        self.assertTrue("o.title = await ev('document.title')" not in text, "还在只读一次标题")
        self.assertTrue("o.titleSeen = st.seen" in text, "没等到标题时没记下读到的是什么")
        self.assertTrue("o.why = 'window title is not the new group'" in text, "没等到标题时没记下原因")
        # 等标题只用这一步剩下的时间（从点「Create group chat」起算），不是整段上限
        self.assertTrue("settleTitle(() => ev('document.title'), [a1, a2], Math.max(0, ms - (Date.now() - t0)))" in text, "等标题没有用剩下的时间")

    def test_the_walk_does_not_turn_an_empty_title_into_a_group_name(self):
        text = WALK.read_text(encoding="utf-8")
        self.assertTrue("""jget 'v.get("title") or ""'""" in text)
        self.assertTrue("""jget 'v.get("title")'""" not in text, "空的群名会变成「None」")
        self.assertTrue('if [ -n "$GROUP" ]; then ok "建好了' in text, "群名是空的时候不能说建好了")
        self.assertTrue('GROUP="You, Chief, $BOT"' not in text, "走查脚本还留着基线的默认群名：标题没读到时它会把猜的群名传给会话证据脚本")
        self.assertTrue("不带着猜的群名去找证据" in text, "没读到标题时要说明走查到此为止")

    def test_the_evidence_script_ignores_a_name_that_is_not_a_group_title(self):
        text = (SCRIPTS / "mp_evidence.py").read_text(encoding="utf-8")
        self.assertTrue('if not group or not group.startswith("You, "):' in text)


if __name__ == "__main__":
    unittest.main()
