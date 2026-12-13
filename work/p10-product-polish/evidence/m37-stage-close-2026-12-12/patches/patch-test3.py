#!/usr/bin/env python3
"""K-086 的守卫第三次改（第三个提交；复查 review46-2 的 C3、C7）：说明里的占位填上；裸名字点到的脚本也算；造假页的那条测试加一步。"""
import io
p = "/tmp/bot-wt/r46/scripts/tests/evidence_readme_sources_test.py"; s = io.open(p, encoding="utf-8").read()
def rep(o, n):
    global s
    assert s.count(o) == 1, (o[:60], s.count(o))
    s = s.replace(o, n)
rep(r'''# 「复现」一节的命令行里点到的别的脚本：patches/xxx.sh、scripts/xxx.py。
NAMED = re.compile(r"(?:patches|scripts)/([A-Za-z0-9_.-]+\.(?:sh|py|mjs))")
''', r'''# 「复现」一节的命令行里点到的别的脚本：带 patches/、scripts/ 前缀的写法，和只写文件名的（文件要在这一页的这两个目录下）。
NAMED = re.compile(r"(?:patches|scripts)/([A-Za-z0-9_.-]+\.(?:sh|py|mjs))")
BARE = re.compile(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_.-]+\.(?:sh|py|mjs))(?![A-Za-z0-9_./-])")
''')
rep('''        for name in set(NAMED.findall(section if section is not None else text)):''',
    '''        for name in set(NAMED.findall(section if section is not None else text)) | set(BARE.findall(section if section is not None else text)):''')
rep('''新写的页不在这张表里，漏写就是红。
''', '''新写的页不在这张表里，漏写就是红（「复现」里带目录前缀点到的、只写文件名点到的脚本都算）。
''')
rep('''守卫照样绿。第二个提交把范围放宽成上面这样：__SCOPE2__
''', '''守卫照样绿。第二个提交把范围放宽成上面这样：要查的页从 16 页变成 33 页；第二版的测试放到第一个提交的树上跑是
2 failed、3 passed（10 页 58 处），补四页、表里六页加上新缺的目录之后 6 页 53 处。复查（review46-2 的 C7）又补了
一条：只写文件名点到的脚本也算（第一版放宽只认带 patches/、scripts/ 前缀的写法）。
''')
rep('''（比如 accept-run.sh、rerun-*.sh；放在这一页 scripts/ 下的也算，比如 m8 的 eval-049.sh）。这些脚本里出现的每一个''',
    '''（比如 accept-run.sh、rerun-*.sh；带 patches/、scripts/ 前缀的写法和只写文件名的都算，文件要在这一页的这两个目录下，
比如 m8 的 scripts/eval-049.sh）。这些脚本里出现的每一个''')
rep('''    (page / "patches" / "mk99.py").write_text('R = "/tmp/r99-run/"\\nD = "/tmp/made-up.XXXXXX"\\n', encoding="utf-8")
    # 没有「复现」两个字的页：查整个 README
''', '''    (page / "patches" / "mk99.py").write_text('R = "/tmp/r99-run/"\\nD = "/tmp/made-up.XXXXXX"\\n', encoding="utf-8")
    # 只写文件名点到的脚本也算（复查 review46-2 的 C7）：eval-99.sh 在这一页的 scripts/ 下；rerun-9.sh 没被点到，不算
    readme.write_text("# m99\\n\\n## 复现\\n\\npython3 mk99.py .   # 要 /tmp/r99-run 在\\nbash eval-99.sh\\n", encoding="utf-8")
    assert undisclosed(page) == {"bot-demo-099": ["eval-99.sh"]}
    # 没有「复现」两个字的页：查整个 README
''')
io.open(p, "w", encoding="utf-8").write(s)
assert "__SCOPE2__" not in s and "BARE = re.compile" in s
print("patch-test3 写回", s.count(chr(10)), "行")
