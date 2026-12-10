#!/usr/bin/env python3
'''第 33 轮返修后的变异检查：把改好的写法逐项弄坏，看 newcomer_docs_test.py 会不会红。¤ 代表反引号。
用法：python3 /tmp/r34-run/mutate-r34.py（前身是第 33 轮的 mutate-after.py）  > 输出'''
import hashlib, subprocess, sys, time, os
from pathlib import Path
R = Path('/tmp/bot-wt/r34')
T = 'scripts/dsbot-provision/README.md'; D = 'docs/product/DEMO-SCRIPT.md'
bt = lambda s: s.replace('¤', chr(96))
def sh(c):
    return subprocess.run(c, shell=True, cwd=R, capture_output=True, text=True)
def run_test():
    p = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-x', '-p', 'no:cacheprovider', 'scripts/tests/newcomer_docs_test.py'],
                       cwd=R, capture_output=True, text=True)
    last = [l for l in p.stdout.splitlines() if l.strip()][-1]
    which = [l.split('::')[-1] for l in p.stdout.splitlines() if l.startswith('FAILED')]
    return p.returncode, last, which
def after(s, anchor):
    i = s.index(anchor); return i
def sub1(s, old, new, start=0):
    i = s.index(old, start); return s[:i] + new + s[i + len(old):]
def line_with(s, needle):
    ls = s.split('\n'); k = [i for i, l in enumerate(ls) if needle in l]; assert len(k) == 1, (needle, len(k)); return ls, k[0]

def m_swap_step1(s):
    ls = s.split('\n'); i = [k for k, l in enumerate(ls) if l.startswith('bash scripts/dsbot-provision/auto-update.sh off   #')][0]
    assert ls[i + 1].startswith('"$APPIMAGE"'); ls[i], ls[i + 1] = ls[i + 1], ls[i]; return '\n'.join(ls)
def m_line(s, needle, old, new):
    ls, k = line_with(s, needle); assert old in ls[k]; ls[k] = ls[k].replace(old, new); return '\n'.join(ls)
def m_new_top(s):
    return sub1(s, bt('点侧栏**顶部**工具条上的 **＋** 圆形图标按钮'), bt('点侧栏**底部**的 **New…** 按钮'))
def m_rail(s):
    return sub1(s, '侧栏展开时它在顶部的工具条上，侧栏收成窄条时它在窄条底部的图标里）', '它不在侧栏底部）')
def m_name(s):
    return sub1(s, '名字框是空的、只有灰色的占位文字「New Bot」', '名字框预填 New Bot')
def m_admin(s):
    return sub1(s, '先点进去的会成为群管理员', '')
def m_button(s):
    return sub1(s, bt('才会出现 **Create group chat** 按钮'), '就会出现 Create group chat 按钮')
def m_waiting(s):
    return sub1(s, '用了「向用户提问」那个工具', '侧栏标着「Waiting for your answer」；不用回答')
def m_pkill(s):
    return sub1(s, bt(bt("pgrep -af 'squashfs-root/dsbo[t]'")), 'pkill -TERM -f squashfs-root/dsbot')
def m_dialog(s):
    return m_line(s, '这个框就不弹了', '这个框就不弹了', '这个框照样会弹')
def m_dialog_table(s):
    return m_line(s, '先关了自动更新就不弹）', '先关了自动更新就不弹）', '先关了自动更新照样弹）')
def m_health(s, old, new):
    i = after(s, 'DS-Bot 运行中执行，期望最后一行'); return sub1(s, old, new, i)
def m_next_para(s, old, new):
    i = after(s, 'DS-Bot 运行中执行，期望最后一行'); j = s.index('\n\n', i); return sub1(s, old, new, j)
def m_140(s):
    return m_line(s, '约 140 MB', '约 140 MB', '一些空间')
def m_time_num(s):
    return m_line(s, '2026-12-10（第三次', '10 分 43 秒', '7 分 54 秒')
def m_time_from(s):
    return sub1(s, '从开始做算起，clone 和下载都在内', '从下载 AppImage 开始算')
def m_142(s):
    ls = s.split('\n'); ks = [i for i, l in enumerate(ls) if '142 秒' in l]; assert ks and all('不含下载' in ls[i] for i in ks), ks
    for i in ks: ls[i] = ls[i].replace('不含下载', '含')
    return '\n'.join(ls)
