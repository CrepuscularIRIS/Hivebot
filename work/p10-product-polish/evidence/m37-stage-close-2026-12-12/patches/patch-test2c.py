#!/usr/bin/env python3
"""守卫第二版的后半（review46-1 的 B1）：注释行里提到的、通配的不算读；KNOWN_GAPS 补上「复现」点到的脚本读的目录。
用法：patch-test2c.py（接在 patch-test2.py、patch-test2b.py 后面）"""
import io
p = "/tmp/bot-wt/r46/scripts/tests/evidence_readme_sources_test.py"; s = io.open(p, encoding="utf-8").read()
def rep(o, n):
    global s
    assert s.count(o) == 1, (o[:60], s.count(o))
    s = s.replace(o, n)
rep('''def tmp_dirs(scripts):
    """脚本里写到的 /tmp 顶层目录 -> 出现在哪些脚本里。"""
    out = {}
    for script in scripts:
        for m in TMP.finditer(script.read_text(encoding="utf-8", errors="replace")):
            if "XXXXXX" in m.group(1):
                continue
            out.setdefault(m.group(1), set()).add(script.name)
    return out
''', '''def tmp_dirs(scripts):
    """脚本里写到的 /tmp 顶层目录 -> 出现在哪些脚本里。
    三种不算：注释行里提到的（说明文字，不是读）；通配的（/tmp/tmp.* 是数一数系统临时目录，不是某一个）；
    mktemp 的模板（名字里带 XXXXXX，脚本自己建的临时目录）。"""
    out = {}
    for script in scripts:
        for line in script.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lstrip().startswith("#"):
                continue
            for m in TMP.finditer(line):
                if "XXXXXX" in m.group(1) or line[m.end():m.end() + 1] in ("*", "?"):
                    continue
                out.setdefault(m.group(1), set()).add(script.name)
    return out
''')
rep('''        "dirs": ["r36-postmerge", "r36-run"],
        "why": "mk23.py 要读 /tmp/r36-postmerge/out，已经清掉",''',
    '''        "dirs": ["bot-demo-047", "r36-postmerge", "r36-run"],
        "why": "mk23.py 要读 /tmp/r36-postmerge/out，已经清掉；accept-run.sh 写死了 /tmp/bot-demo-047 下的 0.4.7 AppImage",''')
rep('''        "dirs": ["bot-r37-demo", "bot-r37-demo-d", "bot-r37-postmerge", "bot-r37-soak", "bot-r37-soak-f", "r32-run", "r37-review", "r37-run"],
        "why": "mk24.py 要读 /tmp/bot-r37-soak/soak-out、mk25.py 要读 /tmp/bot-r37-postmerge，都清掉了",''',
    '''        "dirs": ["bot-demo-047", "bot-r37-demo", "bot-r37-demo-d", "bot-r37-postmerge", "bot-r37-soak", "bot-r37-soak-f", "r32-run", "r37-review", "r37-run"],
        "why": "mk24.py 要读 /tmp/bot-r37-soak/soak-out、mk25.py 要读 /tmp/bot-r37-postmerge，都清掉了；accept-run.sh、demo-d.sh 写死了 /tmp/bot-demo-047",''')
rep('''        "dirs": ["bot-r37-postmerge", "bot-wt", "r32-run", "r37-run"],
        "why": "mk25.py 要读 /tmp/bot-r37-postmerge（清掉了）；mk25readme.py 直接跑报 IndexError",''',
    '''        "dirs": ["bot-demo-047", "bot-r37-postmerge", "bot-wt", "r32-run", "r37-run"],
        "why": "mk25.py 要读 /tmp/bot-r37-postmerge（清掉了）；mk25readme.py 直接跑报 IndexError；accept-run.sh 写死了 /tmp/bot-demo-047",''')
rep('''            "bot-r38t2-accept", "bot-wt", "r32-run", "r38-review2", "r38-review3", "r38-review4", "r38-review4-out",
            "r38-review5-out", "r38-review6-out", "r38-run",
        ],
        "why": "mk26.py 要读 /tmp/bot-r38-accept/summary.txt（清掉了）；mk26readme.py 本身有语法错、跑不起来；这一页二十几个脚本写到的运行目录大多不在了",''',
    '''            "bot-r38t2-accept", "bot-wt", "r32-run", "r37-run", "r38-review2", "r38-review3", "r38-review4", "r38-review4-out",
            "r38-review5-out", "r38-review6-out", "r38-run",
        ],
        "why": "mk26.py 要读 /tmp/bot-r38-accept/summary.txt（清掉了）；mk26readme.py 本身有语法错、跑不起来；这一页二十几个脚本写到的运行目录大多不在了；accept-run.sh、soak-b.sh 写死了 /tmp/bot-demo-047；rerun-3.sh 到 rerun-9.sh 读 /tmp/r37-run",''')
rep('''            "bot-r38k-soak", "bot-r38l-accept", "bot-r38n-accept", "bot-r38q-accept", "bot-r38q4-accept", "bot-r38t-accept",''',
    '''            "bot-demo-047", "bot-r38k-soak", "bot-r38l-accept", "bot-r38n-accept", "bot-r38q-accept", "bot-r38q4-accept", "bot-r38t-accept",''')
rep('''        "dirs": ["bot-r39-demo-local", "bot-r39-demo-pub", "bot-wt", "r32-run", "r39-review1", "r39-review2", "r39-review3", "r39-run"],
        "why": "mk28.py 要读 /tmp/r39-review1/review-1.md，已经清掉",''',
    '''        "dirs": ["bot-demo-047", "bot-r39-demo-local", "bot-r39-demo-pub", "bot-wt", "r32-run", "r39-review1", "r39-review2", "r39-review3", "r39-run"],
        "why": "mk28.py 要读 /tmp/r39-review1/review-1.md，已经清掉；demo39.sh 写死了 /tmp/bot-demo-047",''')
io.open(p, "w", encoding="utf-8").write(s); print("patch-test2c 写回", s.count(chr(10)), "行")
