#!/usr/bin/env python3
"""m28 入库，并写这一页的 README。用法：mk28.py <仓库> [--write]
收进来（原样拷贝；已经有了且内容相同就不动，不同就报错，除非带 --write）：
  /tmp/r38-run/postmerge71/pytest-main.txt、model-check-main.txt -> 本目录
  /tmp/r38-run/post-merge71.sh、/tmp/r39-run/mk28.py、docs-r39a.py、verify-r39.sh -> patches/
README 里的数从那两份输出和 git 里读，不手写；文件数数本目录里除 README.md 和 SHA256SUMS 之外的文件（定稿时现算）。
不带 --write：只报会不会动；这一页已经有了的话，再和重出来的一份逐字节比。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
NL = chr(10); BT = chr(96); FENCE = BT * 3
REL = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12"
D = R + "/" + REL + "/"
MERGE, BASE, REVIEWED = "1f3f874c", "5b536066", "9cc786c8"
SRC = [("pytest-main.txt", "/tmp/r38-run/postmerge71/pytest-main.txt"),
       ("model-check-main.txt", "/tmp/r38-run/postmerge71/model-check-main.txt"),
       ("patches/post-merge71.sh", "/tmp/r38-run/post-merge71.sh"),
       ("patches/mk28.py", "/tmp/r39-run/mk28.py"),
       ("patches/docs-r39a.py", "/tmp/r39-run/docs-r39a.py"),
       ("patches/verify-r39.sh", "/tmp/r39-run/verify-r39.sh")]
def g(*a): return subprocess.check_output(["git", "-C", R] + list(a)).decode("utf-8").strip()
moved = 0
for rel, src in SRC:
    new = open(src, "rb").read()
    dst = D + rel
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    old = open(dst, "rb").read() if os.path.exists(dst) else None
    if old == new:
        print("相同  " + rel)
        continue
    assert old is None or WRITE, rel + " 已经有了、内容不同；确认要换就带 --write"
    print(("收进  " if old is None else "换掉  ") + rel + ("" if WRITE else "（没带 --write，没动）"))
    if WRITE:
        open(dst, "wb").write(new)
        moved += 1

pt = io.open(D + "pytest-main.txt", encoding="utf-8").read()
mc = io.open(D + "model-check-main.txt", encoding="utf-8").read()
PYSUM = re.search("[0-9]+ passed, [0-9]+ subtests passed in [0-9.]+s [(][0-9:]+[)]", pt).group(0)
PYRC = re.search("pytest rc=([0-9]+)", pt).group(1)
MCSUM = re.search("pass=[0-9]+ fail=[0-9]+", mc).group(0)
MCRC = re.search("model_check rc=([0-9]+)", mc).group(1)
T0 = re.search("[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9:]{8}", pt).group(0)
T1 = re.search("[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9:]{8}", mc).group(0)
LOAD = re.search("负载 ([0-9.]+ [0-9.]+ [0-9.]+)", pt).group(1)
assert pt.split(NL)[0].startswith("# 主工作区 main " + MERGE) and mc.split(NL)[0].startswith("# 主工作区 main " + MERGE), "两份输出不是在这个合并提交上跑的"
SAME_TREE = g("rev-parse", MERGE + "^{tree}") == g("rev-parse", REVIEWED + "^{tree}")
DIFF = g("diff", "--stat", BASE + ".." + MERGE, "--", "scripts", "app")
NCOM = int(g("rev-list", "--count", BASE + ".." + MERGE))
WHEN = g("log", "-1", "--format=%cI", MERGE)
from datetime import datetime
from zoneinfo import ZoneInfo
WHEN_NY = datetime.fromisoformat(WHEN).astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M:%S")
assert SAME_TREE and DIFF == "", ("合并提交的树应该和被审的提交相同，scripts/ 和 app/ 应该没动", SAME_TREE, DIFF)
assert PYRC == "0" and MCRC == "0" and MCSUM == "pass=15 fail=0", (PYRC, MCRC, MCSUM)
M26 = BT + "work/p10-product-polish/evidence/m26-clone-source-2026-12-11" + BT
M27 = BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11" + BT
DESC = {"post-merge71.sh": "回测的驱动", "mk28.py": "入库和写这一页", "docs-r39a.py": "第十二次复核之后改八个文档的脚本",
        "verify-r39.sh": "核对 docs-r39a.py 的四条路", "msg-r39a.txt": "这一笔的提交说明"}
have = sorted(x for x in os.listdir(D + "patches") if x in DESC)
extra = sorted(x for x in os.listdir(D + "patches") if x not in DESC)
assert not extra, ("patches/ 里有这一页没说的文件", extra)
L = []
A = L.append
A("# m28 · PR #71（第 38 轮的日志）合并之后：主工作区的全量和 model_check（" + T0[:10] + " " + T0[11:] + "–" + T1[11:] + "，main " + BT + MERGE + BT + "）")
A("")
A("**一句话结论**：" + PYSUM + "，model_check " + MCSUM + "。PR #71 只收证据和文档（合并提交的树和被审的 " + BT + REVIEWED + BT + " 相同；" + BT + "scripts/" + BT + "、" + BT + "app/" + BT + " 相对 PR #70 的合并提交 " + BT + BASE + BT + " 一个字节没动），所以入库的验收清单、20 单元、演示 3 遍没有重跑。这些数是作者跑的；这一页、改文档用的脚本和它改的八个文件，记到这里的时候还没有请复核。")
A("")
A("## 怎么做的")
A("")
A("| 项 | 内容 |")
A("|---|---|")
A("| 被测 | main 的合并提交 " + BT + MERGE + BT + "（PR #71；" + BASE + " 之后 " + str(NCOM) + " 个提交，含合并提交；提交时刻 " + WHEN + "，美东时间 " + WHEN_NY + "） |")
A("| 在哪跑 | 主工作区 /home/lingxufeng/bot，带着另一个会话没提交的改动（CLAUDE.md、work/LOG.md、PLAN.md），不是干净检出 |")
A("| 驱动 | " + BT + "patches/post-merge71.sh " + MERGE + BT + "：先确认主工作区在这个提交上，去掉 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR，跑全量 pytest，再跑 " + BT + "scripts/tests/model_check_test.sh" + BT + " |")
A("| 时间 | " + T0[11:] + "–" + T1[11:] + "（美东时间，机器本地时钟）；全量起跑时负载 " + LOAD + " |")
A("| 为什么只跑这两样 | " + BT + "git diff --stat " + BASE + ".." + MERGE + " -- scripts app" + BT + " 是空的，合并提交的树和 " + BT + REVIEWED + BT + " 的相同（mk28.py 每次都重新核这两条） |")
A("")
A("## 结果")
A("")
for l in pt.split(NL):
    if l.startswith("# ") or "passed" in l or l.startswith("pytest rc="):
        A("> " + l)
for l in mc.split(NL):
    if l.startswith("# ") or l.startswith("pass=") or l.startswith("model_check rc="):
        A("> " + l)
A("")
A("## 这一页还收了什么")
A("")
A("第十二次复核（review-r38f，在 " + BT + REVIEWED + BT + " 上；通过，必改 0 条、不阻塞 2 条）的结论和任务书入在 m27 的 " + BT + "reviews/" + BT + "（recheck-12.md、recheck12-prompt.md）。它指出的两处小地方由 " + BT + "patches/docs-r39a.py" + BT + " 改：m26 的 README 文件表里一行的范围；另一处（PR 正文里的引文）改在 PR #71 的正文里，不占提交。" + BT + "docs-r39a.py" + BT + " 一共动八个文档：m27 的 README（叠上第十二次那段）、m26 的 README、work/LOG.md、AI 幻觉日志、更新说明、验收表、已知缺陷、PLAN。" + BT + "patches/verify-r39.sh" + BT + " 核对它：八个文档分别换成 d70740c8、69bdfc30、53a39d86、9cc786c8 的状态各跑一遍，产物逐字节相同；从 d70740c8 的状态带 --strict-first 起跑，第一遍不许出现「已有」。")
A("")
A("## 只读审查")
A("")
A("第十二次复核的结论在 m27 的 " + BT + "reviews/recheck-12.md" + BT + "。这一页、" + BT + "docs-r39a.py" + BT + " 和它改的八个文件还没有请复核。")
A("")
A("## 没做的")
A("")
A("- 入库的验收清单、20 单元、演示 3 遍没有重跑：判据脚本和被测产品都没变。上一次的结果：清单是 m27 那一遍（14 步一致），20 单元是 " + BT + "fa85326b" + BT + " 上的 20/20。")
A("- 演示 3 遍：演示脚本最后一次改是 " + BT + "bbcce844" + BT + "，之后只作为入库验收清单的第 12 步单遍跑过，没有再连跑 3 遍——留到这一轮重跑。")
A("- 主工作区的全量带着另一个会话没提交的改动跑的（和 m27 那一次一样）；这一笔之后那三个文件还在，没有动它们。")
A("")
A("## 文件")
A("")
A("| 目录或文件 | 内容 |")
A("|---|---|")
A("| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |")
A("| pytest-main.txt、model-check-main.txt | 主工作区在 " + BT + MERGE + BT + " 上的全量和 model_check 的输出（原样） |")
A("| patches/ | " + "、".join(x + "（" + DESC[x] + "）" for x in have) + " |")
ALLF = []
for root, _, fs in os.walk(D):
    for f in fs:
        p = os.path.join(root, f)
        if os.path.relpath(p, D) in ("README.md", "SHA256SUMS") or f.endswith(".pyc") or "__pycache__" in root:
            continue
        ALLF.append(p)
A("")
A("共 %d 个文件，另有本页和 SHA256SUMS（%d 行）（这一行定稿时现算，数的是本目录里的文件）。" % (len(ALLF), len(ALLF) + 1))
A("")
A("## 复现")
A("")
A(FENCE + "sh")
A("# 主工作区先在合并提交上；输出写 /tmp/r38-run/postmerge71（已有记录会被盖掉）")
A("bash patches/post-merge71.sh " + MERGE)
A("# 入库并重写这一页（不带 --write 只核对：这一页能逐字节重出）")
A("python3 patches/mk28.py <仓库> --write")
A("# 核对改文档的脚本：四个旧状态起跑，八个文件逐字节相同（跑完工作区里是产物，要重新 git add）")
A("bash patches/verify-r39.sh <检出> <输出目录>")
A(FENCE)
A("")
A("这一页由 " + BT + "patches/mk28.py" + BT + " 写：数从两份输出和 git 里读，不手写。")
text = NL.join(L)
cur = io.open(D + "README.md", encoding="utf-8").read() if os.path.exists(D + "README.md") else None
if cur == text:
    print("这一页和重出来的一样（%d 行，%d 个文件）" % (len(L), len(ALLF)))
elif WRITE:
    io.open(D + "README.md", "w", encoding="utf-8").write(text)
    print("写了这一页（%d 行，%d 个文件）" % (len(L), len(ALLF)))
else:
    a = (cur or "").split(NL); b = text.split(NL)
    for i, (x, y) in enumerate(zip(a, b), 1):
        if x != y:
            print("第 %d 行不一样：库里：%s；重出：%s" % (i, x[:90], y[:90])); break
    print("这一页和重出来的不一样（%d 行 / %d 行）；确认后带 --write" % (len(a), len(b)))
    sys.exit(1)
