"""第 37 轮实现第一段（K-070 的 ①②、K-072 的 ①）：soak.mjs、soak-20.sh。"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
E = "work/p10-product-polish/evidence/"
M3 = E + "m3-soak-20-2026-12-08/scripts/"
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        c = s.count(old); assert c == 1, (rel, c, old[:60]); s = s.replace(old, new)
    print("ok", rel, len(pairs))
    if WRITE: p.write_text(s, encoding="utf-8")
patch(M3 + "soak.mjs", [
    # 暖场前：等不到就不发（K-072 ①）
    ("  await waitQuiet(chief, 120000, '暖场前')\n  const b0 = botOf(await state(), chief)\n",
     "  // 2026-12-10 第 36 轮只读审查：这里的返回值原来没人接——120 秒没空下来照发，Chief 正忙着时这一句会排在一轮之后才被答，暖场会提前判不过（K-072）\n"
     "  if ((await waitQuiet(chief, 120000, '暖场前')) < 0) { fail('暖场：Chief 120 秒内没有空下来'); log('RESULT: FAIL (1)'); process.exit(2) }\n"
     "  const b0 = botOf(await state(), chief)\n"),
    # 中断单元：没等到 worker 开工就不算（K-070 ①）
    ("    rec.busyMs = await waitTurn(state, worker.id, w0, 150000)\n    if (rec.busyMs < 0) log('  单元 ' + i + '：150 秒没等到 worker 开新一轮，照样中断')\n    else await sleep(FAST ? 3000 : 20000) // worker 开工 20 秒后再中断：它的 sleep 40 肯定已经在跑\n"
     "    if (rec.kind === 'graceful-stop') { await stopGracefully('（单元 ' + i + '，worker 开工后 ' + ms(rec.busyMs) + '）'); if (!(await startEngine('正常退出之后'))) throw new Error('ENGINE_DOWN') }\n"
     "    else { await crash('（单元 ' + i + '，worker 开工后 ' + ms(rec.busyMs) + '）'); if (!(await startEngine('崩溃之后'))) throw new Error('ENGINE_DOWN') }\n",
     "    rec.busyMs = await waitTurn(state, worker.id, w0, 150000)\n"
     "    // 没等到 worker 开工就不中断：旧写法「照样中断」只打一行日志，中断可能打在 Chief 还没派活的时候，活没有被打断，这一步就白测了（K-070）\n"
     "    if (rec.busyMs < 0) { fail('单元 ' + i + '：150 秒内 worker 没有开新一轮，没有中断'); return }\n"
     "    await sleep(FAST ? 3000 : 20000) // worker 开工 20 秒后再中断：它的 sleep 40 肯定已经在跑\n"
     "    // 正常退出、崩溃这两步没做成（找不到引擎子进程、launcher 没退）就是这一步没测到，不能接着当它重启过了（K-070）\n"
     "    const stopped = rec.kind === 'graceful-stop' ? await stopGracefully('（单元 ' + i + '，worker 开工后 ' + ms(rec.busyMs) + '）') : await crash('（单元 ' + i + '，worker 开工后 ' + ms(rec.busyMs) + '）')\n"
     "    if (!stopped) { fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）'); return }\n"
     "    if (!(await startEngine('正常退出之后'))) throw new Error('ENGINE_DOWN')\n"),
    # 收尾：会话尾没加载出来只记一条（K-072 ①）
    ("  if ((await waitTails(state, [chief, worker.id], 30000)) < 0) fail('单元 ' + i + '：收尾时会话尾没加载出来')\n",
     "  rec.tailsAtEnd = (await waitTails(state, [chief, worker.id], 30000)) >= 0   // 没等到只让这个单元不过（rec.ok），不再另记一条 FAIL（K-072）\n"),
    ("  rec.ok = rec.fileMs >= 0 && rec.idleMs >= 0 && rec.chiefTurns >= 1 && !rec.errorCard && !rec.leftoverPaused\n",
     "  rec.ok = rec.fileMs >= 0 && rec.idleMs >= 0 && rec.chiefTurns >= 1 && !rec.errorCard && !rec.leftoverPaused && rec.tailsAtEnd\n"),
    ("    + (rec.errorCard ? '；末条像报错卡：' + rec.preview : ''))\n",
     "    + (rec.errorCard ? '；末条像报错卡：' + rec.preview : '')\n"
     "    + (rec.tailsAtEnd === false ? '；收尾时会话尾没加载出来（轮次数不可信）' : ''))\n"),
])
patch(M3 + "soak-20.sh", [
    ("echo \"launcher=$LP alive=$([ -d \"/proc/$LP\" ] && echo yes || echo no) state.lock=$([ -e \"$T/home-fresh/.ds-bot/bot/state.lock\" ] && echo 还在 || echo 已清) engines=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l)（应为 no 已清 0）\"\n",
     "ENGINES=\"$(. \"$REPO/scripts/lib/engine-pids.sh\"; engine_pids)\"   # 数的是引擎本身（host.mjs），不是启动器 engine-host.mjs（K-070）；这份脚本只收自己起的进程，这里只读数\n"
     "echo \"launcher=$LP alive=$([ -d \"/proc/$LP\" ] && echo yes || echo no) state.lock=$([ -e \"$T/home-fresh/.ds-bot/bot/state.lock\" ] && echo 还在 || echo 已清) engines=$(echo $ENGINES | wc -w)（应为 no 已清 0）\"\n"),
])
print("done")
