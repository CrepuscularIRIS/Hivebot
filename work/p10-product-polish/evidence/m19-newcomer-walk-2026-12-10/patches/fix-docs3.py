#!/usr/bin/env python3
'''第 33 轮：补记 H-132（改名那一步没执行就重跑了测试）。¤ 代表反引号。'''
from pathlib import Path
REPO = Path('/tmp/bot-wt/r33')
bt = lambda s: s.replace('¤', chr(96))
def patch(rel, pairs):
    p = REPO / rel; s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        o, n = bt(old), bt(new); assert s.count(o) == 1, (rel, s.count(o), old[:40]); s = s.replace(o, n)
    p.write_text(s, encoding='utf-8'); print('ok', rel)
H = 'docs/product/AI-HALLUCINATION-LOG.md'
patch(H, [
    ('第 32 轮二十二条，第 33 轮三条；', '第 32 轮二十二条，第 33 轮四条；'),
    ('改完文档不回读 | 45 |', '改完文档不回读 | 46 |'),
])
lines = (REPO / H).read_text(encoding='utf-8').split('\n')
i = [k for k, ln in enumerate(lines) if ln.startswith('| H-131 |')]
assert len(i) == 1
lines.insert(i[0] + 1, bt('''| H-132 | 第 33 轮 | 工具误用 | 证据目录里有一个被仓库忽略的 ¤.log¤，要改名再入库。我把「从暂存区拿掉旧名 && 改名」写在一条命令里，前一半报错（它本来就没被 git 跟踪），改名那一半没有执行 | 我没有看这一步的输出，接着重生成清单、重跑了全量测试 | 回看输出里有 ¤fatal: pathspec¤，旧名的文件还在；测试跑了几秒就停掉重来 | 白起两次全量测试（各几秒），没有写出错的结论。防再犯：几步连着做时每一步都看结果；«A && B» 里 A 可能失败就拆开写 | work/LOG.md 第 33 轮 |'''))
(REPO / H).write_text('\n'.join(lines), encoding='utf-8')
patch('docs-public/RELEASE-NOTES.md', [
    ('AI 幻觉日志新增 H-129 到 H-131（共 131 条）——', 'AI 幻觉日志新增 H-129 到 H-132（共 132 条）——'),
    ('没在桌面安装上跑一遍看输出——都是第 18、19 轮写的时候没对着界面逐字核。',
     '没在桌面安装上跑一遍看输出——都是第 18、19 轮写的时候没对着界面逐字核。另有一次操作上的小差错：入库时给一个被仓库忽略的日志改名的那一步没有执行，就重跑了全量测试，回看输出才发现，重来一遍。'),
])
