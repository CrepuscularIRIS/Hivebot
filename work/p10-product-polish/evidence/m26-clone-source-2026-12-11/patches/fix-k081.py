#!/usr/bin/env python3
"""K-081 的实现：fresh_boot_evidence.py 加 --work-status，fresh-boot.sh 加 A4.1 的等待，crash-probe.mjs 的 newpart-idle 超时带最后一次返回。
用法：python3 fix-k081.py <检出>"""
import io, sys
R = sys.argv[1]


def patch(path, old, new):
    p = R + "/" + path
    s = io.open(p, encoding="utf-8").read()
    assert s.count(old) == 1, (path, s.count(old), old[:60])
    io.open(p, "w", encoding="utf-8").write(s.replace(old, new))


# ---- fresh_boot_evidence.py
patch("scripts/fresh_boot_evidence.py", "import re\nimport sys\n", "import re\nimport sqlite3\nimport sys\n")
patch("scripts/fresh_boot_evidence.py", "def main(argv=None):\n", '''WORK_FINISHED = ("done", "failed", "stopped")


def work_status(fresh, ref):
    """K-081：读 DS-Bot 的协调库，看某一件委派（work_ref，worker 接的第一件是 W1）现在是什么状态。
    返回 (状态, None)；读不到时返回 (None, 原因)。只读打开（mode=ro）：引擎正开着这个库。"""
    db = os.path.join(fresh, ".ds-bot", "bot", "coordination.sqlite")
    if not os.path.isfile(db):
        return None, "no-coordination-db（{} 不存在）".format(db)
    con = sqlite3.connect("file:{}?mode=ro".format(db), uri=True, timeout=5)
    try:
        rows = con.execute("select status from works where work_ref = ?", (ref,)).fetchall()
    except sqlite3.Error as e:
        return None, "coordination-db-error（{}）".format(str(e).strip())
    finally:
        con.close()
    if not rows:
        return None, "no-such-work（协调库里没有 {} 这件委派）".format(ref)
    return rows[0][0], None


def main(argv=None):
''')
patch("scripts/fresh_boot_evidence.py", '''        print("requests={}".format(view["requests"]))
        return 0 if view["requests"] > need else 3
''', '''        print("requests={}".format(view["requests"]))
        return 0 if view["requests"] > need else 3
    if argv[:1] == ["--work-status"]:
        # K-081（fresh-boot.sh 的 A4.1，轮询用）：worker 接的第一件委派做完没有。
        # 退出码：0 做完了（done / failed / stopped）；3 还没有；4 读不到（库不在、没有这件委派）。
        ref = argv[1] if len(argv) > 1 else "W1"
        status, why = work_status(fresh, ref)
        print("{}={}".format(ref, status) if status is not None else "work-status=unknown reason={}".format(why))
        if status is None:
            return 4
        return 0 if status in WORK_FINISHED else 3
''')

# ---- fresh-boot.sh
patch("scripts/fresh-boot.sh", '''probe() { DSBOT_TRIAL="$TRIAL" DSBOT_STATE="$TRIAL/sa-state-fresh" python3 "$REPO/scripts/fresh_boot_evidence.py" "$@" 2>&1; }
kill_own # 先停引擎：会话文件和插件库都落盘后再读
''', '''probe() { DSBOT_TRIAL="$TRIAL" DSBOT_STATE="$TRIAL/sa-state-fresh" python3 "$REPO/scripts/fresh_boot_evidence.py" "$@" 2>&1; }
# A4.1（第 38 轮，K-081）：停引擎之前，等 worker 接的第一件委派（W1）做完。以前标记文件一出现就停，worker 的那一轮被切断：
# 它要是先用 ask_user 提了一个没人回答的问题（问候那一轮就会这么问「从哪儿开始」），这件委派之后一直停在 waiting，下一次启动
# 也不续跑，后面第 5 步 Chief 的 New part 被拒（第 4 遍入库的验收清单，b9abbf4e）。最多等 120 秒；等不到只打注意——这一步判的是启动。
ok=3
for i in $(seq 1 40); do
  OUT=$(probe --work-status W1); ok=$?
  [ "$ok" -ne 3 ] && break
  sleep 3
done
case "$ok" in
  0) echo "A4.1 OK: $OUT（等到 worker 把 W1 做完才停引擎）";;
  *) echo "注意（A4.1）：$OUT——停引擎的时候 worker 接的第一件委派还没有做完；它要是留着没回答的提问，后面第 5 步 Chief 的 New part 会被拒（K-081）";;
esac
kill_own # 先停引擎：会话文件和插件库都落盘后再读
''')

# ---- crash-probe.mjs
P = "work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-probe.mjs"
patch(P, "  } else if (cmd === 'newpart-idle') {\n", "  } else if (cmd === 'newpart-idle') {\n    // <newpart-idle>\n")
patch(P, """    const v = await poll('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"new-part", payload:{botId:' + JSON.stringify(a1) + ', manual:true}})}); const t = await r.text(); return t.includes("\\"ok\\":true") ? t.slice(0, 160) : null })()', a2 || 60000)
    out = v ?? 'timeout'; if (!v) process.exitCode = 4
""", """    // 自己轮询，不用上面的 poll：超时的时候要带上最后一次 new-part 的返回（以前只打 timeout——第 38 轮第 4 遍清单第 5 步不过，
    // 从输出里看不出是被什么拦下的；其实是一件没做完的委派和一个没回答的提问，K-081）。每 NEWPART_POLL_MS 试一次。
    const end = Date.now() + Number(a2 || 60000)
    let last = '', v = null
    for (;;) {
      try {
        last = await evaluate('(async () => { const r = await fetch("/api/bot", {method:"POST", headers:{"content-type":"application/json"}, body: JSON.stringify({endpoint:"new-part", payload:{botId:' + JSON.stringify(a1) + ', manual:true}})}); return (await r.text()).slice(0, 200) })()')
        lastPollErr = ''
      } catch (e) { lastPollErr = String(e && e.message ? e.message : e).slice(0, 120) }
      if (last.includes('"ok":true')) { v = last.slice(0, 160); break }
      if (Date.now() >= end) break
      await new Promise(r => setTimeout(r, NEWPART_POLL_MS))
    }
    out = v ?? 'timeout' + (last ? '（最后一次 new-part 的返回：' + last + '）' : '') + (lastPollErr ? '（最后一次页面求值出错：' + lastPollErr + '）' : '')
    if (!v) process.exitCode = 4
    // </newpart-idle>
""")
patch(P, "let lastPollErr = ''\n", "let lastPollErr = ''\nconst NEWPART_POLL_MS = 3000\n")
patch(P, "//   newpart-idle <bot id> [毫秒]  每 3 秒试一次 new-part，直到成功；输出结果或 timeout\n",
      "//   newpart-idle <bot id> [毫秒]  每 3 秒试一次 new-part，直到成功；输出结果，或 timeout 加最后一次 new-part 的返回\n")
print("ok")
