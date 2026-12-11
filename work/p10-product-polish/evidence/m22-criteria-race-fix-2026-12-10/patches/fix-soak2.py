"""修我自己在第一版里写错的「会话尾加载出来没有」：空会话（轮转之后 Chief 的新会话）没有轮次号，一直是「没加载」，
第 36 轮第一次重跑轮转之后 13 个单元全被挡住。改成看 lastAt（加载出来之后一定有，空会话是 0）。"""
import sys
from pathlib import Path
d = Path(sys.argv[1])
def fix(name, pairs):
    p = d / name
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:60])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
    print("ok", name, len(pairs))
fix("work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-wait.mjs", [
    ("// 它现在到第几轮。会话尾没加载出来时是 undefined（和任何数比大小都是 false），不是 0\n"
     "export const turnOf = (v, id) => { const n = botOf(v, id).latestTurn; return Number.isFinite(n) ? n : undefined }\n",
     "// 它的会话尾加载出来没有。DS-Bot 的 bot 条目上带着会话尾（channel.js 的 …botTailOf(bot.id)）：没加载出来时 lastAt、preview 整个不在；\n"
     "// 加载出来之后 lastAt 一定有（空的会话是 0），preview 是 '' 或者最后一条的预览；latestTurn、lastBotAt 要有过才会有。\n"
     "// 不能拿轮次号当标志：轮转之后 Chief 的新会话是空的，一直没有轮次号（第 36 轮第一次重跑，轮转之后 13 个单元全被这一条挡住）。\n"
     "export const tailReady = (v, id) => botOf(v, id).lastAt !== undefined\n"
     "// 它现在到第几轮。会话尾没加载出来时是 undefined（和任何数比大小都是 false）；加载出来的空会话是 0\n"
     "export const turnOf = (v, id) => { if (!tailReady(v, id)) return undefined; const n = botOf(v, id).latestTurn; return Number.isFinite(n) ? n : 0 }\n"),
    ("export const tailReady = (v, id) => { const b = botOf(v, id); return b.latestTurn !== undefined && b.preview !== undefined }\n", ""),
])
fix("scripts/tests/soak_wait_test.py", [
    ("def state(turn=7, reply_at=1000, preview=DONE, activity=\"idle\", with_preview=True):\n"
     "    \"\"\"一次 state() 的读数里和一个 Bot 有关的部分。没有值的字段就不写（和 DS-Bot 会话尾没加载完时一样）。\"\"\"\n"
     "    bot = {\"id\": CHIEF, \"name\": \"Chief\"}\n"
     "    if turn is not None:\n"
     "        bot[\"latestTurn\"] = turn\n"
     "    if reply_at is not None:\n"
     "        bot[\"lastBotAt\"] = reply_at\n"
     "    if with_preview:\n"
     "        bot[\"preview\"] = preview\n"
     "    return {\"bots\": [bot], \"activity\": {CHIEF: activity}}\n"
     "\n"
     "\n"
     "UNLOADED = state(turn=None, with_preview=False)\n",
     "def state(turn=7, reply_at=1000, preview=DONE, activity=\"idle\", last_at=5000):\n"
     "    \"\"\"一次 state() 的读数里和一个 Bot 有关的部分（DS-Bot 的 bot 条目 = Bot 自己 + 会话尾）。没有值的字段就不写。\"\"\"\n"
     "    bot = {\"id\": CHIEF, \"name\": \"Chief\"}\n"
     "    if last_at is not None:\n"
     "        bot[\"lastAt\"] = last_at\n"
     "    if turn is not None:\n"
     "        bot[\"latestTurn\"] = turn\n"
     "    if reply_at is not None:\n"
     "        bot[\"lastBotAt\"] = reply_at\n"
     "    if preview is not None:\n"
     "        bot[\"preview\"] = preview\n"
     "    return {\"bots\": [bot], \"activity\": {CHIEF: activity}}\n"
     "\n"
     "\n"
     "# 会话尾还没从记录里加载出来：bot 条目上只有它自己，没有 lastAt、preview、latestTurn、lastBotAt\n"
     "UNLOADED = state(turn=None, reply_at=None, preview=None, last_at=None)\n"
     "# 加载出来的空会话（轮转之后 Chief 的新会话）：lastAt 是 0、preview 是空的，没有轮次号\n"
     "EMPTY = state(turn=None, reply_at=None, preview=\"\", last_at=0)\n"
     "# 轮次号先到、会话尾还没到（DS-Bot 的轮次号另有一份实时的记法，会比会话尾先出现）\n"
     "TURN_ONLY = state(turn=8, reply_at=None, preview=None, last_at=None)\n"),
    ("        self.assertEqual(json.loads(proc.stdout), [None, 6], \"会话尾没加载出来时应该回 undefined，不是 0\")\n",
     "        self.assertEqual(json.loads(proc.stdout), [None, 6], \"会话尾没加载出来时应该回 undefined，不是 0\")\n"
     "        code = code.replace(\" ?? null, \", \" ?? null, turnOf(\" + json.dumps(EMPTY) + \", \" + json.dumps(CHIEF) + \") ?? null, \")\n"
     "        proc = subprocess.run([\"node\", \"--input-type=module\", \"-e\", code], capture_output=True, text=True, timeout=60)\n"
     "        self.assertEqual(json.loads(proc.stdout), [None, 0, 6], \"加载出来的空会话是第 0 轮\")\n"),
    ("    def test_a_tail_that_has_a_turn_number_but_no_preview_is_not_loaded_yet(self):\n"
     "        got = call(\"waitTails\", [[CHIEF]], [state(turn=7, with_preview=False)] * 3 + [state()], 30000)\n"
     "        self.assertEqual(got[\"reads\"], 4, got)\n",
     "    def test_a_turn_number_alone_does_not_mean_the_tail_is_there(self):\n"
     "        got = call(\"waitTails\", [[CHIEF]], [TURN_ONLY] * 3 + [state()], 30000)\n"
     "        self.assertEqual(got[\"reads\"], 4, got)\n"
     "        got = call(\"waitTurn\", [CHIEF, 7], [TURN_ONLY] * 3 + [state(turn=6)] * 2 + [state(turn=8)], 30000)\n"
     "        self.assertEqual(got[\"reads\"], 6, got)\n"
     "\n"
     "    def test_an_empty_session_is_loaded_the_moment_its_tail_is_there(self):\n"
     "        # 第 36 轮第一次重跑：轮转之后 Chief 的新会话是空的，第一版拿轮次号当「加载完」的标志，13 个单元全被挡住\n"
     "        got = call(\"waitTails\", [[CHIEF]], [UNLOADED] * 2 + [EMPTY], 30000)\n"
     "        self.assertGreaterEqual(got[\"out\"], 0, got)\n"
     "        self.assertEqual(got[\"reads\"], 3, got)\n"
     "        got = call(\"waitTurn\", [CHIEF, 0], [EMPTY] * 2 + [state(turn=1)], 30000)\n"
     "        self.assertEqual(got[\"reads\"], 3, got)\n"),
    ("        half = {\"bots\": [loaded, {\"id\": \"worker\", \"name\": \"TEAM_TOOLS\"}], \"activity\": {}}\n"
     "        both = {\"bots\": [loaded, {\"id\": \"worker\", \"name\": \"TEAM_TOOLS\", \"latestTurn\": 0, \"preview\": \"\"}], \"activity\": {}}\n",
     "        half = {\"bots\": [loaded, {\"id\": \"worker\", \"name\": \"TEAM_TOOLS\"}], \"activity\": {}}\n"
     "        both = {\"bots\": [loaded, {\"id\": \"worker\", \"name\": \"TEAM_TOOLS\", \"lastAt\": 0, \"preview\": \"\"}], \"activity\": {}}\n"),
])
