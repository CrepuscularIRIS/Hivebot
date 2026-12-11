#!/usr/bin/env python3
"""第 37 轮第二批测试的修订：开设置窗的写法定下来之后（先等菜单里的 Settings、再点、再等左栏），静态断言照着改。还没实现，仍然红。
用法：python3 fix-t6b.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
OLD = '''        body = text[text.index("open_settings() {"):text.index("goto_team() {")]
        self.assertIn("for i in $(seq 1 30); do $P click button 'Settings' >/dev/null 2>&1 && break; sleep 0.5; done", body, "点 Settings 要点到为止")
        self.assertIn("page_wait_eval 15", body, "设置窗的左栏画出来才算打开")
        self.assertIn("'Team'", body, "等的是左栏的 Team 那一项")
        close = text[text.index("close_settings() {"):text.index("# 打开设置窗的 Team 页")]
        self.assertIn("page_wait_eval 15", close, "关设置窗要等到它真的关了")
        self.assertNotIn("sleep 1; }", close, "关设置窗不再靠固定秒数")
'''
NEW = '''        body = text[text.index("open_settings() {"):text.index("# 关：")]
        self.assertNotIn("sleep ", body, "开设置窗不再靠固定秒数")
        self.assertIn("for i in $(seq 1 8); do", body, "左下角的菜单没出来就再点一次，有上限")
        self.assertIn('page_wait_eval 3 "(() => ', body, "先等菜单里的 Settings 出现再点")
        self.assertIn('querySelectorAll("button")].some(e => e.getClientRects().length > 0 && (e.innerText || e.getAttribute("aria-label") || "").trim() === "Settings") ? "menu" : "")()"', body, "等的是菜单里的 Settings 那一项（文字或者 aria-label）")
        self.assertIn("$P click button 'Settings' >/dev/null 2>&1", body)
        self.assertIn('page_wait_eval 15 "(() => ', body, "点了之后要等设置窗的左栏")
        self.assertIn('trim() === "Team") ? "yes" : "")()"', body, "设置窗的左栏画出来才算打开")
        close = text[text.index("close_settings() {"):text.index("# 打开设置窗的 Team 页")]
        self.assertIn('trim() === "Close settings") ? "" : "closed")()"', close, "关设置窗要等到那个钮不见了")
        self.assertIn("page_wait_eval 15", close)
        self.assertNotIn("sleep ", close, "关设置窗不再靠固定秒数")
'''
assert t.count(OLD) == 1, t.count(OLD)
t = t.replace(OLD, NEW)
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
