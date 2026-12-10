#!/usr/bin/env python3
'''从第 33 轮的变异脚本生成第 34 轮的：换仓库路径，加第二个「新人」那批写法的变异。¤ 代表反引号。'''
from pathlib import Path
bt = lambda s: s.replace('¤', chr(96))
src = Path('/tmp/r33-newcomer/mutate-after.py').read_text(encoding='utf-8')
a = "R = Path('/tmp/bot-wt/r33')"; assert src.count(a) == 1; src = src.replace(a, "R = Path('/tmp/bot-wt/r34')")
a = "print('变异检查（第 33 轮只读审查返修之后）')"; assert src.count(a) == 1
src = src.replace(a, "print('变异检查（第 34 轮：第二个「新人」走完、照它的意见改文档之后；前 38 项是第 33 轮返修后的）')")
end = " ('A29 model-check.sh 改成恒加空格', 'scripts/model-check.sh', m_model_check, 'model-check'),\n]"
assert src.count("('A29 model-check.sh 改成恒加空格'") == 1 and src.count("('A38 ") == 1  # 第 33 轮那份的末两项都在
extra = bt(''' ('A39 根 README ① 那行去掉缺 FUSE 的提示', 'README.md', lambda s: sub1(s, '。没出窗口、终端报 libfuse.so.2 就是系统缺 FUSE：照教程排障表第一行解包后再跑', ''), '两份 README 的一键块'),
 ('A40 发布树 README ① 那行去掉缺 FUSE 的提示', 'docs-public/README.md', lambda s: sub1(s, '。没出窗口、终端报 libfuse.so.2 就是系统缺 FUSE：照教程排障表第一行解包后再跑', ''), '两份 README 的一键块'),
 ('A41 根 README ⑤ 的末行去掉括号', 'README.md', lambda s: sub1(s, '# ⑤ 期望末行 RESULT: SuperAgent 就绪（绑定一致性未核对）', '# ⑤ 期望末行 RESULT: SuperAgent 就绪'), '两份 README 的一键块'),
 ('A42 发布树 README ⑤ 的末行去掉括号', 'docs-public/README.md', lambda s: sub1(s, '# ⑤ 期望末行 RESULT: SuperAgent 就绪（绑定一致性未核对）', '# ⑤ 期望末行 RESULT: SuperAgent 就绪'), '两份 README 的一键块'),
 ('A43 根 README 删掉走主路径那一行', 'README.md', lambda s: sub1(s, '# 装完、验证完，再照教程第 5b 步走一遍主路径（建成员 → 建群 → @Chief 派活 → 拿到结果）\\n', ''), '两份 README 的一键块'),
 ('A44 教程第 8 步示例写回 key 字面', T, lambda s: sub1(s, 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘完回车；key 不进 shell 历史\\nscripts/model-check.sh', 'DSH_LITELLM_API_KEY="<你的 key>" scripts/model-check.sh'), '第二个新人的意见'),
 ('A45 教程「在本页后面的第 8 步」改回「第 8 步」', T, lambda s: sub1(s, '（在本页后面的第 8 步）', '（第 8 步）'), '第二个新人的意见'),
 ('A46 教程删掉怎么认主进程那句', T, lambda s: sub1(s, '**不带 ¤--type=¤ 的那一个才是主进程**；', ''), '按进程号退出'),
 ('A47 教程记账面板那句反着说', T, lambda s: sub1(s, '那里多半还是 0 条', '那里应该已经有记录了'), '第二个新人的意见'),
 ('A48 教程解包命令去掉 > /dev/null', T, lambda s: sub1(s, '--appimage-extract > /dev/null', '--appimage-extract'), '第二个新人的意见'),
 ('A49 教程删掉下载命令', T, lambda s: sub1(s, '命令行下载：¤curl -L -o DS-Bot-0.4.7-linux-x86_64.AppImage <上面的下载地址>¤。', ''), '第二个新人的意见'),
 ('A50 教程去掉「给维护者看的」', T, lambda s: sub1(s, '给维护者看的；', '；'), '第二个新人的意见'),
 ('A51 教程删掉「往下滚才看得到」', T, lambda s: sub1(s, '往下滚才看得到', '看得到'), '建成员'),
 ('A52 教程删掉 Add DSH Agent', T, lambda s: sub1(s, '**Add DSH Agent**、', ''), '建成员'),
 ('A53 教程删掉 Everyone', T, lambda s: sub1(s, '（列表里还有一项 **Everyone**，这一步不用点）', ''), '建成员'),
]''')
i = src.rindex('\n]')  # 列表 M 的右括号
src = src[:i] + '\n' + extra.rstrip('\n')[:-1].rstrip('\n') + src[i:]  # extra 末尾那个 ] 不要
Path('/tmp/r34-run/mutate-r34.py').write_text(src, encoding='utf-8')
import ast; ast.parse(src); print('ok', src.count("('A"), '项')
