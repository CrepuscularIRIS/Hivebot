"""K-068：建群后等窗口标题切到新群（mp-hands.mjs newgroup）；走查脚本不把空群名当成群名；会话证据脚本不认「不是群标题」的名字。"""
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

fix("mp-hands.mjs", [
    ("//   newgroup <成员1> <成员2> [毫秒=30000] New… → Create group chat → 选成员 → Create group chat（输入框留空）\n",
     "//   newgroup <成员1> <成员2> [毫秒=30000] New… → Create group chat → 选成员 → Create group chat（输入框留空）\n"
     "//                                         回 {ok, title, titleMs, titleSeen, row, …}；title 要等到窗口标题就是新群才有，等不到是空的\n"),
    ("const sleep = (ms) => new Promise((r) => setTimeout(r, ms))\n",
     "const sleep = (ms) => new Promise((r) => setTimeout(r, ms))\n"
     "// 建群后等窗口标题切到新群的那一小段在 mp-title.mjs 里（能用假的标题序列测：scripts/tests/mp_group_title_test.py）\n"
     "import { settleTitle } from './mp-title.mjs'\n"),
    ("    o.title = await ev('document.title')\n"
     "    o.row = await ev('JSON.stringify(window.__mp.rows().find((r) => r.text.indexOf(\"You, \") === 0))')\n"
     "    o.ok = true\n",
     "    o.row = await ev('JSON.stringify(window.__mp.rows().find((r) => r.text.indexOf(\"You, \") === 0))')\n"
     "    // 行一出来就读标题，读到的是上一个会话的（窗口切得慢时）——2026-12-10 第 35 轮第二次重跑，3 遍里 2 遍读成了成员自己的名字，\n"
     "    // 会话证据脚本跟着认错了群（K-068）。现在等到标题就是新群为止；等不到 title 留空、titleSeen 记读到的。\n"
     "    const st = await settleTitle(() => ev('document.title'), [a1, a2], Math.max(0, ms - (Date.now() - t0)))\n"
     "    o.title = st.title\n"
     "    o.titleMs = st.titleMs\n"
     "    if (!st.title) { o.titleSeen = st.seen; o.why = 'window title is not the new group' }\n"
     "    o.ok = true\n"),
])
fix("main-path-walk.sh", [
    ("  GROUP=\"$(printf '%s' \"$R\" | jget 'v.get(\"title\")' | sed 's/ — DS Bot$//')\"\n"
     "  ok \"建好了：群「$GROUP」；这一步 $(since \"$T3\") 秒\"\n",
     "  # 群名取窗口标题（mp-hands 等到标题就是新群为止，K-068）。等不到时 title 是空的：记一条不过，群名交给会话证据脚本自己认\n"
     "  GROUP=\"$(printf '%s' \"$R\" | jget 'v.get(\"title\") or \"\"')\"\n"
     "  if [ -n \"$GROUP\" ]; then ok \"建好了：群「$GROUP」；这一步 $(since \"$T3\") 秒\"\n"
     "  else bad \"建群后窗口标题没有切到新群（等到最后读到的是「$(printf '%s' \"$R\" | jget 'v.get(\"titleSeen\") or \"\"')」）；群名交给会话证据脚本自己认\"; fi\n"),
])
fix("mp_evidence.py", [
    ("        if not group:\n",
     "        # 给的群名不是群窗口标题的样子（不以「You, 」开头）就不是群名：2026-12-10 第 35 轮第二次重跑，走查脚本建群后读到的是\n"
     "        # 上一个会话的标题「Recorder-A」，跟着它认群，整遍判不过（K-068）。这种照「没给群名」处理，自己认。\n"
     "        if not group or not group.startswith(\"You, \"):\n"),
])
