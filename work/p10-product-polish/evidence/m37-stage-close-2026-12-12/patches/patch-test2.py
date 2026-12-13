#!/usr/bin/env python3
"""K-086 的守卫放宽范围（review46-1 的 B1、B2）：「复现」一节点到的别的脚本也查；写到按前后界算；B3 的说法改准。
用法：patch-test2.py（在 ba8a23b7 的测试文件上跑）"""
import io
p = "/tmp/bot-wt/r46/scripts/tests/evidence_readme_sources_test.py"; s = io.open(p, encoding="utf-8").read()
def rep(o, n):
    global s
    assert s.count(o) == 1, (o[:60], s.count(o))
    s = s.replace(o, n)
rep('''查什么：work/p10-product-polish/evidence 下每一页，patches/ 里名字是 mk*.py、ext-test*.py、verify-*.sh、bwrap-verify*.sh
的脚本里出现的每一个 /tmp/<名字>，都要在 README.md 的「复现」一节里找得到（没有「复现」一节的页，就查整个 README）。
mktemp 的模板（名字里带 XXXXXX）不算：那是脚本自己建的临时目录，不是要读的原件。脚本对原件有回退的页
（原件不在就只用树里入库的那一份），「复现」一节也要写到这些目录——读的人要知道哪些东西在树的外面。
别的脚本（build-*.sh 是当时的施工记录，accept-run.sh 是清单的驱动）不在内：README 不叫人重跑它们。
''', '''查什么：work/p10-product-polish/evidence 下每一页，要查的脚本是两类。一是 patches/ 里名字是 mk*.py、ext-test*.py、
verify-*.sh、bwrap-verify*.sh 的（重出这一页的脚本和核对脚本）；二是 README 的「复现」一节命令行里点到的别的脚本
（比如 accept-run.sh、rerun-*.sh；放在这一页 scripts/ 下的也算，比如 m8 的 eval-049.sh）。这些脚本里出现的每一个
/tmp/<名字>，都要在 README.md 的「复现」一节里找得到（没有「复现」一节的页，就查整个 README）。mktemp 的模板
（名字里带 XXXXXX）不算：那是脚本自己建的临时目录，不是要读的原件。脚本对原件有回退的页（原件不在就只用树里
入库的那一份），「复现」一节也要写到这些目录——读的人要知道哪些东西在树的外面。写没写到按名字的前后界算：
脚本读 /tmp/r3、README 只写了 /tmp/r32-run，不算写到。
查不到的两种，读的人自己留意：拼出来的路径（f"/tmp/{x}/…"、Path("/tmp") / x）看不见；脚本调到的别的脚本读什么
不追（传递依赖）——post-merge-*.sh 调的 accept-run.sh 写死了 /tmp/bot-demo-047，这一句要靠各页 README 自己写。
「复现」一节没有点到的脚本（build-*.sh 是当时的施工记录）不查。
''')
rep('''所以只记在 KNOWN_GAPS 里。表必须和树里实际缺的逐项一样：多一项、少一项都红——修好一页就从表里删掉那一行。
新写的页不在这张表里，漏写就是红。
''', '''所以只记在 KNOWN_GAPS 里。表必须和树里实际缺的逐项一样：多一项、少一项都红——修好一页就从表里删掉那一行。
新写的页不在这张表里，漏写就是红。
同一次只读审查（review46-1 的 B1、B2）指出第一版范围比这里原先写的窄：只认四类名字，「复现」一节点到的
accept-run.sh、rerun-*.sh 没人管；落成这一条守卫的 m37 自己的 k086-regen.sh 要读的三个目录就漏在「复现」外面，
守卫照样绿。第二个提交把范围放宽成上面这样：__SCOPE2__
''')
rep('''四页好好的被报成缺目录（H-286）；所以 headings() 先跳过围栏代码块，下面有一条测试专门钉这件事。
"""''', '''第一遍报出 13 页 73 处——整页误报的只有 m31，m26、m27、m28、m29、m30 另多报了 11 处，m33 没有多报（H-286、H-289）；
所以 headings() 先跳过围栏代码块，下面有一条测试专门钉这件事。
"""''')
rep('''TMP = re.compile(r"/tmp/([A-Za-z0-9_.+-]+)")
''', '''TMP = re.compile(r"/tmp/([A-Za-z0-9_.+-]+)")
# 「复现」一节的命令行里点到的别的脚本：patches/xxx.sh、scripts/xxx.py。
NAMED = re.compile(r"(?:patches|scripts)/([A-Za-z0-9_.-]+\\.(?:sh|py|mjs))")
''')
rep('''def page_scripts(page):
    patches = page / "patches"
    if not patches.is_dir():
        return []
    return sorted(p for p in patches.iterdir() if p.is_file() and SCRIPT.match(p.name))
''', '''def page_scripts(page):
    """这一页要查的脚本：patches/ 里名字对得上的，加上 README 的「复现」一节命令行里点到的别的脚本。"""
    patches = page / "patches"
    out = set(p for p in patches.iterdir() if p.is_file() and SCRIPT.match(p.name)) if patches.is_dir() else set()
    readme = page / "README.md"
    if readme.is_file():
        text = readme.read_text(encoding="utf-8", errors="replace")
        section = reproduce_section(text)
        for name in set(NAMED.findall(section if section is not None else text)):
            for sub in ("patches", "scripts"):
                if (page / sub / name).is_file():
                    out.add(page / sub / name)
    return sorted(out)


def written(top, where):
    """README 里写到 /tmp/<名字> 了没有：名字后面不能再接名字里能出现的字符（/tmp/r3 不算写到 /tmp/r32-run）。"""
    return re.search(r"/tmp/" + re.escape(top) + r"(?![A-Za-z0-9_.+-])", where) is not None
''')
rep('''    第一版把它们当成标题，一节在第一条注释处就断了，四页好好的被报成缺目录（第 45 轮写这条守卫时自己查出，H-286）。"""''',
    '''    第一版把它们当成标题，一节在第一条注释处就断了，m31 整页被误报、另有五页多报（H-286、H-289）。"""''')
