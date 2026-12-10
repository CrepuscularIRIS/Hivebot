#!/usr/bin/env python3
'''第 33 轮返修后的变异检查：把改好的写法逐项弄坏，看 newcomer_docs_test.py 会不会红。¤ 代表反引号。
用法：python3 /tmp/r33-newcomer/mutate-after.py  > 输出'''
import hashlib, subprocess, sys, time, os
from pathlib import Path
R = Path('/tmp/bot-wt/r33')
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
]
assert len({m[0].split(' ')[0] for m in M}) == len(M)
print('变异检查（第 33 轮只读审查返修之后）')
print('仓库：%s；头提交 %s（返修的改动还在工作区、没提交）' % (R, sh('git rev-parse --short=8 HEAD').stdout.strip()))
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
