#!/usr/bin/env python3
"""K-082：gui-footprint-check.sh 的 goto_team 改成按「第一行正好是 Team」找左栏那一项的坐标再点，没切过去就再点（最多三次）。
用法：python3 fix-k082.py <分支工作树>"""
import sys
from pathlib import Path
p = Path(sys.argv[1]).resolve() / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
s = p.read_text(encoding="utf-8")
a = s.index("# 打开设置窗的 Team 页，并等到页面标题真的是 Team")
b = s.index("\n}\n", a) + 3
NEW = r'''# 打开设置窗的 Team 页，并等到页面标题真的是 Team。
#   （第 38 轮第六遍，K-082）以前用探针的「按文字点」：它先比整段文字，比不上再退到「包含」。左栏那一项的文字是「Team」加换行加角标，
#   整段比不上，于是退到「包含」；那一遍 Chief 给成员 Bot 起的名字是 TeamTools，侧栏里它的会话行先被命中，点过去开的是聊天页。
#   成员叫 TEAM_TOOLS、Worker、Ops 的那几遍，「包含」命中的才是左栏那一项，所以一直没露出来。
#   现在按「第一行正好是 Team」找左栏那一项的坐标再点（和 open_settings 认设置窗开没开是同一个比法）；点了页面没切过去就再点，最多三次。
goto_team() {
  local i _ XY T
  for i in 1 2 3; do
    XY="$($P eval '(() => { const b = [...document.querySelectorAll("button")].find(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\n")[0]).trim() === "Team"); if (!b) return ""; const r = b.getBoundingClientRect(); return Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2) })()' 2>/dev/null)"
    [ -n "$XY" ] && $P xy $XY >/dev/null 2>&1
    for _ in $(seq 1 10); do T="$($P eval '(() => { const h = [...document.querySelectorAll("h1,h2,h3,[class*=title]")].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || "").trim()); return h.some(t => t === "Team") ? "team" : "no" })()' 2>/dev/null)"; [ "$T" = team ] && return 0; sleep 0.5; done
  done
  return 1
}
'''
s = s[:a] + NEW + s[b:]
p.write_text(s, encoding="utf-8")
print("ok")
