"""soak.mjs：改用 soak-wait.mjs 里的等待函数；暖场和每个单元都先等会话尾加载出来（K-067）。"""
import sys
from pathlib import Path
p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
n = 0
def rep(old, new, count=1):
    global s, n
    got = s.count(old)
    assert got == count, (got, count, old[:70])
    s = s.replace(old, new)
    n += 1
rep("import path from 'node:path'\n",
    "import path from 'node:path'\n"
    "// 「等」的函数和读会话尾的小函数在 soak-wait.mjs 里（能用假状态序列测：scripts/tests/soak_wait_test.py）\n"
    "import { botOf, lastTurn, replyAt, waitIdle, waitReplied, waitTails, waitTurn } from './soak-wait.mjs'\n")
rep("const botOf = (v, id) => (v.bots || []).find((b) => b.id === id) || {}\n", "")
rep("// turn 号取 bot 条目的 latestTurn（界面数的那个）。exchangeTurns 只列「一问一答」式的轮次，暖场那一句 90 秒都没让它变（2026-12-08 小跑二）。\n"
    "const lastTurn = (v, id) => { const n = Number(botOf(v, id).latestTurn); return Number.isFinite(n) ? n : 0 }\n"
    "const idleNow = (v, id) => { const a = (v.activity || {})[id]; return a === undefined || a === null || a === 'idle' }\n",
    "// botOf、lastTurn、idleNow 在 soak-wait.mjs 里。轮次号取 bot 条目的 latestTurn（界面数的那个）；exchangeTurns 只列「一问一答」式的轮次，\n"
    "// 暖场那一句 90 秒都没让它变（2026-12-08 小跑二）。latestTurn 是 DS-Bot 异步加载的，没加载出来时 lastTurn 回 undefined，不是 0。\n")
rep("async function waitIdle(id, ms, label) {\n"
    "  const t0 = Date.now()\n"
    "  let calm = 0\n"
    "  while (Date.now() - t0 < ms) {\n"
    "    const v = await state()\n"
    "    if (v) { calm = idleNow(v, id) ? calm + 1 : 0; if (calm >= 2) return Date.now() - t0 }\n"
    "    await sleep(1000)\n"
    "  }\n"
    "  log('  等空闲超时：' + label + '（' + Math.round(ms / 1000) + ' 秒）')\n"
    "  return -1\n"
    "}\n",
    "// 等它空下来（连着两次读到空闲）；超时记一行日志。返回等到的毫秒数，超时 -1\n"
    "async function waitQuiet(id, limit, label) {\n"
    "  const got = await waitIdle(state, id, limit)\n"
    "  if (got < 0) log('  等空闲超时：' + label + '（' + Math.round(limit / 1000) + ' 秒）')\n"
    "  return got\n"
    "}\n")
rep("// 等 Chief 接上话并空下来（turn 号前进且连续两次读到空闲）。返回 {ms, preview}；超时 ms=-1\n"
    "async function waitReplied(chief, turn0, ms) {\n"
    "  const t0 = Date.now()\n"
    "  let calm = 0\n"
    "  while (Date.now() - t0 < ms) {\n"
    "    const v = await state()\n"
    "    if (v && lastTurn(v, chief) > turn0) { calm = idleNow(v, chief) ? calm + 1 : 0; if (calm >= 3) return { ms: Date.now() - t0, preview: String(botOf(v, chief).preview || '') } }\n"
    "    await sleep(1000)\n"
    "  }\n"
    "  return { ms: -1, preview: '' }\n"
    "}\n"
    "// 等这个 Bot 真的开新一轮（latestTurn 在 turn 开始时就前进）。只看 activity 不行：上一件活的 work 记录会晚一点才从 running 变成完成，\n"
    "// 那一刻 activity 已经不是空闲——2026-12-08 第二次 20 单元，单元 11 和 16 因此在 Chief 还没派活的时候就「中断」了。\n"
    "async function waitTurn(id, turn0, ms) {\n"
    "  const t0 = Date.now()\n"
    "  while (Date.now() - t0 < ms) {\n"
    "    const v = await state()\n"
    "    if (v && lastTurn(v, id) > turn0) return Date.now() - t0\n"
    "    await sleep(500)\n"
    "  }\n"
    "  return -1\n"
    "}\n", "")
