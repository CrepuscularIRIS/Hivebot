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
        self.has("await waitQuiet(chief, 120000, '暖场前')")
        self.has("const before = { replyAt: replyAt(b0, chief), preview: String(b0.preview || '') }")
        self.has("await waitReplied(state, chief, before, 180000)")
        self.has("!warmed.replied")
        self.assertTrue("h0 = lastTurn(" not in self.text, "暖场还在用轮次号当起点")

    def test_units_take_their_baseline_only_after_both_tails_are_loaded(self):
        self.assertEqual(self.text.count("await waitTails(state, [chief, worker.id], 30000)"), 2)
        self.has("await waitTurn(state, worker.id, w0, 150000)")


if __name__ == "__main__":
    unittest.main()
