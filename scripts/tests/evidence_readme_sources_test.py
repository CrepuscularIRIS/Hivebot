r"""证据页的入库脚本里写到的 /tmp 目录，README 的「复现」一节必须写到（p10 第 45 轮补；K-086）。

背景：证据页的 patches/ 里，重出这一页的脚本（mk*.py）和核对脚本（verify-*.sh、ext-test.py、bwrap-verify.sh）
会读 /tmp 下运行目录里的原件。出过两次：m35 的 mk35.py 读 /tmp/r39-run、/tmp/r38-run（PR #78 复查的 M3，H-272），
m36 的 mk36.py 读自己那一笔的脚本所在的 /tmp/r44-run（PR #79 只读审查的 N1，H-278）。两次都是 README 的「复现」
一节没把这些目录写全，运行目录清掉之后，照「复现」做的人在干净检出里一跑核对脚本就失败——H-272 的防再犯只写在纸上，
一个小时内又犯，所以落成工具。

查什么：work/p10-product-polish/evidence 下每一页，要查的脚本是两类。一是 patches/ 里名字是 mk*.py、ext-test*.py、
verify-*.sh、bwrap-verify*.sh 的（重出这一页的脚本和核对脚本）；二是 README 的「复现」一节命令行里点到的别的脚本
（比如 accept-run.sh、rerun-*.sh；带 patches/、scripts/ 前缀的写法和只写文件名的都算，文件要在这一页的这两个目录下，
比如 m8 的 scripts/eval-049.sh）。这些脚本里出现的每一个
/tmp/<名字>，都要在 README.md 的「复现」一节里找得到（没有「复现」一节的页，就查整个 README）。mktemp 的模板
（名字里带 XXXXXX）不算：那是脚本自己建的临时目录，不是要读的原件。脚本对原件有回退的页（原件不在就只用树里
入库的那一份），「复现」一节也要写到这些目录——读的人要知道哪些东西在树的外面。写没写到按名字的前后界算：
脚本读 /tmp/r3、README 只写了 /tmp/r32-run，不算写到。
查不到的两种，读的人自己留意：拼出来的路径（f"/tmp/{x}/…"、Path("/tmp") / x）看不见；脚本调到的别的脚本读什么
不追（传递依赖）——post-merge-*.sh 调的 accept-run.sh 写死了 /tmp/bot-demo-047，这一句要靠各页 README 自己写。
「复现」一节没有点到的脚本（build-*.sh 是当时的施工记录）不查。

第 45 轮落成这条的时候，树里 12 页红、共 58 处。能补的六页当场补齐（m29、m30、m32、m33、m34 经各自的 mk 脚本重出；
m20 的 README 不是脚本生成的，手补一句）；
m23 到 m28 六页补不了：README 是各自的 mk 脚本生成的，而重出要读的原件已经清掉（old-gen-probe.sh 的输出在 m37 里），
所以只记在 KNOWN_GAPS 里。表必须和树里实际缺的逐项一样：多一项、少一项都红——修好一页就从表里删掉那一行。
新写的页不在这张表里，漏写就是红（「复现」里带目录前缀点到的、只写文件名点到的脚本都算）。
同一次只读审查（review46-1 的 B1、B2）指出第一版范围比这里原先写的窄：只认四类名字，「复现」一节点到的
accept-run.sh、rerun-*.sh 没人管；落成这一条守卫的 m37 自己的 k086-regen.sh 要读的三个目录就漏在「复现」外面，
守卫照样绿。第二个提交把范围放宽成上面这样：要查的页从 16 页变成 33 页；第二版的测试放到第一个提交的树上跑是
2 failed、3 passed（10 页 58 处），补四页、表里六页加上新缺的目录之后 6 页 53 处。复查（review46-2 的 C7）又补了
一条：只写文件名点到的脚本也算（第一版放宽只认带 patches/、scripts/ 前缀的写法）。

写这条守卫时自己出的错：第一版把代码块里以井号开头的注释行当成标题，「复现」一节在第一条注释处就断了，
第一遍报出 13 页 73 处——整页误报的只有 m31，m26、m27、m28、m29、m30 另多报了 11 处，m33 没有多报（H-286、H-289）；
所以 headings() 先跳过围栏代码块，下面有一条测试专门钉这件事。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "work" / "p10-product-polish" / "evidence"
# 重出这一页的脚本和核对脚本。
SCRIPT = re.compile(r"^(mk[a-z0-9-]*\.py|ext-test[a-z0-9-]*\.py|verify-[a-z0-9-]+\.sh|bwrap-verify[a-z0-9-]*\.sh)$")
TMP = re.compile(r"/tmp/([A-Za-z0-9_.+-]+)")
# 「复现」一节的命令行里点到的别的脚本：带 patches/、scripts/ 前缀的写法，和只写文件名的（文件要在这一页的这两个目录下）。
NAMED = re.compile(r"(?:patches|scripts)/([A-Za-z0-9_.-]+\.(?:sh|py|mjs))")
BARE = re.compile(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_.-]+\.(?:sh|py|mjs))(?![A-Za-z0-9_./-])")
HEADING = re.compile(r"^(#+) (.*)$")

# 规矩之前写的页：目录名 -> {"dirs": 「复现」一节没写到的 /tmp 目录, "why": 为什么现在补不了}。
# 为什么补不了（第 45 轮逐个只比对跑过，原件的运行目录已经清掉）：README 是 mk 脚本生成的，脚本重不出来。
KNOWN_GAPS = {
    "m23-post-merge-regression-2026-12-11": {
        "dirs": ["bot-demo-047", "r36-postmerge", "r36-run"],
        "why": "mk23.py 要读 /tmp/r36-postmerge/out，已经清掉；accept-run.sh 写死了 /tmp/bot-demo-047 下的 0.4.7 AppImage",
    },
    "m24-criteria-residue-2026-12-11": {
        "dirs": ["bot-demo-047", "bot-r37-demo", "bot-r37-demo-d", "bot-r37-postmerge", "bot-r37-soak", "bot-r37-soak-f", "r32-run", "r37-review", "r37-run"],
        "why": "mk24.py 要读 /tmp/bot-r37-soak/soak-out、mk25.py 要读 /tmp/bot-r37-postmerge，都清掉了；accept-run.sh、demo-d.sh 写死了 /tmp/bot-demo-047",
    },
    "m25-post-merge-regression-2026-12-11": {
        "dirs": ["bot-demo-047", "bot-r37-postmerge", "bot-wt", "r32-run", "r37-run"],
        "why": "mk25.py 要读 /tmp/bot-r37-postmerge（清掉了）；mk25readme.py 直接跑报 IndexError；accept-run.sh 写死了 /tmp/bot-demo-047",
    },
    "m26-clone-source-2026-12-11": {
        "dirs": [
            "bot-r38-accept", "bot-r38-postmerge", "bot-r38-soak", "bot-r38i-accept", "bot-r38i-soak", "bot-r38k-accept",
            "bot-demo-047", "bot-r38k-soak", "bot-r38l-accept", "bot-r38n-accept", "bot-r38q-accept", "bot-r38q4-accept", "bot-r38t-accept",
            "bot-r38t2-accept", "bot-wt", "r32-run", "r37-run", "r38-review2", "r38-review3", "r38-review4", "r38-review4-out",
            "r38-review5-out", "r38-review6-out", "r38-run",
        ],
        "why": "mk26.py 要读 /tmp/bot-r38-accept/summary.txt（清掉了）；mk26readme.py 本身有语法错、跑不起来；这一页二十几个脚本写到的运行目录大多不在了；accept-run.sh、soak-b.sh 写死了 /tmp/bot-demo-047；rerun-3.sh 到 rerun-9.sh 读 /tmp/r37-run",
    },
    "m27-post-merge-regression-2026-12-11": {
        "dirs": ["bot-r38-postmerge", "bot-wt", "r32-run"],
        "why": "mk27.py 要读 /tmp/bot-r38-postmerge（清掉了）；mk27readme.py 直接跑报 IndexError",
    },
    "m28-post-merge-71-2026-12-12": {
        "dirs": ["bot-demo-047", "bot-r39-demo-local", "bot-r39-demo-pub", "bot-wt", "r32-run", "r39-review1", "r39-review2", "r39-review3", "r39-run"],
        "why": "mk28.py 要读 /tmp/r39-review1/review-1.md，已经清掉；demo39.sh 写死了 /tmp/bot-demo-047",
    },
}


def page_scripts(page):
    """这一页要查的脚本：patches/ 里名字对得上的，加上 README 的「复现」一节命令行里点到的别的脚本。"""
    patches = page / "patches"
    out = set(p for p in patches.iterdir() if p.is_file() and SCRIPT.match(p.name)) if patches.is_dir() else set()
    readme = page / "README.md"
    if readme.is_file():
        text = readme.read_text(encoding="utf-8", errors="replace")
        section = reproduce_section(text)
        for name in set(NAMED.findall(section if section is not None else text)) | set(BARE.findall(section if section is not None else text)):
            for sub in ("patches", "scripts"):
                if (page / sub / name).is_file():
                    out.add(page / sub / name)
    return sorted(out)


def written(top, where):
    """README 里写到 /tmp/<名字> 了没有：名字后面不能再接名字里能出现的字符（/tmp/r3 不算写到 /tmp/r32-run）。"""
    return re.search(r"/tmp/" + re.escape(top) + r"(?![A-Za-z0-9_.+-])", where) is not None


def pages_with_scripts(evidence):
    return sorted(p for p in evidence.iterdir() if p.is_dir() and page_scripts(p))


def tmp_dirs(scripts):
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


def headings(lines):
    """围栏代码块外面的标题：产出 (行号, 级别, 标题文字)。代码块里以井号开头的注释行不是标题——
    「复现」一节的命令块里到处是「# 回测（…输出写 /tmp/r39-run/postmerge72）」这样的注释，
    第一版把它们当成标题，一节在第一条注释处就断了，m31 整页被误报、另有五页多报（H-286、H-289）。"""
    fenced = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith(chr(96) * 3):
            fenced = not fenced
            continue
        if fenced:
            continue
        m = HEADING.match(line)
        if m:
            yield i, len(m.group(1)), m.group(2)


def reproduce_section(readme_text):
    """「复现」一节的文字（从标题行到下一个同级或更高级的标题之前）；没有这一节返回 None。"""
    lines = readme_text.splitlines()
    found = [(i, level) for i, level, title in headings(lines) if "复现" in title]
    if not found:
        return None
    start, level = found[0]
    end = next((i for i, lvl, _ in headings(lines) if i > start and lvl <= level), len(lines))
    return "\n".join(lines[start:end])


def undisclosed(page):
    """这一页的脚本写到、README 没写到的 /tmp 目录 -> 出现在哪些脚本里。没有 README 的页，脚本写到的全算。"""
    scripts = page_scripts(page)
    if not scripts:
        return {}
    readme = page / "README.md"
    where = readme.read_text(encoding="utf-8", errors="replace") if readme.is_file() else ""
    section = reproduce_section(where)
    if section is not None:
        where = section
    dirs = tmp_dirs(scripts)
    return {top: sorted(names) for top, names in sorted(dirs.items()) if not written(top, where)}


def gaps(evidence=EVIDENCE):
    """每一页没写到的目录（只列有缺的页）。"""
    return {page.name: undisclosed(page) for page in pages_with_scripts(evidence) if undisclosed(page)}


def test_there_are_pages_to_check():
    # 第 45 轮落成时是 15 页：m20、m23 到 m36。
    assert len(pages_with_scripts(EVIDENCE)) >= 15, len(pages_with_scripts(EVIDENCE))


def test_scripts_read_tmp_dirs_and_the_newest_pages_disclose_them():
    # 规矩是从 m35 起守住的：这两页自己出过错，它们的「复现」一节把脚本读的目录都写到了。
    for name in ("m35-post-merge-77-2026-12-12", "m36-post-merge-78-2026-12-12"):
        assert tmp_dirs(page_scripts(EVIDENCE / name)), name
        assert undisclosed(EVIDENCE / name) == {}, (name, undisclosed(EVIDENCE / name))


def test_every_tmp_dir_the_page_scripts_name_is_written_in_the_reproduce_section():
    unexpected = {name: g for name, g in gaps().items() if name not in KNOWN_GAPS}
    assert unexpected == {}, "这些页的脚本写到了 /tmp 目录，README 的「复现」一节没写到：" + repr(unexpected)


def test_known_gaps_match_the_tree_exactly():
    got = gaps()
    stale = []
    for name, entry in KNOWN_GAPS.items():
        assert entry.get("why"), (name, "表里每一行都要写为什么现在补不了")
        if sorted(got.get(name, {})) != sorted(entry["dirs"]):
            stale.append((name, "表里写的是 " + repr(sorted(entry["dirs"])) + "，树里实际缺的是 " + repr(sorted(got.get(name, {})))))
    assert stale == [], stale


def test_checker_on_a_made_up_page(tmp_path):
    # 查法本身要先证明会红：造一页，脚本写到 /tmp/r99-run，README 不写 -> 报出来；写到「复现」一节 -> 不报；
    # 只写在别的章节 -> 照样报；mktemp 模板、不在名单里的脚本 -> 不报。
    page = tmp_path / "evidence" / "m99-made-up-2026-12-12"
    (page / "patches").mkdir(parents=True)
    (page / "patches" / "mk99.py").write_text('R = "/tmp/r99-run/"\nD = "/tmp/made-up.XXXXXX"\n', encoding="utf-8")
    (page / "patches" / "build-99.sh").write_text("python3 /tmp/r32-run/mksums.py .\n", encoding="utf-8")
    readme = page / "README.md"
    readme.write_text("# m99\n\n## 第 1 节\n\n原件在 /tmp/r99-run。\n\n## 复现\n\npython3 patches/mk99.py .\n", encoding="utf-8")
    assert undisclosed(page) == {"r99-run": ["mk99.py"]}
    assert page_scripts(page) == [page / "patches" / "mk99.py"]
    assert reproduce_section(readme.read_text(encoding="utf-8")).splitlines()[0] == "## 复现"
    text = readme.read_text(encoding="utf-8").replace("python3 patches/mk99.py .", "python3 patches/mk99.py .   # 要 /tmp/r99-run 在")
    readme.write_text(text, encoding="utf-8")
    assert undisclosed(page) == {}
    # 「复现」一节里再套一个小标题：小标题下面还是这一节
    text = readme.read_text(encoding="utf-8").replace("# 要 /tmp/r99-run 在", "# 要 /tmp/r99-run 在\n### 细节\n\n/tmp/made-up.XXXXXX 是脚本自己建的")
    readme.write_text(text, encoding="utf-8")
    assert undisclosed(page) == {}
    # 代码块里的井号注释行不是标题：目录写在「复现」一节命令块的注释里，算写到了；一节也不在注释处断掉
    readme.write_text(
        "# m99\n\n## 复现\n\n" + chr(96) * 3 + "bash\n# 回测（输出写 /tmp/r99-run/postmerge99）\npython3 patches/mk99.py .\n" + chr(96) * 3 + "\n\n## 只读审查\n\n原件早就不在了。\n",
        encoding="utf-8",
    )
    assert undisclosed(page) == {}
    # 目录只写在「复现」之后的章节里 -> 不算
    readme.write_text("# m99\n\n## 复现\n\n" + chr(96) * 3 + "bash\npython3 patches/mk99.py .\n" + chr(96) * 3 + "\n\n## 只读审查\n\n要 /tmp/r99-run 在。\n", encoding="utf-8")
    assert undisclosed(page) == {"r99-run": ["mk99.py"]}
    # 「复现」一节点到的别的脚本也查：rerun-9.sh 不在四类名字里，命令行点到它，它读的目录就要写到
    (page / "patches" / "rerun-9.sh").write_text("bash /tmp/r77-src/run.sh\n", encoding="utf-8")
    readme.write_text("# m99\n\n## 复现\n\npython3 patches/mk99.py .   # 要 /tmp/r99-run 在\nbash patches/rerun-9.sh <检出>\n", encoding="utf-8")
    assert undisclosed(page) == {"r77-src": ["rerun-9.sh"]}
    text = readme.read_text(encoding="utf-8").replace("bash patches/rerun-9.sh <检出>", "bash patches/rerun-9.sh <检出>   # 要 /tmp/r77-src 在")
    readme.write_text(text, encoding="utf-8")
    assert undisclosed(page) == {}
    # 放在 scripts/ 下的也算（m8 的 eval-049.sh 就是）；build-*.sh 没被点到，不算
    (page / "scripts").mkdir()
    (page / "scripts" / "eval-99.sh").write_text("SRC=/tmp/bot-demo-099\n", encoding="utf-8")
    readme.write_text("# m99\n\n## 复现\n\npython3 patches/mk99.py .   # 要 /tmp/r99-run 在\nbash scripts/eval-99.sh\n", encoding="utf-8")
    assert undisclosed(page) == {"bot-demo-099": ["eval-99.sh"]}
    # 前后界：脚本读 /tmp/r3，README 只写了 /tmp/r32-run -> 没写到
    (page / "patches" / "mk99.py").write_text('R = "/tmp/r3/"\nD = "/tmp/made-up.XXXXXX"\n', encoding="utf-8")
    readme.write_text("# m99\n\n## 复现\n\n要 /tmp/r32-run 在。\npython3 patches/mk99.py .\n", encoding="utf-8")
    assert undisclosed(page) == {"r3": ["mk99.py"]}
    (page / "patches" / "mk99.py").write_text('R = "/tmp/r99-run/"\nD = "/tmp/made-up.XXXXXX"\n', encoding="utf-8")
    # 只写文件名点到的脚本也算（复查 review46-2 的 C7）：eval-99.sh 在这一页的 scripts/ 下；rerun-9.sh 没被点到，不算
    readme.write_text("# m99\n\n## 复现\n\npython3 mk99.py .   # 要 /tmp/r99-run 在\nbash eval-99.sh\n", encoding="utf-8")
    assert undisclosed(page) == {"bot-demo-099": ["eval-99.sh"]}
    # 没有「复现」两个字的页：查整个 README
    readme.write_text("# m99\n\n没有「复现」两个字的页：查整个 README。原件在 /tmp/r99-run。\n", encoding="utf-8")
    assert undisclosed(page) == {}
    readme.write_text("# m99\n\n什么都没写。\n", encoding="utf-8")
    assert undisclosed(page) == {"r99-run": ["mk99.py"]}
