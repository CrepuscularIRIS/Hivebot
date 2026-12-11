"""20 单元判据（soak.mjs）里「等」的逻辑：喂假的状态序列，不用起 DS-Bot。

soak.mjs 的等待函数在证据目录的 soak-wait.mjs 里（它不自己去读状态，读数由调用方传进去）。
第 35 轮作者两次重跑都停在暖场（K-067），这里守着那几处：
  · 轮次号在发话那一刻就前进，Chief 还没开口时也读得到「轮次变大了、人空着」——不能当成它回完了；
  · 我们自己发的那句里也有 PONG，不能当成 Chief 回了 PONG；
  · 会话尾（latestTurn、preview、lastBotAt）没从记录里加载出来之前没有值，不能当成 0。
"""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts"
WAIT = SCRIPTS / "soak-wait.mjs"
SOAK = SCRIPTS / "soak.mjs"
CHIEF = "chief"
OWN = "Reply with exactly the word PONG and nothing else. Do not use any tools."
DONE = 'Done ✅ — TEAM_TOOLS created boot-check.txt in the workspace with content "ok"'
LIMIT = 180000

# 在 node 里用假状态序列调 soak-wait.mjs 里的一个函数：states 每读一次用一条，用完后反复给最后一条；
# 时钟只在停顿时前进，所以「读了多少次、过了多久」都能断言。
NODE = """
import * as w from WAIT_URI;
const a = JSON.parse(process.argv[1]);
const states = a.states; let i = 0; let t = 0; let reads = 0;
const read = async () => { reads += 1; const v = states[Math.min(i, states.length - 1)]; i += 1; return v; };
const opts = { now: () => t, pause: async (ms) => { t += ms; } };
const out = await w[a.function](read, ...a.args, a.limit, opts);
console.log(JSON.stringify({ out, reads, elapsed: t }));
"""


def state(turn=7, reply_at=1000, preview=DONE, activity="idle", last_at=5000):
    """一次 state() 的读数里和一个 Bot 有关的部分（DS-Bot 的 bot 条目 = Bot 自己 + 会话尾）。没有值的字段就不写。"""
    bot = {"id": CHIEF, "name": "Chief"}
    if last_at is not None:
        bot["lastAt"] = last_at
    if turn is not None:
        bot["latestTurn"] = turn
    if reply_at is not None:
        bot["lastBotAt"] = reply_at
    if preview is not None:
        bot["preview"] = preview
    return {"bots": [bot], "activity": {CHIEF: activity}}


# 会话尾还没从记录里加载出来：bot 条目上只有它自己，没有 lastAt、preview、latestTurn、lastBotAt
UNLOADED = state(turn=None, reply_at=None, preview=None, last_at=None)
# 加载出来的空会话（轮转之后 Chief 的新会话）：lastAt 是 0、preview 是空的，没有轮次号
EMPTY = state(turn=None, reply_at=None, preview="", last_at=0)
# 轮次号先到、会话尾还没到（DS-Bot 的轮次号另有一份实时的记法，会比会话尾先出现）
TURN_ONLY = state(turn=8, reply_at=None, preview=None, last_at=None)


