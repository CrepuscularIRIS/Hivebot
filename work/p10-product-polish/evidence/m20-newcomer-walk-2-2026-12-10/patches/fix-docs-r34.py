#!/usr/bin/env python3
'''第 34 轮：第二个「新人」照文档走了一遍之后，照它提的意见改文档。¤ 代表反引号。[--write]'''
import sys
from pathlib import Path
R = Path('/tmp/bot-wt/r34'); WRITE = '--write' in sys.argv
bt = lambda s: s.replace('¤', chr(96))
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        o, n = bt(old), bt(new); assert s.count(o) == 1, (rel, s.count(o), old[:44]); s = s.replace(o, n)
    if WRITE: p.write_text(s, encoding='utf-8')
    print(('wrote ' if WRITE else 'ok    ') + rel, len(pairs))
for rel in ('README.md', 'docs-public/README.md'):
    patch(rel, [
        ('''# ① 首启一次（弹出 Help improve DS Bot 就点 Continue），窗口出来后完全退出
''', '''# ① 首启一次（弹出 Help improve DS Bot 就点 Continue），窗口出来后完全退出。没出窗口、终端报 libfuse.so.2 就是系统缺 FUSE：照教程排障表第一行解包后再跑
'''),
        ('''# ⑤ 期望末行 RESULT: SuperAgent 就绪
''', '''# ⑤ 期望末行 RESULT: SuperAgent 就绪（绑定一致性未核对）
'''),
        ('''# ⑥ 没回话时用它分清：网关停 / key 不对 / 没有这个模型
''', '''# ⑥ 没回话时用它分清：网关停 / key 不对 / 没有这个模型
# 装完、验证完，再照教程第 5b 步走一遍主路径（建成员 → 建群 → @Chief 派活 → 拿到结果）
'''),
    ])
T = 'scripts/dsbot-provision/README.md'
patch(T, [
    ('''
DSH_LITELLM_API_KEY="<你的 key>" scripts/model-check.sh
''', '''
read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘完回车；key 不进 shell 历史
scripts/model-check.sh
'''),
    ('''再跑 ¤scripts/model-check.sh¤（第 8 步）——它直接问网关''', '''再跑 ¤scripts/model-check.sh¤（在本页后面的第 8 步）——它直接问网关'''),
    ('''是为了不让这条命令匹配到它自己），再对它的进程号发''',
     '''是为了不让这条命令匹配到它自己）。列出来的有好几个，**不带 ¤--type=¤ 的那一个才是主进程**；对它的进程号发'''),
    ('''→ **Create**。建好后直接打开它的设置页''',
     '''→ **Create**（窗口不够高时这个按钮在首屏下面，要往下滚才看得到；在名字框里直接按回车也能建）。**＋** 菜单里另外两项（**Add DSH Agent**、**Chief**）这一步用不到。建好后直接打开它的设置页'''),
    ('''弹出的成员列表里点 **Chief**，接着打任务''', '''弹出的成员列表里点 **Chief**（列表里还有一项 **Everyone**，这一步不用点），接着打任务'''),
    ('''以及侧栏「SuperAgent 记账」那一项点进去的读数。''',
     '''以及侧栏「SuperAgent 记账」那一项点进去的读数。走完下面的第 5b 步，那里多半还是 0 条——群里的派活是 DS-Bot 自己记的，不经过插件（插件只监听 Chief 自己的对话），不是没生效。'''),
    ('''在**下载目录**里跑 ¤"$APPIMAGE" --appimage-extract¤（别在仓库目录里跑''',
     '''在**下载目录**里跑 ¤"$APPIMAGE" --appimage-extract > /dev/null¤（它会打印每个文件名，所以把输出丢掉；别在仓库目录里跑'''),
    ('''（应打印 ¤…: OK¤）。上游仓库已从''',
     '''（应打印 ¤…: OK¤）。命令行下载：¤curl -L -o DS-Bot-0.4.7-linux-x86_64.AppImage <上面的下载地址>¤。上游仓库已从'''),
    ('''
> 实证：2026-11-24，Ubuntu 24.04.5 + DS-Bot 0.3.8 AppImage''',
     '''
**下面几段引用块是作者的实测记录，给维护者看的；第一次装可以跳过，从「准备」开始读。**

> 实证：2026-11-24，Ubuntu 24.04.5 + DS-Bot 0.3.8 AppImage'''),
])
p = R / T; s = p.read_text(encoding='utf-8')
ls = s.split('\n'); k = [i for i, l in enumerate(ls) if l.startswith('> 2026-12-10（第三次')]; assert len(k) == 1
j = next(i for i in range(k[0] + 1, len(ls)) if not ls[i].startswith('>'))  # 这一段引用块结束后的第一行
assert ls[j] == '', ls[j]
ls[j:j] = ['>', '> 2026-12-10（第四次，换另一个「新人」照改过的本页又走了一遍）：装好并验证 14 分 49 秒（含 clone 64 秒、下载 168 秒），主路径拿到结果 26 分 08 秒——其中约 8 分钟是它和操作界面的工具较劲，不是文档的问题。它提的意见也改进了本页。']
if WRITE: p.write_text('\n'.join(ls), encoding='utf-8')
print(('wrote ' if WRITE else 'ok    ') + T + '（第四次的记录）')