rep('''    return {top: sorted(names) for top, names in sorted(dirs.items()) if "/tmp/" + top not in where}''',
    '''    return {top: sorted(names) for top, names in sorted(dirs.items()) if not written(top, where)}''')
rep('''    # 没有「复现」两个字的页：查整个 README
''', '''    # 「复现」一节点到的别的脚本也查：rerun-9.sh 不在四类名字里，命令行点到它，它读的目录就要写到
    (page / "patches" / "rerun-9.sh").write_text("bash /tmp/r77-src/run.sh\\n", encoding="utf-8")
    readme.write_text("# m99\\n\\n## 复现\\n\\npython3 patches/mk99.py .\\nbash patches/rerun-9.sh <检出>\\n", encoding="utf-8")
    assert undisclosed(page) == {"r99-run": ["mk99.py"], "r77-src": ["rerun-9.sh"]}
    text = readme.read_text(encoding="utf-8").replace("bash patches/rerun-9.sh <检出>", "bash patches/rerun-9.sh <检出>   # 要 /tmp/r77-src 在")
    readme.write_text(text, encoding="utf-8")
    assert undisclosed(page) == {}
    # 放在 scripts/ 下的也算（m8 的 eval-049.sh 就是）；build-*.sh 没被点到，不算
    (page / "scripts").mkdir()
    (page / "scripts" / "eval-99.sh").write_text("SRC=/tmp/bot-demo-099\\n", encoding="utf-8")
    readme.write_text("# m99\\n\\n## 复现\\n\\npython3 patches/mk99.py .\\nbash scripts/eval-99.sh\\n", encoding="utf-8")
    assert undisclosed(page) == {"r99-run": ["mk99.py"], "bot-demo-099": ["eval-99.sh"]}
    # 前后界：脚本读 /tmp/r3，README 只写了 /tmp/r32-run -> 没写到
    (page / "patches" / "mk99.py").write_text('R = "/tmp/r3/"\\nD = "/tmp/made-up.XXXXXX"\\n', encoding="utf-8")
    readme.write_text("# m99\\n\\n## 复现\\n\\n要 /tmp/r32-run 在。\\npython3 patches/mk99.py .\\n", encoding="utf-8")
    assert undisclosed(page) == {"r3": ["mk99.py"]}
    (page / "patches" / "mk99.py").write_text('R = "/tmp/r99-run/"\\nD = "/tmp/made-up.XXXXXX"\\n', encoding="utf-8")
    # 没有「复现」两个字的页：查整个 README
''')
io.open(p, "w", encoding="utf-8").write(s)
print("patch-test2 写回", s.count(chr(10)), "行")
