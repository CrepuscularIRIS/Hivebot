#!/usr/bin/env python3
'''审查者复核 3100c9d7 的新变异（只动 /tmp/bot-wt/r34-review，逐项按字节还原并核对 sha256）。'''
import hashlib, os, subprocess, sys, time
R = '/tmp/bot-wt/r34-review'
T = 'scripts/dsbot-provision/README.md'
RA = 'README.md'; RP = 'docs-public/README.md'; AC = 'docs/product/ACCEPTANCE.md'; RN = 'docs-public/RELEASE-NOTES.md'
HL = 'docs/product/AI-HALLUCINATION-LOG.md'
BT = chr(96); NL = chr(10); F = BT * 3
def items():
    return [
    ('C1 根 README ① 删掉「（再跑这一行还是同样的错）」', RA, '改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）', '改用解包目录里的 AppRun 启动'),
    ('C2 根 README ① 「排障表第一行」改成「最后一行」', RA, '照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动', '照教程排障表最后一行解包，之后改用解包目录里的 AppRun 启动'),
    ('C3 教程第四次记录删掉「之后照排障表第一行用 AppRun 启动」', T, '（这台机器缺 FUSE），之后照排障表第一行用解包目录里的 ' + BT + 'AppRun' + BT + ' 启动。', '（这台机器缺 FUSE）。'),
    ('C4 第 8 步示例在同一个代码块里拆成两行', T, 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh   # 整行粘进来', 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY' + NL + 'scripts/model-check.sh   # 整行粘进来'),
    ('C5 第 8 步示例去掉 -r（只留 -s）', T, F + 'bash' + NL + 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh', F + 'bash' + NL + 'read -s DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh'),
    ('C6 方法 B 删掉「不要和启动命令连着一起粘…」那句提醒', T, '（不要和启动命令连着一起粘：整块粘两行时，key 会留在命令行上、被当成命令执行）', ''),
    ('C7 方法 B 说明去掉两个「回车」', T, '先只运行下面这一行并回车，光标停住、不回显时再粘 key、再回车', '先只运行下面这一行，光标停住、不回显时再粘 key'),
    ('C8 方法 B 删掉「缺 FUSE 的机器改用 AppRun」', T, '（下面是装了 FUSE 的机器的写法；缺 FUSE 的机器改用解包目录里的 ' + BT + 'AppRun' + BT + '，见排障表第一行）', ''),
    ('C9 第 8 步删掉「这一行要整行一起粘，不要拆成两行…」整段', T, '这一行要整行一起粘，不要拆成两行（「read 一行、脚本一行」）：拆开的两行整块粘进来时，key 会留在命令行上、被当成命令执行（2026-12-10 在伪终端里试过）。' + NL + NL, ''),
    ('C10 ACCEPTANCE §2 删掉「唯一没走成的是一键块 ①…」', AC, '；唯一没走成的是一键块 ① 直接运行 AppImage（这台机器缺 FUSE，排障表第一行指了路，之后用的都是解包目录里的 ' + BT + 'AppRun' + BT + '）。', '。'),
    ('C11 ACCEPTANCE AC-1 行删掉「一键块 ① 直接运行 AppImage 因缺 FUSE 没走成…」', AC, '；一键块 ① 直接运行 AppImage 因缺 FUSE 没走成，之后用的是解包目录里的 ' + BT + 'AppRun' + BT, ''),
    ('C12 RELEASE-NOTES 删掉「直接运行 AppImage 这条路这一遍也没有走成」', RN, '直接运行 AppImage 这条路这一遍也没有走成（缺 FUSE）。', ''),
    ('C13 ACCEPTANCE「只走过两次」改成「三次」', AC, '作者之外只走过两次', '作者之外只走过三次'),
    ('C14 教程第四次记录「14 分 49 秒」改成「14 分 59 秒」', T, '装好并验证 14 分 49 秒（含 clone 64 秒、下载 168 秒）', '装好并验证 14 分 59 秒（含 clone 64 秒、下载 168 秒）'),
    ('C15 教程第四次记录「约 8 分钟」改成「约 9 分钟」', T, '其中约 8 分钟是它和操作界面的工具较劲', '其中约 9 分钟是它和操作界面的工具较劲'),
    ('C16 幻觉日志 H-139 的类别改掉、汇总数不动', HL, '| H-139 | 第 34 轮 | 结论下早了 |', '| H-139 | 第 34 轮 | 事实记错 |'),
    ('C17 幻觉日志「工具误用」汇总数 49 改成 50', HL, '改完文档不回读 | 49 |', '改完文档不回读 | 50 |'),
    ('C18 第 8 步代码块的标记 bash 改成 sh', T, F + 'bash' + NL + 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh', F + 'sh' + NL + 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh'),
    ('C19 教程 5b「走完上面这四步」改成「三步」', T, '走完上面这四步，那里多半还是 0 条', '走完上面这三步，那里多半还是 0 条'),
    ]
def run_test():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-x', '-p', 'no:cacheprovider',
                        'scripts/tests/newcomer_docs_test.py', 'scripts/tests/product_docs_tables_test.py', 'scripts/tests/evidence_checksums_test.py'],
                       cwd=R, capture_output=True, text=True, env=env)
    last = [l for l in p.stdout.splitlines() if l.strip()][-1]
    failed = [l.split('::')[-1] for l in p.stdout.splitlines() if l.startswith('FAILED')]
    return p.returncode, last, failed
def sha(b): return hashlib.sha256(b).hexdigest()
print('审查者复核变异；仓库 %s；头提交 %s' % (R, subprocess.run(['git', '-C', R, 'rev-parse', '--short=8', 'HEAD'], capture_output=True, text=True).stdout.strip()))
base = run_test(); print('基线 rc=%d %s' % base[:2])
n = {'KILLED': 0, 'SURVIVED': 0, 'ERROR': 0}
for name, rel, old, new in items():
    path = os.path.join(R, rel); snap = open(path, 'rb').read(); h0 = sha(snap)
    s = snap.decode('utf-8'); c = s.count(old)
    if c != 1:
        n['ERROR'] += 1; print('ERROR | %s | 锚点出现 %d 次 | %s' % (name, c, rel)); continue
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
    print('%s | %s | %s | %s | 变红的是：%s | %s | 还原后 sha256 %s' % (st, name, last, rel, ','.join(failed) or '—', t0, '一致' if h0 == h1 else '**不一致**'))
    assert h0 == h1
print('合计 %d 项：变红 %d，存活 %d，出错 %d' % (len(items()), n['KILLED'], n['SURVIVED'], n['ERROR']))
print('git status --porcelain：%r' % subprocess.run(['git', '-C', R, 'status', '--porcelain'], capture_output=True, text=True).stdout)
