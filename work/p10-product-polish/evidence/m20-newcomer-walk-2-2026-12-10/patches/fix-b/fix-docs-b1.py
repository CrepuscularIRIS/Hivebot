#!/usr/bin/env python3
'''第 34 轮返修（只读审查 R1–R4、N1–N12）。¤ 代表反引号。用法：fix-docs-b.py [--write] MK MS'''
import sys
from pathlib import Path
W = '--write' in sys.argv; MK, MS = sys.argv[-2], sys.argv[-1]
R = Path('/tmp/bot-wt/r34'); EV = R / 'work/p10-product-polish/evidence'
E = EV / 'm20-newcomer-walk-2-2026-12-10'
bt = lambda s: s.replace(chr(164), chr(96)).replace('__MK__', MK).replace('__MS__', MS)
def patch(p, pairs):
    s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        o, n = bt(old), bt(new); assert s.count(o) == 1, (p.name, s.count(o), old[:50]); s = s.replace(o, n)
    if W: p.write_text(s, encoding='utf-8')
    print(('wrote ' if W else 'ok    ') + str(p.relative_to(R)) if str(p).startswith(str(R)) else ('wrote ' if W else 'ok    ') + str(p), len(pairs))
FUSE = '这台机器缺 FUSE，排障表第一行指了路，之后用的都是解包目录里的 ¤AppRun¤'
patch(R / 'scripts/dsbot-provision/README.md', [
    ('''2026-12-10（第四次，换另一个「新人」照改过的本页又走了一遍）：装好并验证 14 分 49 秒（含 clone 64 秒、下载 168 秒），主路径拿到结果 26 分 08 秒——其中约 8 分钟是它和操作界面的工具较劲，不是文档的问题。它提的意见也改进了本页。''',
     '''2026-12-10（第四次，换另一个「新人」照改过的本页又走了一遍）：从开始做算（clone 和下载都在内）：装好并验证 14 分 49 秒（含 clone 64 秒、下载 168 秒），主路径拿到结果 26 分 08 秒——其中约 8 分钟是它和操作界面的工具较劲，不是文档的问题。它提的意见也改进了本页。唯一没走成的一步是一键块 ① 直接运行 AppImage（这台机器缺 FUSE），之后照排障表第一行用解包目录里的 ¤AppRun¤ 启动。'''),
    ('''方法 B —— 每次从终端带着变量启动（变量只留在当前这个终端里，关掉终端就没了）：

¤¤¤sh
read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘贴 key 后回车：不回显，也不进 shell 历史
"$APPIMAGE"
¤¤¤''',
     '''方法 B —— 每次从终端带着变量启动（变量只留在当前这个终端里，关掉终端就没了）。先只运行下面这一行并回车，光标停住、不回显时再粘 key、再回车（不要和启动命令连着一起粘：整块粘两行时，key 会留在命令行上、被当成命令执行）：

¤¤¤bash
read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY
¤¤¤

然后在同一个终端里启动（下面是装了 FUSE 的机器的写法；缺 FUSE 的机器改用解包目录里的 ¤AppRun¤，见排障表第一行）：

¤¤¤sh
"$APPIMAGE"
¤¤¤'''),
    ('''¤¤¤sh
read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘完回车；key 不进 shell 历史
scripts/model-check.sh
¤¤¤''',
     '''¤¤¤bash
read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh   # 整行粘进来、回车；光标停住（不回显）后再粘 key、回车：key 不进 shell 历史
¤¤¤

这一行要整行一起粘，不要拆成两行（「read 一行、脚本一行」）：拆开的两行整块粘进来时，key 会留在命令行上、被当成命令执行（2026-12-10 在伪终端里试过）。'''),
    ('''走完下面的第 5b 步，那里多半还是 0 条''', '''走完上面这四步，那里多半还是 0 条'''),
])
for rel in ('README.md', 'docs-public/README.md'):
    patch(R / rel, [('''照教程排障表第一行解包后再跑''', '''照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）''')])
A = R / 'docs/product/ACCEPTANCE.md'
patch(A, [
    ('''（装好并验证 14 分 49 秒、主路径拿到结果 26 分 08 秒，其中约 8 分钟耗在作者的界面上；这一遍没有验证到「在设置里粘 key」那条路）''',
     '''（从开始做算起、clone 和下载都在内：装好并验证 14 分 49 秒、主路径拿到结果 26 分 08 秒，其中约 8 分钟耗在作者的界面操作工具上；一键块 ① 直接运行 AppImage 因缺 FUSE 没走成，之后用的是解包目录里的 ¤AppRun¤；这一遍没有验证到「在设置里粘 key」那条路）'''),
    ('''① 作者之外只走过这一次，而且走的是子代理不是人''', '''① 作者之外只走过两次，而且走的都是子代理不是人'''),
    ('''装好并验证 14 分 49 秒、主路径拿到结果 26 分 08 秒，没有命令跑不通或路径不存在；它提的 11 条文档意见改了 9 处。''',
     '''从开始做算（clone 和下载都在内）装好并验证 14 分 49 秒、主路径拿到结果 26 分 08 秒，没有一步要脱离文档；唯一没走成的是一键块 ① 直接运行 AppImage（''' + FUSE + '''）。它提的 11 条意见里 10 条关于文档，都改了；另 1 条关于仓库的 ¤CLAUDE.md¤，等用户定。'''),
    ('''那条路的依据仍是上一个新人的那一遍。证据 ¤m20-newcomer-walk-2-2026-12-10/¤。''' + chr(10) * 3 + '''### AC-2''', '''那条路的依据仍是上一个新人的那一遍。证据 ¤m20-newcomer-walk-2-2026-12-10/¤。''' + chr(10) * 2 + '''### AC-2'''),
    ('''wait_window_test.py 54 条''', '''wait_window_test.py 55 条'''),
    ('''323 条全过（第 33 轮；''', '''325 条全过（第 34 轮；第 33 轮是 323 条；'''),
    ('''¤newcomer_docs_test.py¤ 14 条''', '''¤newcomer_docs_test.py¤ 16 条'''),
])
