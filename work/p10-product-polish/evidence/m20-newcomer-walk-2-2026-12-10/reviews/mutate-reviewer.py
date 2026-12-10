#!/usr/bin/env python3
'''审查者自己的变异检查（PR #64）：只动 /tmp/bot-wt/r34-review 里的文件，每项按字节还原并核对 sha256。'''
import hashlib, os, subprocess, sys, time
R = '/tmp/bot-wt/r34-review'
T = 'scripts/dsbot-provision/README.md'
RA = 'README.md'; RP = 'docs-public/README.md'; AC = 'docs/product/ACCEPTANCE.md'; RN = 'docs-public/RELEASE-NOTES.md'
BT = chr(96)
def items():
    return [
    # --- 这一轮新改的写法：作者 53 项里没有覆盖到的 ---
    ('B1 根 README ② 那行「粘进去」改成「填进去」（只改根 README）', RA, '里粘进去（第 ④ 步启动后做）', '里填进去（第 ④ 步启动后做）', 'KILLED'),
    ('B2 发布树 README 删掉走主路径那一行', RP, '# 装完、验证完，再照教程第 5b 步走一遍主路径（建成员 → 建群 → @Chief 派活 → 拿到结果）' + chr(10), '', 'KILLED'),
    ('B3 发布树 README 缺 FUSE 那半句指到排障表最后一行', RP, '照教程排障表第一行解包后再跑', '照教程排障表最后一行解包后再跑', 'KILLED'),
    ('B4 根 README 主路径那行指到「第 5 步」', RA, '再照教程第 5b 步走一遍主路径', '再照教程第 5 步走一遍主路径', 'KILLED'),
    ('B5 教程第 8 步示例去掉 -s（会回显 key）', T, 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘完回车；key 不进 shell 历史', 'read -r DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘完回车；key 不进 shell 历史', '?'),
    ('B6 教程第 8 步示例换成另一种把 key 写进命令行的写法', T, 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘完回车；key 不进 shell 历史', 'export DSH_LITELLM_API_KEY=sk-FAKEfake0123456789abcdefFAKEfake   # 粘完回车', '?'),
    ('B7 教程第 2 步方法 B 去掉 -s（上一轮就有的写法）', T, 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘贴 key 后回车：不回显，也不进 shell 历史', 'read -r DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘贴 key 后回车：不回显，也不进 shell 历史', '?'),
    ('B8 教程第 8 步删掉「key 不进 shell 历史」那句注释', T, '   # 粘完回车；key 不进 shell 历史', '', '?'),
    ('B9 教程删掉「在名字框里直接按回车也能建」', T, '；在名字框里直接按回车也能建', '', 'KILLED'),
    ('B10 教程「不带 --type= 的那一个才是主进程」反着说', T, '**不带 ' + BT + '--type=' + BT + ' 的那一个才是主进程**', '**带 ' + BT + '--type=' + BT + ' 的那一个才是主进程**', 'KILLED'),
    ('B11 教程记账那句删掉「（插件只监听 Chief 自己的对话）」', T, '（插件只监听 Chief 自己的对话）', '', '?'),
    # --- 这一轮新写的数字和说法 ---
    ('B12 教程第四次记录「14 分 49 秒」写成「14 分 94 秒」', T, '装好并验证 14 分 49 秒（含 clone 64 秒、下载 168 秒）', '装好并验证 14 分 94 秒（含 clone 64 秒、下载 168 秒）', '?'),
    ('B13 教程第四次记录「26 分 08 秒」写成「62 分 08 秒」', T, '主路径拿到结果 26 分 08 秒——其中约 8 分钟是它和操作界面的工具较劲', '主路径拿到结果 62 分 08 秒——其中约 8 分钟是它和操作界面的工具较劲', '?'),
    ('B14 教程第四次记录「约 8 分钟」写成「约 18 分钟」', T, '其中约 8 分钟是它和操作界面的工具较劲', '其中约 18 分钟是它和操作界面的工具较劲', '?'),
    ('B15 ACCEPTANCE AC-1 行「26 分 08 秒」写成「20 分 08 秒」', AC, '主路径拿到结果 26 分 08 秒，其中约 8 分钟耗在作者的界面上', '主路径拿到结果 20 分 08 秒，其中约 8 分钟耗在作者的界面上', '?'),
    ('B16 ACCEPTANCE §2 删掉「这一遍没有验证到在设置里粘 key」', AC, '这一遍没有验证到「在设置里粘 key」，那条路的依据仍是上一个新人的那一遍。', '', '?'),
    ('B17 RELEASE-NOTES「14 分 49 秒」写成「94 分 49 秒」', RN, '装好并验证 14 分 49 秒，主路径拿到结果 26 分 08 秒', '装好并验证 94 分 49 秒，主路径拿到结果 26 分 08 秒', '?'),
    ]
def run_test():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-x', '-p', 'no:cacheprovider', 'scripts/tests/newcomer_docs_test.py'],
                       cwd=R, capture_output=True, text=True, env=env)
    last = [l for l in p.stdout.splitlines() if l.strip()][-1]
    failed = [l.split('::')[-1] for l in p.stdout.splitlines() if l.startswith('FAILED')]
    return p.returncode, last, failed
def sha(b): return hashlib.sha256(b).hexdigest()
print('审查者变异检查；仓库 %s；头提交 %s' % (R, subprocess.run(['git', '-C', R, 'rev-parse', '--short=8', 'HEAD'], capture_output=True, text=True).stdout.strip()))
base = run_test(); print('基线 rc=%d %s' % base[:2])
n = {'KILLED': 0, 'SURVIVED': 0}
for name, rel, old, new, expect in items():
    path = os.path.join(R, rel); snap = open(path, 'rb').read(); h0 = sha(snap)
    s = snap.decode('utf-8'); c = s.count(old)
    assert c == 1, (name, c)
    s2 = s.replace(old, new, 1); assert s2 != s
    t0 = time.strftime('%H:%M:%S')
    open(path, 'wb').write(s2.encode('utf-8'))
    try:
        rc, last, failed = run_test()
    finally:
        open(path, 'wb').write(snap)
    h1 = sha(open(path, 'rb').read())
    st = 'KILLED' if rc != 0 else 'SURVIVED'
    n[st] += 1
    print('%s | %s | %s | %s | 变红的是：%s | %s | 还原后 sha256 %s' % (
        st, name, last, rel, ','.join(failed) or '—', t0, '一致' if h0 == h1 else '**不一致**'))
    assert h0 == h1
print('合计 %d 项：变红 %d，存活 %d' % (len(items()), n['KILLED'], n['SURVIVED']))
print('git status --porcelain：%r' % subprocess.run(['git', '-C', R, 'status', '--porcelain'], capture_output=True, text=True).stdout)