rep("await waitIdle(chief, 120000, '轮转前等 Chief')", "await waitQuiet(chief, 120000, '轮转前等 Chief')")
rep("rec.busyMs = await waitTurn(worker.id, w0, 150000)", "rec.busyMs = await waitTurn(state, worker.id, w0, 150000)")
rep("rec.idleMs = rec.fileMs < 0 ? -1 : await waitIdle(chief, 180000, '单元 ' + i + ' 等 Chief')",
    "rec.idleMs = rec.fileMs < 0 ? -1 : await waitQuiet(chief, 180000, '单元 ' + i + ' 等 Chief')")
rep("  units.push(rec)\n"
    "  const v0 = await state()\n",
    "  units.push(rec)\n"
    "  // 会话尾要先加载出来：刚重启完那几秒 latestTurn 还没有值，这时记下起点，「开工了」「过了几轮」都会数错\n"
    "  if ((await waitTails(state, [chief, worker.id], 30000)) < 0) { fail('单元 ' + i + '：30 秒内 Chief 或 worker 的会话尾没加载出来'); return }\n"
    "  const v0 = await state()\n")
rep("  const v1 = await state()\n"
    "  rec.chiefTurns = v1 ? lastTurn(v1, chief) - c0 : -1\n",
    "  if ((await waitTails(state, [chief, worker.id], 30000)) < 0) fail('单元 ' + i + '：收尾时会话尾没加载出来')\n"
    "  const v1 = await state()\n"
    "  rec.chiefTurns = v1 ? lastTurn(v1, chief) - c0 : -1\n")
rep("  // 暖场：先确认 Chief 真能回话。没有 key 时它每一轮都立刻出错，不先验会白等几分钟。\n"
    "  await waitIdle(chief, 60000, '暖场前')\n"
    "  const h0 = lastTurn(await state(), chief)\n",
    "  // 暖场：先确认 Chief 真能回话。没有 key 时它每一轮都立刻出错，不先验会白等几分钟。\n"
    "  // 会话尾要先加载出来（引擎刚起来那几秒 bot 条目上还没有 latestTurn、preview、lastBotAt）：2026-12-10 第 35 轮第二次重跑，\n"
    "  // 就是在它加载完之前记了起点，加载完一看「轮次号变大了、Chief 空着」，30 秒后拿着上一句的末条判了不过（K-067）。\n"
    "  if ((await waitTails(state, [chief], 30000)) < 0) { fail('暖场：30 秒内 Chief 的会话尾没加载出来（latestTurn 和 preview 一直没有值）'); log('RESULT: FAIL (1)'); process.exit(2) }\n"
    "  await waitQuiet(chief, 120000, '暖场前')\n"
    "  const b0 = botOf(await state(), chief)\n"
    "  const before = { replyAt: replyAt(b0, chief), preview: String(b0.preview || '') }\n")
rep("  const warmed = await waitReplied(chief, h0, 90000)\n"
    "  if (warmed.ms < 0 || !/PONG/i.test(warmed.preview)) {\n"
    "    fail('暖场：Chief 90 秒内没有回 PONG（末条：'",
    "  const warmed = await waitReplied(state, chief, before, 180000)\n"
    "  if (warmed.ms < 0 || !warmed.replied || !/PONG/i.test(warmed.preview)) {\n"
    "    fail('暖场：Chief 180 秒内没有回 PONG（末条：'")
rep("  log('暖场：Chief ' + ms(warmed.ms) + ' 回了 PONG')\n",
    "  log('暖场：Chief ' + ms(warmed.ms) + ' 回了 PONG'\n"
    "    + (warmed.ms > 30000 ? '（慢。等它空下来用的是 ' + Math.round((Date.now() - T0) / 1000) + ' 秒里的；负载高或网关慢时见过更慢的）' : ''))\n")
p.write_text(s, encoding="utf-8")
print("replacements:", n)
