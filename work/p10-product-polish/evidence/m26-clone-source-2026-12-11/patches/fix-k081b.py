#!/usr/bin/env python3
"""K-081：crash-probe.mjs 的 newpart-idle 改成自己轮询、超时带最后一次返回（接 fix-k081.py 没打上的那两处；按整行替换）。用法：python3 fix-k081b.py <检出>"""
import io, sys
p = sys.argv[1] + "/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-probe.mjs"
L = io.open(p, encoding="utf-8").read().split("\n")
a = [i for i, l in enumerate(L) if l.startswith("    const v = await poll(") and "new-part" in l]
b = [i for i, l in enumerate(L) if l == "    out = v ?? 'timeout'; if (!v) process.exitCode = 4"]
c = [i for i, l in enumerate(L) if l == "    // </newpart-idle>"]
assert len(a) == 1 and len(b) == 1 and b[0] == a[0] + 1 and not c, (a, b, c)
assert L[a[0] - 1] == "    // <newpart-idle>"
NEW = r"""    // 自己轮询，不用上面的 poll：超时的时候要带上最后一次 new-part 的返回（以前只打 timeout——第 38 轮第 4 遍清单第 5 步不过，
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
    // </newpart-idle>""".split("\n")
L[a[0]:b[0] + 1] = NEW
s = "\n".join(L)
old = "let lastPollErr = ''\n"
assert s.count(old) == 1
s = s.replace(old, old + "const NEWPART_POLL_MS = 3000\n")
old = "//   newpart-idle <bot id> [毫秒]  每 3 秒试一次 new-part，直到成功；输出结果或 timeout\n"
assert s.count(old) == 1
s = s.replace(old, "//   newpart-idle <bot id> [毫秒]  每 3 秒试一次 new-part，直到成功；输出结果，或 timeout 加最后一次 new-part 的返回\n")
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