def m_readme_intro(s):
    return sub1(s, '**给第一次来的人', '**新人看这里')
def m_readme_keep(s):
    return sub1(s, '给维护者', '维护人员')
def m_readme_time(s):
    return sub1(s, '从开始做算起（clone 和下载都在内）', '从下载 DS-Bot 算起')
def m_publish(s):
    ls = s.split('\n'); k = [i for i, l in enumerate(ls) if l.startswith('bash scripts/dsbot-provision/auto-update.sh off   # ⓪')]
    assert len(k) == 1; del ls[k[0]]; return '\n'.join(ls)
def m_model_check(s):
    return sub1(s, bt('case "$KEY_FROM" in DS-Bot*) KEY_SP=" " ;; *) KEY_SP="" ;; esac'), 'KEY_SP=" "')

M = [
 ('A1 教程第 1 步代码块换回旧顺序（首启在前）', T, m_swap_step1, '第 1 步的顺序'),
 ('A2 代码块里 off 改成 on', T, lambda s: sub1(s, 'auto-update.sh off   # ⓪', 'auto-update.sh on    # ⓪'), '第 1 步的顺序'),
 ('A3 教程换回「侧栏底部的 New…」', T, m_new_top, 'New… 的位置'),
 ('A4 教程写回「它不在侧栏底部」', T, m_rail, 'New… 的位置'),
 ('A5 教程名字框写回「预填」', T, m_name, '名字框'),
 ('A6 演示脚本名字框写回「预填」', D, lambda s: sub1(s, '占位文字「New Bot」', '预填 New Bot'), '名字框'),
 ('A7 教程删掉「先点进去的会成为群管理员」', T, m_admin, '建群对话框'),
 ('A8 教程建群按钮那句换旧', T, m_button, '建群对话框'),
 ('A9 演示脚本删掉「先点进去的会成为群管理员」', D, lambda s: sub1(s, '先点进去的会成为群管理员；', ''), '建群对话框'),
 ('A10 演示脚本建群按钮那句换旧', D, m_button, '建群对话框'),
 ('A11 教程 Waiting 那句换旧', T, m_waiting, 'Waiting'),
 ('A12 演示脚本 Waiting 那句换旧', D, m_waiting, 'Waiting'),
 ('A13 教程 pgrep/kill 段换回 pkill', T, m_pkill, '按进程号退出'),
 ('A14 教程 pgrep 的模式去掉方括号', T, lambda s: sub1(s, bt("pgrep -af 'squashfs-root/dsbo[t]'"), 'pgrep -af squashfs-root/dsbot'), '按进程号退出'),
 ('A15 教程更新框那句反着说', T, m_dialog, '更新框'),
 ('A16 教程表里更新框那格反着说', T, m_dialog_table, '更新框'),
 ('A17 教程健康检查段 [4/4] 改错', T, lambda s: m_health(s, '[4/4 SuperAgent]', '[3/4 SuperAgent]'), '健康检查段'),
 ('A18 教程健康检查段退出码改错', T, lambda s: m_health(s, '退出码 0', '退出码 1'), '健康检查段'),
 ('A19 教程健康检查段 [更新] 行改错', T, lambda s: m_health(s, '[更新] Automatic updates 已关', '[更新] Automatic updates 已开'), '健康检查段'),
 ('A20 教程带 token 那段的末行写错', T, lambda s: m_next_para(s, 'RESULT: 全链健康', 'RESULT: 全链通过'), '健康检查段'),
 ('A21 教程删掉「约 140 MB」', T, m_140, '新人的用时'),
 ('A22 教程第 10 行装好用时写错', T, m_time_num, '新人的用时'),
 ('A23 教程第 10 行写成「从下载 AppImage 开始算」', T, m_time_from, '新人的用时'),
 ('A24 教程第 8 行「142 秒」去掉「不含下载」', T, m_142, '142 秒'),
 ('A25 根 README 删掉「给第一次来的人」', 'README.md', m_readme_intro, '根 README'),
 ('A26 根 README 删掉「给维护者」', 'README.md', m_readme_keep, '根 README'),
 ('A27 根 README 写回「从下载 DS-Bot 算起」', 'README.md', m_readme_time, '根 README'),
 ('A28 发布树 README 删掉 ⓪ 那一行', 'docs-public/README.md', m_publish, '发布树的 README'),
 ('A29 model-check.sh 改成恒加空格', 'scripts/model-check.sh', m_model_check, 'model-check'),
 ('A30 教程第 10 行装好和健康检查的用时对调', T, lambda s: m_line(s, '2026-12-10（第三次', '装好 10 分 43 秒，健康检查通过 14 分 20 秒', '装好 14 分 20 秒，健康检查通过 10 分 43 秒'), '新人的用时'),
 ('A31 ACCEPTANCE 的 AC-1 行写回「从下载 AppImage 算起」', 'docs/product/ACCEPTANCE.md', lambda s: sub1(s, '从开始做算起、clone 和下载都在内）', '从下载 AppImage 算起）'), '新人的用时'),
 ('A32 PLAN 写回「从下载 AppImage 算起」', 'work/p10-product-polish/PLAN.md', lambda s: sub1(s, '从开始做算起（clone 和下载都在内）装好', '从下载 AppImage 算起装好'), '新人的用时'),
 ('A33 根 README「约 3 分钟」改「3 分多钟」', 'README.md', lambda s: sub1(s, '约 3 分钟', '3 分多钟'), '根 README'),
 ('A34 根 README「大约 15 分钟」改「大约 5 分钟」', 'README.md', lambda s: sub1(s, '大约 15 分钟', '大约 5 分钟'), '根 README'),
 ('A35 教程窄条态写成「窄条顶部」', T, lambda s: sub1(s, '窄条底部的图标里', '窄条顶部的图标里'), 'New… 的位置'),
 ('A36 教程标记写成 Paused', T, lambda s: sub1(s, 'Waiting for your answer', 'Paused'), 'Waiting'),
 ('A37 发布树 README 的 ② 换回旧写法', 'docs-public/README.md', lambda s: sub1(s, '最省事是在 DS-Bot 的 Settings → Models → LiteLLM (local) 里粘进去（第 ④ 步启动后做）', '做法见 scripts/dsbot-provision/README.md 第 2 步'), '发布树的 README'),
 ('A38 教程「11 条建议」改「9 条建议」', T, lambda s: m_line(s, '2026-12-10（第三次', '11 条建议', '9 条建议'), '新人的用时'),
 ('A39 根 README ① 那行去掉缺 FUSE 的提示', 'README.md', lambda s: sub1(s, '。没出窗口、终端报 libfuse.so.2 就是系统缺 FUSE：照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）', ''), '两份 README 的一键块'),
 ('A40 发布树 README ① 那行去掉缺 FUSE 的提示', 'docs-public/README.md', lambda s: sub1(s, '。没出窗口、终端报 libfuse.so.2 就是系统缺 FUSE：照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）', ''), '两份 README 的一键块'),
 ('A41 根 README ⑤ 的末行去掉括号', 'README.md', lambda s: sub1(s, '# ⑤ 期望末行 RESULT: SuperAgent 就绪（绑定一致性未核对）', '# ⑤ 期望末行 RESULT: SuperAgent 就绪'), '两份 README 的一键块'),
 ('A42 发布树 README ⑤ 的末行去掉括号', 'docs-public/README.md', lambda s: sub1(s, '# ⑤ 期望末行 RESULT: SuperAgent 就绪（绑定一致性未核对）', '# ⑤ 期望末行 RESULT: SuperAgent 就绪'), '两份 README 的一键块'),
 ('A43 根 README 删掉走主路径那一行', 'README.md', lambda s: sub1(s, '# 装完、验证完，再照教程第 5b 步走一遍主路径（建成员 → 建群 → @Chief 派活 → 拿到结果）\n', ''), '两份 README 的一键块'),
 ('A44 教程第 8 步示例写回 key 字面', T, lambda s: sub1(s, 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh   # 整行粘进来、回车；光标停住（不回显）后再粘 key、回车：key 不进 shell 历史', 'DSH_LITELLM_API_KEY="<你的 key>" scripts/model-check.sh'), '第二个新人的意见'),
 ('A45 教程「在本页后面的第 8 步」改回「第 8 步」', T, lambda s: sub1(s, '（在本页后面的第 8 步）', '（第 8 步）'), '第二个新人的意见'),
 ('A46 教程删掉怎么认主进程那句', T, lambda s: sub1(s, '**不带 `--type=` 的那一个才是主进程**；', ''), '按进程号退出'),
 ('A47 教程记账面板那句反着说', T, lambda s: sub1(s, '那里多半还是 0 条', '那里应该已经有记录了'), '第二个新人的意见'),
 ('A48 教程解包命令去掉 > /dev/null', T, lambda s: sub1(s, '--appimage-extract > /dev/null', '--appimage-extract'), '第二个新人的意见'),
 ('A49 教程删掉下载命令', T, lambda s: sub1(s, '命令行下载：`curl -L -o DS-Bot-0.4.7-linux-x86_64.AppImage <上面的下载地址>`。', ''), '第二个新人的意见'),
 ('A50 教程去掉「给维护者看的」', T, lambda s: sub1(s, '给维护者看的；', '；'), '第二个新人的意见'),
 ('A51 教程删掉「往下滚才看得到」', T, lambda s: sub1(s, '往下滚才看得到', '看得到'), '建成员'),
 ('A52 教程删掉 Add DSH Agent', T, lambda s: sub1(s, '**Add DSH Agent**、', ''), '建成员'),
 ('A53 教程删掉 Everyone', T, lambda s: sub1(s, '（列表里还有一项 **Everyone**，这一步不用点）', ''), '建成员'),
 ('A54 教程「走完上面这四步」改回「走完下面的第 5b 步」', T, lambda s: sub1(s, '走完上面这四步，那里多半还是 0 条', '走完下面的第 5b 步，那里多半还是 0 条'), '只读审查 R1'),
 ('A55 教程第四次记录删掉「直接运行 AppImage 没走成」', T, lambda s: sub1(s, '唯一没走成的命令是第 1 步 ① 的直接运行 AppImage', '每一步都走成了'), '只读审查 R4a'),
 ('A56 ACCEPTANCE「只走过两次」改回「一次」', 'docs/product/ACCEPTANCE.md', lambda s: sub1(s, '作者之外只走过两次', '作者之外只走过一次'), '只读审查 R4b'),
 ('A57 PLAN「只走过两次」改回「一次」', 'work/p10-product-polish/PLAN.md', lambda s: sub1(s, '现在只有子代理走过两次', '现在只有子代理走过一次'), '只读审查 R4b'),
 ('A58 根 README ① 那行写回有歧义的「解包后再跑」', 'README.md', lambda s: sub1(s, '照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）', '照教程排障表第一行解包后再跑'), '只读审查 N3'),
 ('A59 发布树 README ① 那行写回有歧义的「解包后再跑」', 'docs-public/README.md', lambda s: sub1(s, '照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）', '照教程排障表第一行解包后再跑'), '只读审查 N3'),
 ('A60 方法 B 的代码块并回两行', T, lambda s: sub1(s, chr(96) * 3 + 'bash\nread -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY\n' + chr(96) * 3, chr(96) * 3 + 'sh\nread -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘贴 key 后回车\n"$APPIMAGE"\n' + chr(96) * 3), '只读审查 R2'),
 ('A61 教程第四次记录删掉「从开始做算」', T, lambda s: m_line(s, '2026-12-10（第四次', '从开始做算（clone 和下载都在内）：装好', '装好'), '计时起点'),
 ('A62 教程删掉「（插件只监听 Chief 自己的对话）」', T, lambda s: sub1(s, '（插件只监听 Chief 自己的对话）', ''), '记账 0 条的依据'),
 ('A63 教程方法 A 标回「推荐」', T, lambda s: sub1(s, '（一次设好；**下面这条命令会把 key 留在 shell 历史里**，介意的话用方法 B；记成 K-062）', '（一次设好，推荐）'), '复核 M5'),
 ('A64 教程第 8 步的原因写回「拆成两行」', T, lambda s: sub1(s, '最容易错的是顺序：命令还没回车就把 key 粘进去，key 会留在命令行上——屏幕上看得见', '拆开的两行整块粘进来时，key 会留在命令行上'), '复核 M3'),
 ('A65 教程方法 B 删掉「等光标换到下一行」', T, lambda s: sub1(s, '等光标换到下一行（没有任何提示、也不回显）再粘 key、再回车', '光标停住、不回显时再粘 key、再回车'), '复核 M3'),
 ('A66 教程方法 B 删掉「一行、两行都一样」', T, lambda s: sub1(s, '还会进 shell 历史（一行、两行都一样）：', '还会进 shell 历史：'), '复核 M3'),
 ('A67 ACCEPTANCE AC-1 行删掉「没走成」', 'docs/product/ACCEPTANCE.md', lambda s: sub1(s, '教程第 1 步 ① 的直接运行 AppImage 因缺 FUSE 没走成', '每一步都走得通'), '复核 M1'),
 ('A68 ACCEPTANCE §2 删掉「唯一没走成的命令」', 'docs/product/ACCEPTANCE.md', lambda s: sub1(s, '唯一没走成的命令是第 1 步 ① 的直接运行 AppImage', '没有没走成的命令'), '复核 M1'),
 ('A69 RELEASE-NOTES 删掉「直接运行 AppImage」那句', 'docs-public/RELEASE-NOTES.md', lambda s: sub1(s, '（唯一失败过的命令是教程第 1 步 ① 的直接运行 AppImage：', '（没有失败的命令：'), '复核 M1'),
 ('A70 ACCEPTANCE「它们读文档」改回「它读文档」', 'docs/product/ACCEPTANCE.md', lambda s: sub1(s, '它们读文档、点界面都靠工具', '它读文档、点界面都靠工具'), '复核 M8'),
 ('A71 教程第四次记录删掉「第 1 步 ①」', T, lambda s: sub1(s, '唯一没走成的命令是第 1 步 ① 的直接运行 AppImage', '唯一没走成的命令是直接运行 AppImage'), '复核 M4'),
 ('A72 教程第 8 步加回过头的话', T, lambda s: sub1(s, '别的终端和 bash 版本没有试。', '别的终端和 bash 版本没有试（整块粘贴也不会把 key 亮在屏幕上）。'), '复核 M3'),
 ('A73 KNOWN-ISSUES K-062 那一行不再提方法 A', 'docs/product/KNOWN-ISSUES.md', lambda s: sub1(s, '教程第 2 步的方法 A（把 key 写进', '教程第 2 步的方法 Z（把 key 写进'), '复核 M5'),
 ('A74 ACCEPTANCE AC-1 行「教程第 1 步 ①」改回「一键块 ①」', 'docs/product/ACCEPTANCE.md', lambda s: sub1(s, '教程第 1 步 ① 的直接运行 AppImage 因缺 FUSE 没走成', '一键块 ① 的直接运行 AppImage 因缺 FUSE 没走成'), '复核 M4'),
 ('A75 根 README ① 删掉「（再跑这一行还是同样的错）」', 'README.md', lambda s: sub1(s, '启动（再跑这一行还是同样的错）', '启动'), '复核 C1'),
 ('A76 发布树 README ① 删掉「（再跑这一行还是同样的错）」', 'docs-public/README.md', lambda s: sub1(s, '启动（再跑这一行还是同样的错）', '启动'), '复核 C1'),
 ('A77 教程第四次记录删掉「之后照排障表第一行用 AppRun 启动」', T, lambda s: sub1(s, '之后照排障表第一行用解包目录里的 ' + chr(96) + 'AppRun' + chr(96) + ' 启动。', '之后改用别的办法启动。'), '复核 C3'),
 ('A78 方法 B 说明删掉「顺序不能反」', T, lambda s: sub1(s, '顺序不能反：命令还没回车', '注意：命令还没回车'), '复核 C6'),
 ('A79 方法 B 说明去掉一个「回车」', T, lambda s: sub1(s, '再粘 key、再回车。顺序不能反', '再粘 key。顺序不能反'), '复核 C7'),
 ('A80 方法 B 删掉「缺 FUSE 的机器改用 AppRun」', T, lambda s: sub1(s, '；缺 FUSE 的机器改用解包目录里的 ' + chr(96) + 'AppRun' + chr(96) + '，见排障表第一行）', '）'), '复核 C8'),
 ('A81 第 8 步代码块的标记 bash 改成 sh', T, lambda s: sub1(s, chr(96) * 3 + 'bash\nread -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh', chr(96) * 3 + 'sh\nread -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh'), '复核 C18'),
 ('A82 第 8 步删掉整段说明', T, lambda s: s[:s.index('这一行要整行一起粘，不要拆成两行')] + s[s.index('这一行要整行一起粘，不要拆成两行'):].split('\n\n', 1)[1], '复核 C9'),
 ('A84 教程第 8 步的说明删掉「别的终端和 bash 版本没有试」', T, lambda s: sub1(s, '别的终端和 bash 版本没有试', ''), '最后一眼 D2'),
 ('A85 已知缺陷 K-062 那一行删掉前一处「会进 shell 历史」', 'docs/product/KNOWN-ISSUES.md', lambda s: sub1(s, '），会进 shell 历史；2026-12-10', '）；2026-12-10'), '最后一眼 D5'),
 ('A86 RELEASE-NOTES 顶上那节的小标题删掉「（有的只改了一部分）」', 'docs-public/RELEASE-NOTES.md', lambda s: sub1(s, '（有的只改了一部分）', ''), '最后一眼 D9'),
 ('A87 ACCEPTANCE 删掉「（第 4、10 条只改了一部分）」', 'docs/product/ACCEPTANCE.md', lambda s: sub1(s, '（第 4、10 条只改了一部分）', ''), '最后一眼 D10'),
 ('A88 ACCEPTANCE 把「两个新人那两遍」改回「新人那一遍是」', 'docs/product/ACCEPTANCE.md', lambda s: sub1(s, '两个新人那两遍都是按进程号结束进程', '新人那一遍是按进程号结束进程'), '最后一眼 D12'),
 ('A83 RELEASE-NOTES 删掉「这条[路]这一遍也没有走成」那句', 'docs-public/RELEASE-NOTES.md', lambda s: sub1(s, '直接运行 AppImage 这条路这一遍也没有走成（缺 FUSE）', ''), '复核 C12'),
]
assert len({m[0].split(' ')[0] for m in M}) == len(M)
print('变异检查（第 34 轮：第二个「新人」走完、照它的意见改文档之后；前 38 项是第 33 轮返修后的，A54–A62 是只读审查返修，A63–A83 是复核之后的更正，A84–A88 是最后一眼提的限定语）')
print('仓库：%s；头提交 %s；工作区未提交的改动 %s 个文件' % (R, sh('git rev-parse --short=8 HEAD').stdout.strip(), sh('git status --short | wc -l').stdout.strip()))
print('每项：快照 → 弄坏 → 跑 python3 -m pytest -q -x scripts/tests/newcomer_docs_test.py（改到 model-check.sh 的那项加跑 bash scripts/tests/model_check_test.sh）→ 按字节还原 → 核对 sha256')
base = run_test(); print('基线 rc=%d %s' % base[:2])
killed = 0; survived = 0
for name, rel, fn, guards in M:
    p = R / rel; snap = p.read_bytes(); h0 = hashlib.sha256(snap).hexdigest()
    t0 = time.strftime('%H:%M:%S'); status = 'SURVIVED'; which = []
    try:
        s = snap.decode('utf-8'); s2 = fn(s); assert s2 != s, '变异没有改动文件'
        p.write_text(s2, encoding='utf-8')
        rc, last, which = run_test(); status = 'KILLED' if rc != 0 else 'SURVIVED'
        if rel == 'scripts/model-check.sh':
            m = sh('bash scripts/tests/model_check_test.sh 2>&1 | tail -n 1')
            last += '；scripts/tests/model_check_test.sh → ' + m.stdout.strip()
            status = 'KILLED' if (rc != 0 or 'fail=0' not in m.stdout) else 'SURVIVED'
    except AssertionError as e:
        status = 'ERROR ' + str(e)
    finally:
        p.write_bytes(snap)
    ok = hashlib.sha256(p.read_bytes()).hexdigest() == h0
    killed += status == 'KILLED'; survived += status == 'SURVIVED'
    print('%s | %s | %s | 守的是：%s | 变红的是：%s | %s | 还原后 sha256 %s' % (
        status, name, last if status != 'ERROR ' + str(which) and 'last' in dir() else '', guards,
        ','.join(w.split('test_')[-1][:48] for w in which) or '—', t0, '一致' if ok else '**不一致**'))
    assert ok, rel
print('合计：%d 项，变红 %d，存活 %d，出错 %d；结束 %s；git status：%r' % (
    len(M), killed, survived, 0, time.strftime('%H:%M:%S'), sh('git status --short | wc -l').stdout.strip()))
