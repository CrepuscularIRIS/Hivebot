"""更正：m22 的 README 说了「六张截图」，其实一张也没收进来（归档脚本列了没拷，原件在核对时被我删了）。"""
import re, sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:40])
        s = s.replace(old, new)
    print("ok", rel, len(pairs))
    if WRITE: p.write_text(s, encoding="utf-8")
BT = chr(96)
ROW = ("| H-159 | 第 36 轮 | 误操作 | m22 的 README 原稿（" + BT + "8d27a4ac" + BT + "）写着重跑的输出里有「六张截图」，实际上一张也没收进来：归档脚本里列了这六张、却没有拷；"
       "入库之后逐字节核对，截图那五行都报了「不同」，我当成路径打错；随后的复查又显示 5 张不同，我还是在同一个脚本里把原件（/tmp/bot-r36-demo）删了。截图找不回来 | "
       "定义了清单却没用上，脚本跑完只看了「拷了 29 个」的数字；核对脚本的函数在报「不同」之后返回的是 0，回退的那一句没有触发；看结果的脚本和删除写在同一段里，没有先停一下 | "
       "read_image 打开入库的截图报「not found」 | 这一版重跑没有截图可看（文字输出都在，逐字节核对过）；上一版（第 35 轮）演示的截图在 m21 里 | "
       "归档脚本跑完对着清单数一遍；核对和删除分开两步，核对有「不同」就不删；m22 的 " + BT + "patches/archive.py" + BT + " 是当时跑的那一份 |")
patch("work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/README.md", [
    ("、每一遍的主路径输出、步骤记录、六张截图 |", "、每一遍的主路径输出、步骤记录。**这里原稿写了「六张截图」，其实一张也没收进来**（见「出过的错」） |"),
    ("- 这一轮没有在真机上抓到第 35 轮那两遍的读数；量到的只是负载 6 时的 0.24 秒。\n",
     "- 这一轮没有在真机上抓到第 35 轮那两遍的读数；量到的只是负载 6 时的 0.24 秒。\n"
     "- **截图丢了**：" + BT + "patches/archive.py" + BT + " 里列了演示的六张截图却没拷（脚本只遍历了另一张清单），README 原稿照着计划写了「六张截图」。入库后逐字节核对，"
     "这五行都报「不同」，我当成路径打错没细看；复查又显示 5 张不同，还是在同一个脚本里把原件删了。找不回来。文字输出都在（29 个文件逐字节核对过）。\n"),
])
patch("work/LOG.md", [
    ("**数。** 全量 356 passed（最后一遍，见 m22 的 `pytest-final.txt`）",
     "**自查出来的一处（22:20）。** m22 的 README 原稿写「六张截图」，归档脚本里列了却没拷；逐字节核对时这五行都报「不同」，我当成路径打错；"
     "复查又显示 5 张不同，还是在同一个脚本里把原件删了——截图丢了，找不回来（文字输出 29 个文件都在）。记成 H-159；更正提交去掉那一句、写明经过。\n\n"
     "**数。** 全量 356 passed（最后一遍，见 m22 的 `pytest-final.txt`）"),
])
patch("docs/product/AI-HALLUCINATION-LOG.md", [
    ("第 35 轮六条，第 36 轮四条；", "第 35 轮六条，第 36 轮五条；"),
    ("| 误操作 | 对真实数据或公开仓库做了不该做的事 | 5 |", "| 误操作 | 对真实数据或公开仓库做了不该做的事 | 6 |"),
])
p = R / "docs/product/AI-HALLUCINATION-LOG.md"; s = p.read_text(encoding="utf-8")
lines = s.split("\n"); idx = [i for i, l in enumerate(lines) if l.startswith("| H-158 |")]
assert len(idx) == 1 and not any(l.startswith("| H-159 |") for l in lines)
lines[idx[0] + 1:idx[0] + 1] = [ROW]
if WRITE: p.write_text("\n".join(lines), encoding="utf-8")
patch("docs-public/RELEASE-NOTES.md", [
    ("AI 幻觉日志这一轮新增四条（H-155 到 H-158，共 158 条）：",
     "AI 幻觉日志这一轮新增五条（H-155 到 H-159，共 159 条）：修后重跑的六张演示截图被我弄丢了（归档脚本没拷，核对时又把原件删了；文字输出都在）；"),
])
