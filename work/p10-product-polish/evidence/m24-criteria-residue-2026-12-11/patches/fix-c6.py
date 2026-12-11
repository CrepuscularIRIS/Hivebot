#!/usr/bin/env python3
"""第 37 轮第二批实现的第二版：开、关设置窗三条等待的匹配，改成「文字的第一行（或者 aria-label）就是这个名字」。
真界面上读到的（2026-12-11，nav-dump.txt）：左栏 Team 那一项 innerText 是「Team」加换行加角标「2」，
上一版要求整个文字就是 Team，等了 15 秒也没等到（R1、R3 照常判、照常过，但每遍多等 30 秒、多打两行「注意」）。
用法：python3 fix-c6.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
t = p.read_text(encoding="utf-8")
OLD = r'''(e.innerText || e.getAttribute(\"aria-label\") || '').trim() === '''
NEW = r'''((e.innerText || e.getAttribute(\"aria-label\") || '').trim().split('\n')[0]).trim() === '''
n = t.count(OLD)
assert n == 3, n
t = t.replace(OLD, NEW)
old_c = "  # 设置窗的左栏画出来（Team 那一项在）才算打开\n"
assert t.count(old_c) == 1
t = t.replace(old_c, "  # 设置窗的左栏画出来（Team 那一项在；它的文字是「Team」加换行加角标，只比第一行）才算打开\n")
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
