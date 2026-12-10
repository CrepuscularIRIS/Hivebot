#!/usr/bin/env python3
'''审查者最后一眼的变异（1b39e0a1）：上一轮存活的 10 项按新原文重锚，另加针对新写句子的 9 项。只动 /tmp/bot-wt/r34-review，逐项按字节还原并核对 sha256。'''
import hashlib, os, subprocess, sys, time
R = '/tmp/bot-wt/r34-review'
T = 'scripts/dsbot-provision/README.md'
RA = 'README.md'; AC = 'docs/product/ACCEPTANCE.md'; RN = 'docs-public/RELEASE-NOTES.md'
KI = 'docs/product/KNOWN-ISSUES.md'; LG = 'work/LOG.md'
BT = chr(96); NL = chr(10); F = BT * 3
S8L = 'read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh'
def para(s, start):
    i = s.index(start); j = s.index(NL + NL, i)
    return s[i:j + 2]
def items():
    return [
    ('C1 根 README ① 删掉「（再跑这一行还是同样的错）」', RA, '改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）', '改用解包目录里的 AppRun 启动'),
    ('C3 教程第四次记录删掉「之后照排障表第一行用 AppRun 启动」', T, '（这台机器缺 FUSE），之后照排障表第一行用解包目录里的 ' + BT + 'AppRun' + BT + ' 启动。', '（这台机器缺 FUSE）。'),
    ('C6 方法 B 删掉「顺序不能反…」整句提醒', T, '。顺序不能反：命令还没回车就把 key 粘进去，key 会留在命令行上——屏幕上看得见，回车后被当成命令执行，还会进 shell 历史（一行、两行都一样）', ''),
    ('C7 方法 B 说明去掉「回车、等光标换到下一行」', T, '先只运行下面这一行并**回车**，等光标换到下一行（没有任何提示、也不回显）再粘 key、再回车', '先只运行下面这一行，再粘 key、再回车'),
    ('C8 方法 B 删掉「缺 FUSE 的机器改用 AppRun」', T, '（下面是装了 FUSE 的机器的写法；缺 FUSE 的机器改用解包目录里的 ' + BT + 'AppRun' + BT + '，见排障表第一行）', ''),
    ('C9 第 8 步删掉整段说明', T, lambda s: para(s, '这一行要整行一起粘'), ''),
    ('C10 ACCEPTANCE §2 删掉「唯一没走成的命令是第 1 步 ①…」', AC, '；唯一没走成的命令是第 1 步 ① 的直接运行 AppImage（这台机器缺 FUSE，排障表第一行指了路，之后用的都是解包目录里的 ' + BT + 'AppRun' + BT + '）。', '。'),
    ('C11 ACCEPTANCE AC-1 行删掉「教程第 1 步 ① 的直接运行 AppImage 因缺 FUSE 没走成…」', AC, '；教程第 1 步 ① 的直接运行 AppImage 因缺 FUSE 没走成，之后用的是解包目录里的 ' + BT + 'AppRun' + BT, ''),
    ('C12 RELEASE-NOTES 删掉「直接运行 AppImage 这条路这一遍也没有走成」', RN, '直接运行 AppImage 这条路这一遍也没有走成（缺 FUSE）。', ''),
    ('C18 第 8 步代码块的标记 bash 改成 sh', T, F + 'bash' + NL + S8L, F + 'sh' + NL + S8L),
    ('D1 第 8 步删掉「写成一行而不是两行，是因为…」整句', T, '写成一行而不是两行，是因为内容一个键一个键地送到终端时（有的终端或远程连接是这样，不是整块粘进来），两行会让 ' + BT + 'read' + BT + ' 把第二行（脚本那一行）当成 key，接着 key 被当成命令执行，检查脚本根本不会运行；一行没有这个毛病。', ''),
    ('D2 第 8 步删掉「别的终端和 bash 版本没有试」', T, '；别的终端和 bash 版本没有试', ''),
    ('D3 第 8 步「bash 5.2.21」改成「bash 5.1.16」', T, '在伪终端里用 bash 5.2.21 把这几种情况都试过', '在伪终端里用 bash 5.1.16 把这几种情况都试过'),
    ('D4 方法 B 删掉「顺序不能反：」', T, '顺序不能反：', ''),
    ('D5 K-062 那一行删掉「会进 shell 历史」', KI, '），会进 shell 历史；2026-12-10 之前这一条还标着', '）；2026-12-10 之前这一条还标着'),
    ('D7 ACCEPTANCE「它们读文档」改回「它读文档」', AC, '它们读文档、点界面都靠工具', '它读文档、点界面都靠工具'),
    ('D9 RELEASE-NOTES 标题删掉「（有的只改了一部分）」', RN, '（有的只改了一部分）', ''),
    ('D10 ACCEPTANCE 删掉「（第 4、10 条只改了一部分）」', AC, '（第 4、10 条只改了一部分）', ''),
    ('D11 教程第四次记录「第 1 步 ①」改回「一键块 ①」', T, '唯一没走成的命令是第 1 步 ① 的直接运行 AppImage', '唯一没走成的命令是一键块 ① 的直接运行 AppImage'),
    ('D12 ACCEPTANCE「两个新人那两遍都是按进程号结束进程」改回「新人那一遍是」', AC, '两个新人那两遍都是按进程号结束进程', '新人那一遍是按进程号结束进程'),
    ('D13 work/LOG.md「第 1 步 ①」改回「一键块 ① 直接运行」', LG, '唯一没走成的命令是第 1 步 ① 的直接运行 AppImage', '唯一没走成的命令是一键块 ① 直接运行 AppImage'),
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
print('审查者最后一眼的变异；仓库 %s；头提交 %s' % (R, subprocess.run(['git', '-C', R, 'rev-parse', '--short=8', 'HEAD'], capture_output=True, text=True).stdout.strip()))
base = run_test(); print('基线 rc=%d %s' % base[:2])
n = {'KILLED': 0, 'SURVIVED': 0, 'ERROR': 0}
for name, rel, old, new in items():
    path = os.path.join(R, rel); snap = open(path, 'rb').read(); h0 = sha(snap)
    s = snap.decode('utf-8')
    if callable(old): old = old(s)
    c = s.count(old)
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
