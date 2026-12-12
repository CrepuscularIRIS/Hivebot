#!/usr/bin/env python3
"""第三次复核第 6 条：goto_team 找左栏那一项时取页面顺序里的最后一个同名的钮（设置窗画在侧栏之后；成员 Bot 要是正好叫「Team」，
先被找到的会是侧栏里它的会话行）。用法：python3 fix-k082b.py <分支工作树>"""
import sys
from pathlib import Path
p = Path(sys.argv[1]).resolve() / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
s = p.read_text(encoding="utf-8")
old = '''    XY="$($P eval '(() => { const b = [...document.querySelectorAll("button")].find(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team"); if (!b) return ""; const r = b.getBoundingClientRect(); return Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2) })()' 2>/dev/null)"\n'''
new = '''    # 同名的钮取页面顺序里的最后一个：设置窗画在侧栏之后，成员 Bot 要是正好叫「Team」，先被找到的会是侧栏里它的会话行（第三次复核第 6 条）
    XY="$($P eval '(() => { const all = [...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team"); const b = all[all.length - 1]; if (!b) return ""; const r = b.getBoundingClientRect(); return Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2) })()' 2>/dev/null)"\n'''
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
p.write_text(s, encoding="utf-8")
print("ok")
