#!/usr/bin/env python3
"""第 37 轮文档补丁 e：演示 3 遍在最后的提交（61844b06）上又跑了一遍，补进三处。
用法：python3 docs-r37e.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
BT = chr(96)
DEMO = ("K-074 改了走查脚本的收尾（演示的主路径那一段用它），所以最后的提交 `61844b06` 上又跑了 3 遍（03:44:30–03:52:52，作者）：全过，"
        "199.8、157.0、128.1 秒（主路径 111.7、84.8、61.1 秒），从开始到结束 499.1 秒").replace("`", BT)
edits = {
    "docs-public/RELEASE-NOTES.md": ("演示 3 遍全过（156.9、151.1、176.6 秒，从开始到结束 498.9 秒）。",
                                     "演示 3 遍全过（156.9、151.1、176.6 秒，从开始到结束 498.9 秒）。" + DEMO + "。"),
    "docs/product/ACCEPTANCE.md": ("主路径 57.82、81.40、92.94 秒，从开始到结束 498.9 秒；`m24-criteria-residue-2026-12-11/`）。",
                                   "主路径 57.82、81.40、92.94 秒，从开始到结束 498.9 秒；`m24-criteria-residue-2026-12-11/`）。" + DEMO + "；同一证据目录的 `rerun3/`。"),
    "work/LOG.md": ("演示 3 遍全过（01:32–01:40；156.9、151.1、176.6 秒，从开始到结束 498.9 秒）。",
                    "演示 3 遍全过（01:32–01:40；156.9、151.1、176.6 秒，从开始到结束 498.9 秒）。" + DEMO + "（`m24/rerun3/`）。"),
}
for rel, (old, new) in edits.items():
    p = REPO / rel; t = p.read_text(encoding="utf-8")
    old = old.replace("`", BT); new = new.replace("`", BT)
    assert t.count(old) == 1, (rel, t.count(old))
    t = t.replace(old, new)
    if WRITE:
        p.write_text(t, encoding="utf-8")
    print(rel, "ok")
