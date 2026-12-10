#!/usr/bin/env python3
'''变异脚本（重做版）：A44 的锚点跟着原文改，加 A54 到 A62。A39、A40 的锚点已经改过。'''
from pathlib import Path
import ast
S8 = 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY'
p = Path('/tmp/r34-run/mutate-r34.py'); s = p.read_text(encoding='utf-8')
assert 'A54 ' not in s, '已经加过了'
old44 = "sub1(s, '" + S8 + "   # 粘完回车；key 不进 shell 历史" + chr(92) + "nscripts/model-check.sh', "
assert s.count(old44) == 1, s.count(old44)
s = s.replace(old44, "sub1(s, '" + S8 + "; scripts/model-check.sh   # 整行粘进来、回车；光标停住（不回显）后再粘 key、回车：key 不进 shell 历史', ")
tail = " ('A53 教程删掉 Everyone', T, lambda s: sub1(s, '（列表里还有一项 **Everyone**，这一步不用点）', ''), '建成员'),\n]"
assert s.count(tail) == 1, s.count(tail)
Q = chr(96) * 3; NL = chr(92) + 'n'
rows = [
 ("A54 教程「走完上面这四步」改回「走完下面的第 5b 步」", "T", "sub1(s, '走完上面这四步，那里多半还是 0 条', '走完下面的第 5b 步，那里多半还是 0 条')", "只读审查 R1"),
 ("A55 教程第四次记录删掉「直接运行 AppImage 没走成」", "T", "sub1(s, '唯一没走成的一步是一键块 ① 直接运行 AppImage', '每一步都走成了')", "只读审查 R4a"),
 ("A56 ACCEPTANCE「只走过两次」改回「一次」", "'docs/product/ACCEPTANCE.md'", "sub1(s, '作者之外只走过两次', '作者之外只走过一次')", "只读审查 R4b"),
 ("A57 PLAN「只走过两次」改回「一次」", "'work/p10-product-polish/PLAN.md'", "sub1(s, '现在只有子代理走过两次', '现在只有子代理走过一次')", "只读审查 R4b"),
 ("A58 根 README ① 那行写回有歧义的「解包后再跑」", "'README.md'", "sub1(s, '照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）', '照教程排障表第一行解包后再跑')", "只读审查 N3"),
 ("A59 发布树 README ① 那行写回有歧义的「解包后再跑」", "'docs-public/README.md'", "sub1(s, '照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）', '照教程排障表第一行解包后再跑')", "只读审查 N3"),
 ("A60 方法 B 的代码块并回两行", "T", "sub1(s, chr(96) * 3 + 'bash" + NL + S8 + NL + "' + chr(96) * 3, chr(96) * 3 + 'sh" + NL + S8 + "   # 粘贴 key 后回车" + NL + '"$APPIMAGE"' + NL + "' + chr(96) * 3)", "只读审查 R2"),
 ("A61 教程第四次记录删掉「从开始做算」", "T", "m_line(s, '2026-12-10（第四次', '从开始做算（clone 和下载都在内）：装好', '装好')", "计时起点"),
 ("A62 教程删掉「（插件只监听 Chief 自己的对话）」", "T", "sub1(s, '（插件只监听 Chief 自己的对话）', '')", "记账 0 条的依据"),
]
lines = [" ('%s', %s, lambda s: %s, '%s'),\n" % r for r in rows]
s = s.replace(tail, tail[:-1] + ''.join(lines) + ']')
ast.parse(s); p.write_text(s, encoding='utf-8'); print('mutate-r34.py：加了', len(rows), '项')