def call(function, args, states, limit=LIMIT):
    code = NODE.replace("WAIT_URI", json.dumps(WAIT.as_uri()))
    argv = json.dumps({"function": function, "args": args, "states": states, "limit": limit})
    proc = subprocess.run(["node", "--input-type=module", "-e", code, argv], capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise AssertionError("node 退出码 " + str(proc.returncode) + "：" + proc.stderr.strip()[-600:])
    return json.loads(proc.stdout.strip().splitlines()[-1])


def wait_replied(states, before, limit=LIMIT):
    return call("waitReplied", [CHIEF, before], states, limit)


BEFORE = {"replyAt": 1000, "preview": DONE}


class WarmupReply(unittest.TestCase):
    def test_the_turn_number_moving_at_send_does_not_count_as_a_reply(self):
        # 发话那一刻轮次号就从 7 变成 8，Chief 空着、末条还是上一句；真正的回话 5 次读数之后才来
        states = [state(turn=8)] * 5 + [state(turn=8, reply_at=9000, preview="PONG")] * 3
        got = wait_replied(states, BEFORE)
        self.assertEqual(got["out"].get("preview"), "PONG", got)
        self.assertTrue(got["out"].get("replied"), got)
        self.assertEqual(got["reads"], 6, "它没等到 Chief 的回话就收工了")

    def test_our_own_message_with_pong_in_it_is_not_chief_replying(self):
        # Chief 一直没开口：界面上最后一条是我们发的那句（里面就有 PONG 这个词），lastBotAt 没变
        got = wait_replied([state(turn=8, preview=OWN)] * 500, BEFORE)
        self.assertEqual(got["out"]["ms"], -1, got)
        self.assertFalse(got["out"].get("replied"), got)
        self.assertGreaterEqual(got["elapsed"], LIMIT, "没到上限就收工了")

    def test_an_error_card_ends_the_wait_without_a_bot_reply(self):
        # 一轮立刻出错：干过活（忙过一次）、界面上的末条换成了报错卡——连着三次空着就收工，不用等到上限
        states = [state(turn=8, preview=OWN, activity="busy")] + [state(turn=8, reply_at=1000, preview="Could not reach the model service")] * 10
        got = wait_replied(states, BEFORE)
        self.assertGreaterEqual(got["out"]["ms"], 0, got)
        self.assertFalse(got["out"].get("replied"), got)
        self.assertEqual(got["out"]["preview"], "Could not reach the model service")
        self.assertEqual(got["reads"], 4, "报错卡出来了还在等")

    def test_an_error_card_that_is_a_bot_item_also_ends_the_wait(self):
        states = [state(turn=8, preview="Could not reach the model service", reply_at=9000)] * 5
        got = wait_replied(states, BEFORE)
        self.assertTrue(got["out"].get("replied"), got)
        self.assertEqual(got["out"]["preview"], "Could not reach the model service")

    def test_nothing_happening_runs_out_the_clock(self):
        got = wait_replied([state(turn=8)], BEFORE, 6000)
        self.assertEqual(got["out"]["ms"], -1, got)
        self.assertGreaterEqual(got["elapsed"], 6000)


class TailNotLoadedYet(unittest.TestCase):
    def test_turn_number_is_unknown_until_the_tail_is_loaded(self):
        # soak-wait.mjs 的 turnOf：有值回那个数，没加载出来回 undefined（JSON 里是 null）
        code = ("import { turnOf } from " + json.dumps(WAIT.as_uri()) + "; "
                "console.log(JSON.stringify([turnOf(" + json.dumps(UNLOADED) + ", " + json.dumps(CHIEF) + ") ?? null, "
                "turnOf(" + json.dumps(state(turn=6)) + ", " + json.dumps(CHIEF) + ")]))")
        proc = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertEqual(json.loads(proc.stdout), [None, 6], "会话尾没加载出来时应该回 undefined，不是 0")
        code = code.replace(" ?? null, ", " ?? null, turnOf(" + json.dumps(EMPTY) + ", " + json.dumps(CHIEF) + ") ?? null, ")
        proc = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(json.loads(proc.stdout), [None, 0, 6], "加载出来的空会话是第 0 轮")

    def test_waiting_for_the_tails_returns_once_they_are_loaded(self):
        got = call("waitTails", [[CHIEF]], [UNLOADED] * 3 + [state()], 30000)
        self.assertGreaterEqual(got["out"], 0, got)
        self.assertEqual(got["reads"], 4)

    def test_waiting_for_the_tails_wants_every_bot(self):
        # Chief 的到了、worker 的还没到：接着等
        loaded = state()["bots"][0]
        half = {"bots": [loaded, {"id": "worker", "name": "TEAM_TOOLS"}], "activity": {}}
        both = {"bots": [loaded, {"id": "worker", "name": "TEAM_TOOLS", "lastAt": 0, "preview": ""}], "activity": {}}
        got = call("waitTails", [[CHIEF, "worker"]], [half] * 4 + [both], 30000)
        self.assertEqual(got["reads"], 5, got)

    def test_a_turn_number_alone_does_not_mean_the_tail_is_there(self):
        got = call("waitTails", [[CHIEF]], [TURN_ONLY] * 3 + [state()], 30000)
        self.assertEqual(got["reads"], 4, got)
        got = call("waitTurn", [CHIEF, 7], [TURN_ONLY] * 3 + [state(turn=6)] * 2 + [state(turn=8)], 30000)
        self.assertEqual(got["reads"], 6, got)

    def test_an_empty_session_is_loaded_the_moment_its_tail_is_there(self):
        # 第 36 轮第一次重跑：轮转之后 Chief 的新会话是空的，第一版拿轮次号当「加载完」的标志，13 个单元全被挡住
        got = call("waitTails", [[CHIEF]], [UNLOADED] * 2 + [EMPTY], 30000)
        self.assertGreaterEqual(got["out"], 0, got)
        self.assertEqual(got["reads"], 3, got)
        got = call("waitTurn", [CHIEF, 0], [EMPTY] * 2 + [state(turn=1)], 30000)
        self.assertEqual(got["reads"], 3, got)

    def test_waiting_for_the_tails_gives_up_at_the_limit(self):
        got = call("waitTails", [[CHIEF, "worker"]], [UNLOADED], 5000)
        self.assertEqual(got["out"], -1, got)
        self.assertGreaterEqual(got["elapsed"], 5000)


class IdleNeedsTwoReadings(unittest.TestCase):
    def test_one_idle_reading_is_not_enough_and_two_in_a_row_are(self):
        got = call("waitIdle", [CHIEF], [state()] * 2, 30000)
        self.assertGreaterEqual(got["out"], 0, got)
        self.assertEqual(got["reads"], 2, got)
        got = call("waitIdle", [CHIEF], [state(activity="busy")] + [state()] * 3, 30000)
        # 忙过一次之后，要接着读到两次空闲才收工（第 2、3 次读数）；连着 1 次就算的写法会在第 2 次就收工
        self.assertEqual(got["reads"], 3, "忙过一次之后要接着读到两次空闲：" + str(got))

    def test_a_busy_reading_in_between_resets_the_count(self):
        # 空闲、忙、空闲、空闲：忙那一次把连着的计数清零，第 4 次读数才收工（连着 1 次就算的写法在第 1 次就收工）
        got = call("waitIdle", [CHIEF], [state(), state(activity="busy"), state(), state(), state()], 30000)
        self.assertEqual(got["reads"], 4, got)
        self.assertEqual(got["out"], 3000, got)

    def test_idle_gives_up_at_the_limit(self):
        got = call("waitIdle", [CHIEF], [state(activity="busy")], 5000)
        self.assertEqual(got["out"], -1, got)


class MedianIsSorted(unittest.TestCase):
    """K-069：汇总里的「中位数」原来取的是按时间顺序排在中间的那一个，不排序。"""

    def test_the_median_sorts_and_handles_even_and_odd_counts(self):
        code = ("import { median } from " + json.dumps(WAIT.as_uri()) + "; "
                "console.log(JSON.stringify([[12], [3, 1, 2], [4, 1, 3, 2], [5, 1, 9, 3, 7], []].map((a) => median(a.map((x) => x * 1000)))))")
        proc = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertEqual(json.loads(proc.stdout), [12000, 2000, 2500, 5000, 0])

    def test_the_median_ignores_values_that_are_not_finite_numbers(self):
        # 第 37 轮只读审查存活的变异：去掉 Number.isFinite 那一层过滤，没有测试变红。NaN、Infinity 排不进序，会把中位数带坏
        code = ("import { median } from " + json.dumps(WAIT.as_uri()) + "; "
                "console.log(JSON.stringify([[NaN, 3000, 1000], [NaN, Infinity], [Infinity, -Infinity, 4000]].map((a) => median(a))))")
        proc = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertEqual(json.loads(proc.stdout), [2000, 0, 4000])

    def test_soak_uses_it_for_the_summary_and_the_slowdown_check(self):
        text = SOAK.read_text(encoding="utf-8")
        self.assertIn("median, ", text[text.index("import {"):text.index("} from './soak-wait.mjs'")])
        self.assertNotIn("const med = (arr) => (arr.length ? arr[Math.floor(arr.length / 2)] : 0)", text)
        # 「后半段有没有变慢」那一步也用它（前后两半各取真中位数）
        self.assertIn("const first = median(normal.slice(0, half)), last = median(normal.slice(-half))", text)
        self.assertIn("ms(median(normal))", text)


class SoakUsesTheSharedWaits(unittest.TestCase):
    def setUp(self):
        self.text = SOAK.read_text(encoding="utf-8")

    def has(self, needle, why=""):
        self.assertTrue(needle in self.text, why + "：soak.mjs 里找不到 " + needle)

    def test_soak_imports_the_shared_waits_and_defines_none_of_its_own(self):
        self.has("from './soak-wait.mjs'")
        for name in ("waitIdle", "waitTurn", "waitReplied", "waitTails", "waitFile("):
            if name == "waitFile(":
                continue
            self.assertTrue(("async function " + name + "(") not in self.text, name + " 在 soak.mjs 里还有一份")

    def test_warmup_waits_for_the_tail_then_for_a_real_reply(self):
        self.has("await waitTails(state, [chief], 30000)")
        self.has("if ((await waitQuiet(chief, 120000, '暖场前')) < 0) { fail('暖场：Chief 120 秒内没有空下来')")
        self.has("const before = { replyAt: replyAt(b0, chief), preview: String(b0.preview || '') }")
        self.has("await waitReplied(state, chief, before, 180000)")
        self.has("!warmed.replied")
        self.assertTrue("h0 = lastTurn(" not in self.text, "暖场还在用轮次号当起点")

    def test_a_timeout_waiting_for_the_tails_at_the_end_of_a_unit_is_counted_once(self):
        # 单元收尾等会话尾超时：旧写法记两条 FAIL（fail() 一次、rec.ok=false 一次）。守住「只记一条」：收尾那一步不再用 fail()
        unit_body = self.text[self.text.index("async function unit("):self.text.index("async function main(")]
        self.assertNotIn("fail('单元 ' + i + '：收尾时会话尾没加载出来')", unit_body)

    def test_an_interrupted_unit_only_counts_when_the_interruption_really_happened(self):
        # K-070（验收子代理读脚本时指出）：没等到 worker 开工「照样中断」只打一行日志；正常退出、崩溃这两步没做成也接着往下走。
        # 现在三处都是这一步没测到：记一条不过、这个单元不计通过
        self.has("if (rec.busyMs < 0) { fail('单元 ' + i + '：150 秒内 worker 没有开新一轮，没有中断'); return }")
        self.assertNotIn("if (rec.busyMs < 0) log(", self.text, "没等到 worker 开工还是只打一行日志、照样中断")
        # 没做成那一步：记一条不过，这个单元就到这里（不接着当它重启过了）。但引擎这时多半已经停了——先把旧的清掉、把引擎拉起来，
        # 后面的单元才不会都报「会话尾没加载出来」（第 37 轮只读审查）。拉不起来就停，和下面重启失败一样。
        unit = self.text[self.text.index("async function unit("):self.text.index("async function main(")]
        block = unit[unit.index("if (!stopped) {"):]
        block = block[:block.index("\n    }\n") + len("\n    }\n")]
        self.assertIn("fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）')", block)
        self.assertIn("if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }", block)
        self.assertIn("if (!(await startEngine('没做成那一步之后'))) throw new Error('ENGINE_DOWN')", block)
        self.assertTrue(block.rstrip().endswith("return\n    }"), block)
        self.assertNotIn("waitPausedOrFile(", block, "这一步没做成的单元不接着测中断之后的事")
        self.assertNotIn("if (!stopped) { fail(", self.text, "没做成就直接 return、不起引擎的旧写法")
        # 重启没起来就停（第 37 轮只读审查存活的变异：这一行不等结果，没有测试变红）
        self.has("if (!(await startEngine('正常退出之后'))) throw new Error('ENGINE_DOWN')")
        self.has("const stopped = rec.kind === 'graceful-stop' ? await stopGracefully(")

    def test_the_old_launcher_is_cleared_before_the_engine_is_started_again(self):
        # 第 37 轮复核（存活的变异）：两行对调——先起新引擎、再清旧 launcher——新引擎和没清掉的旧引擎同时在一个 home 上，没有测试变红。
        unit = self.text[self.text.index("async function unit("):self.text.index("async function main(")]
        block = unit[unit.index("if (!stopped) {"):]
        block = block[:block.index("\n    }\n") + len("\n    }\n")]
        kill = block.index("if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }")
        start = block.index("startEngine('没做成那一步之后')")
        self.assertLess(kill, start, "先把旧的 launcher 清掉、等它退出，再起新引擎")
        self.assertLess(block.index("await waitLauncherExit(5000)"), start, "等旧 launcher 退出也要在起新引擎之前")

    def test_the_engines_left_behind_are_counted_as_a_failure_once(self):
        # K-072：单元收尾等会话尾超时原来记两条 FAIL（fail() 一次、rec.ok=false 一次）；现在只让这个单元不过
        self.has("rec.tailsAtEnd = (await waitTails(state, [chief, worker.id], 30000)) >= 0")
        self.has("!rec.leftoverPaused && rec.tailsAtEnd")

    def test_rotation_records_when_the_chief_never_quiets_down_first(self):
        # 第 37 轮只读审查：轮转前等 Chief 空下来的返回值原来没人接（基线就有）——超时了也不记
        self.has("if ((await waitQuiet(chief, 120000, '轮转前等 Chief')) < 0) fail('轮转：轮转前 Chief 120 秒内没有空下来')")
        self.assertNotIn("  await waitQuiet(chief, 120000, '轮转前等 Chief')\n", self.text, "轮转前等 Chief 的结果还是没人接")

    def test_units_take_their_baseline_only_after_both_tails_are_loaded(self):
        self.assertEqual(self.text.count("await waitTails(state, [chief, worker.id], 30000)"), 2)
        self.has("await waitTurn(state, worker.id, w0, 150000)")
        # 先等会话尾、再记起点（K-067 在单元里的那一处；第 36 轮只读审查的 S15：顺序对调了，只数出现次数的测试照旧绿）
        unit_body = self.text[self.text.index("async function unit("):self.text.index("async function main(")]
        self.assertLess(unit_body.index("await waitTails(state, [chief, worker.id], 30000)"), unit_body.index("const w0 = lastTurn(v0, worker.id), c0 = lastTurn(v0, chief)"))
        self.assertLess(unit_body.index("const w0 = lastTurn(v0, worker.id)"), unit_body.index("const text = 'Task ' + i + ' of ' "), "起点要在发话之前记")


if __name__ == "__main__":
    unittest.main()
