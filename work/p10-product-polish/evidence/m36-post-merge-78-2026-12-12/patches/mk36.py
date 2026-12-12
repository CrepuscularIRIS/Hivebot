#!/usr/bin/env python3
"""m36（第 44 轮第一笔，PR #79）：PR #78 的合并记录和合并后的回测（全量、model_check、三个文档守卫、入库的核对脚本、m1 到 m35 的清单），都在合并提交的干净检出上跑。
这一笔只动证据和文档：入库的验收清单没有重跑——scripts/、app/ 和清单、判据脚本所在的目录相对 4eedec91 没有改动（驱动里核了，读数在第 3 节）；清单在 4eedec91 上跑过两遍（m35）。
读数都是脚本从输出文件和 git 里读出来的。用法：mk36.py <检出> [--write]"""
import io, json, os, re, shutil, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96); FENCE = BT * 3; NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/"
D = ROOT + "/" + E
Q = "/tmp/r43-run/"; P = Q + "postmerge78/"; W = "/tmp/r44-run/"
PM, MC, SH, C2, C1 = "4eedec91", "f095e31f", "f04799d8", "b21575cf", "e7bf9ef2"      # 之前的主线（PR #77 的合并提交）、合并提交、PR #78 的头、它的第二个、第一个提交
EVD = "work/p10-product-polish/evidence/"
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def rd(p): return io.open(p, encoding="utf-8").read()
def lines(p): return rd(p).rstrip(NL).split(NL)
def only(ls, pre):
    x = [l for l in ls if l.startswith(pre)]
    assert len(x) == 1, (pre, len(x))
    return x[0]
def dl(ls, key): return only(ls, key)[len(key):].strip()          # 驱动输出里的「键：值」
def head(p):      # 输出文件的头一行里：日期时刻、负载
    m = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载 ([\d.]+ [\d.]+ [\d.]+)", lines(p)[0])
    assert m, lines(p)[0]
    return m.group(1), m.group(2)
def moment(p): return re.search(r"(\d\d:\d\d:\d\d)", lines(p)[0]).group(1)      # 头一行是「…；2026-12-12 16:4x:xx」，取时刻
L = []
def A(s): L.append(s)
# ---------------- 事实：合并
PRJ = json.loads(rd(Q + "pr-merge-78.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 78 and PRJ["mergedAt"] == "2026-12-12T21:43:28Z" and PRJ["baseRefName"] == "main", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
assert lines(Q + "pr-merge-78.txt") == ["gh pr merge rc=0"], lines(Q + "pr-merge-78.txt")      # 合并那一下的输出（这一次留了文件）
FULL = git("rev-parse", MC, MC + "^", MC + "^2").split(NL)
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert FULL[1] == git("rev-parse", PM) and FULL[2] == git("rev-parse", SH) and TREE[0] == TREE[1], (FULL, TREE)
CT = git("log", "-1", "--format=%cI", MC); assert CT == "2026-12-13T05:43:28+08:00", CT      # 合并提交带着 +08:00 的时区，换算过来是 21:43:28Z
COMMITS = [l.split()[0] for l in git("log", "--format=%h %p", PM + ".." + SH).split(NL)]
assert COMMITS == [SH, C2, C1], COMMITS      # PR #78 一共三个提交，从新到旧
ALLF = [f for f in git("diff", "--name-only", PM, MC).split(NL) if f]
DOCS6 = ["work/LOG.md", "work/p10-product-polish/PLAN.md", "docs/product/ACCEPTANCE.md", "docs-public/RELEASE-NOTES.md", "docs/product/AI-HALLUCINATION-LOG.md", "docs/product/KNOWN-ISSUES.md"]
assert all(f.startswith(EVD + "m35-post-merge-77-2026-12-12/") or f in DOCS6 for f in ALLF), [f for f in ALLF if not f.startswith(EVD)]
NM35 = sum(1 for f in ALLF if f.startswith(EVD + "m35-post-merge-77-2026-12-12/")); NDOC = len(ALLF) - NM35
assert set(f for f in ALLF if not f.startswith(EVD)) == set(DOCS6), "PR #78 改到的文档不是这六个"
CHANGED = [c for c in git("diff", "--name-only", PM, MC, "--", "scripts", "app").split(NL) if c]
assert CHANGED == [], CHANGED      # scripts/、app/ 一个文件都没动
CRIT = "scripts app " + EVD + "m2-ui-footprint-2026-12-08/scripts " + EVD + "m15-wait-window-2026-12-09/scripts"
NCRIT = len([c for c in git("diff", "--name-only", PM, MC, "--", *CRIT.split()).split(NL) if c]); assert NCRIT == 0, NCRIT
LOGCMD = 'git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 5'
MERGE = NL.join([
    "PR #78（第 43 轮收尾）的合并记录。mk36.py 生成。前几行的时刻：gh 记的 mergedAt 是 UTC，后面的括号里换成机器当地时间（EST，UTC-5）；git log 那几行带着提交自己的时区。",
    "合并提交：" + FULL[0] + "（提交时刻 " + CT + "，换算过来是 21:43:28Z；gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 16:43:28）",
    "父提交：" + FULL[1] + "（main，PR #77 的合并提交 " + PM + "）、" + FULL[2] + "（PR #78 的头 " + SH + "）",
    "树：" + TREE[0] + "（合并提交）、" + TREE[1] + "（" + SH + "）；相同",
    "PR #78 的三个提交（从新到旧）：" + "、".join(COMMITS) + "；相对 " + PM + " 改了 " + str(len(ALLF)) + " 个文件：m35 里 " + str(NM35) + " 个，六个文档各 " + "、".join(str(sum(1 for f in ALLF if f == d)) for d in DOCS6),
    "scripts/、app/ 相对 " + PM + " 的改动：[]；清单和判据脚本所在的目录改了的文件数：0",
    FENCE,
    "$ " + LOGCMD + " " + MC,          # 写出来的命令就是下面真跑的那一条
    git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "5", MC),
    FENCE,
    "gh pr view 78 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName：",
    FENCE,
    rd(Q + "pr-merge-78.json").strip(),
    FENCE,
]) + NL
assert '"number":78' in MERGE and PRJ["mergeCommit"]["oid"] in MERGE
# ---------------- 事实：回测
DR = lines(Q + "postmerge78.out"); assert DR[-1] == "driver rc=0" and DR[-2] == "POST-MERGE RESULT: PASS" and len(DR) == 10, DR
assert DR[0] == "scripts/ app/ 相对 " + PM + " 的改动：[]" and DR[1] == "清单和判据脚本所在的目录相对 " + PM + " 改了的文件数：0（0 就是清单不用重跑的依据）", DR[:2]
DRV = rd(Q + "post-merge-78.sh"); assert DRV.count("verify-r39") == 4 and "verify-r37" not in DRV and "W=/tmp/bot-wt/r42pm78" in DRV and "RUN=/tmp/r43-run/postmerge78" in DRV
PY = lines(P + "pytest.txt"); PYS = [l for l in PY if re.match(r"^\d+ (passed|failed)", l)][-1]; PYT0, PYL0 = head(P + "pytest.txt")
assert PYS.startswith("478 passed, 11 subtests passed in ") and PY[-1] == "pytest rc=0" and MC + "（PR #78；游离检出 /tmp/bot-wt/r42pm78" in PY[0], (PYS, PY[-1], PY[0][:60])
assert dl(DR, "全量：") == PYS + " pytest rc=0", dl(DR, "全量：")
MCk = lines(P + "model-check.txt"); MCS = [l for l in MCk if "pass=" in l][-1]; MCT = moment(P + "model-check.txt")
assert MCS.replace(" ", "") == "pass=15fail=0" and MCk[-1] == "model_check rc=0" and MC + "；" in MCk[0] and dl(DR, "model_check：") == MCS + " model_check rc=0", (MCS, MCk[-1], MCk[0])
G = lines(P + "doc-guards.txt"); GSUM = [l for l in G if " passed" in l][-1]; GT = moment(P + "doc-guards.txt")
assert GSUM.startswith("37 passed") and G[-1] == "guards rc=0" and MC in G[0] and dl(DR, "文档守卫：") == GSUM + " guards rc=0", (GSUM, G[-1])
V = lines(P + "verify.txt"); VT = moment(P + "verify.txt")
VE, VF, VG, VGD = only(V, "docs-r43e --strict-first："), only(V, "docs-r43f --strict-first："), only(V, "docs-r43g --strict-first："), only(V, "docs-r43g 再干跑：")
assert VE.endswith("rc=0；已写 6 个文件；已改 10、新加 4、已有 0") and VF.endswith("rc=0；已写 6 个文件；已改 7、新加 2、已有 0"), (VE, VF)
assert VG.endswith("rc=0；已写 6 个文件；已改 10、新加 2、已有 0") and VGD.endswith("rc=0；干跑 6 个文件；已改 0、新加 0、已有 12"), (VG, VGD)
assert only(V, "m35 重出：").endswith("rc=0；这一页和重出来的一样（197 行，54 个文件）") and only(V, "树外原件的核对：") == "树外原件的核对：rc=0；EXT TEST: PASS", V[-5:]
assert "六个文档和提交里的逐字节相同" in V and "检出还原干净" in V and V[-2:] == ["VERIFY RESULT: PASS", "verify-r39 rc=0"], V[-3:]
assert dl(DR, "核对脚本：") == "树外原件的核对：rc=0；EXT TEST: PASS VERIFY RESULT: PASS verify-r39 rc=0", dl(DR, "核对脚本：")
DIRS12 = ["m1-clean-install-2026-12-09", "m2-ui-footprint-2026-12-08", "m26-clone-source-2026-12-11", "m27-post-merge-regression-2026-12-11", "m28-post-merge-71-2026-12-12",
          "m29-post-merge-72-2026-12-12", "m30-clone-failure-2026-12-12", "m31-post-merge-74-2026-12-12", "m32-post-merge-75-2026-12-12", "m33-post-merge-76-2026-12-12", "m34-k083-2026-12-12", "m35-post-merge-77-2026-12-12"]
SUMS = lines(P + "sums.txt"); assert len(SUMS) == 12 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS) and dl(DR, "清单：") == "12 个目录 rc=0", SUMS
assert [l.split()[0] for l in SUMS] == DIRS12, SUMS
END = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", DR[7]); assert END, DR[7]
assert PYT0[-8:] < END.group(2) and MCT < END.group(2) and GT < END.group(2) and VT < END.group(2), (PYT0, MCT, GT, VT, END.group(2))
# ---------------- README
A("# m36 · PR #78（第 43 轮收尾）的合并记录和合并后的回测")
A("")
A("一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：")
A("")
A("1. **PR #78 合并。** 合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 16:43:28；父提交 " + T(PM) + "（主线，PR #77 的合并提交）和 " + T(SH) + "（PR #78 的头）；树和 " + T(SH) + " 的相同；" + T("merge.txt") + "）。合并那一下的输出留在 " + T("pr-merge.txt") + "。PR 一共三个提交（" + "、".join(T(c) for c in COMMITS) + "），相对 " + T(PM) + " 改了 " + str(len(ALLF)) + " 个文件：m35 里 " + str(NM35) + " 个，其余是六个文档。")
A("2. **合并后回测（在 " + T(MC) + " 的干净检出上，" + T(PYT0[-8:]) + " 起跑、" + T(END.group(2)) + " 收）。** 全量 " + T(PYS) + "，rc=0（" + T("pytest.txt") + "）；model_check " + T(MCS) + "（" + T("model-check.txt") + "）；三个文档守卫 " + T(GSUM) + "（" + T("doc-guards.txt") + "）；m35 入库的核对脚本 " + T("verify-r39.sh") + " PASS（" + T("verify.txt") + "）；m1 到 m35 十二个证据目录的清单都是 rc=0（" + T("sums.txt") + "）；" + T("POST-MERGE RESULT: PASS") + "（" + T("driver.out") + "）。")
A("3. **入库的验收清单没有重跑。** " + T("scripts/") + "、" + T("app/") + " 相对 " + T(PM) + " 的改动是 " + T("[]") + "，清单和判据脚本所在的目录改了的文件数是 0（驱动自己算的，第 3 节）；清单在 " + T(PM) + " 上跑过两遍，都是 14 步一致（m35）。")
A("")
A("产品代码、安装器、教程、判据脚本、测试都没动；这一页是第 44 轮第一笔（PR #79）的证据。合并记录（" + T("merge.txt") + "）和读数都是脚本（" + T("patches/mk36.py") + "）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。这一笔的入库脚本是 " + T("patches/build-50.sh") + "、文档脚本是 " + T("patches/docs-r44a.py") + "、核对脚本是 " + T("patches/verify-r40.sh") + "、提交说明是 " + T("patches/msg-r44a.txt") + "。")
A("")
A("## 1. 合并")
A("")
A("合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 16:43:28）；父提交是 " + T(PM) + "（主线，PR #77 的合并提交）和 " + T(SH) + "（PR #78 的头）；合并提交的树和 " + T(SH) + " 的相同——主线在 PR #77 合并之后没有别的改动。合并记录全文（提交、父提交、树、git log、gh 的那一份 json）在 " + T("merge.txt") + "。")
A("")
A("合并之后的回测在第 2 节；PR #78 自己的内容（证据页 m35、只读审查 review44-1 和复查 review44-2 的处置）见 " + T(EVD + "m35-post-merge-77-2026-12-12/README.md") + "。")
A("")
A("## 2. 合并后回测（都在合并提交的干净检出上）")
A("")
A("游离检出 /tmp/bot-wt/r42pm78，在 " + T(MC) + " 上，跑之前 " + T("git status --porcelain") + " 为空；驱动是 " + T("patches/post-merge-78.sh") + "（作者的输出在 " + T("driver.out") + "）。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。")
A("")
A("| 项 | 结果 | 起跑时刻、负载（1、5、15 分钟） | 原件 |")
A("|---|---|---|---|")
A("| 全量 pytest（" + T("scripts/tests") + "） | " + T(PYS) + "，rc=0 | " + T(PYT0[-8:]) + "，" + T(PYL0) + " | " + T("pytest.txt") + " |")
A("| model_check | " + T(MCS) + "，rc=0 | " + T(MCT) + " | " + T("model-check.txt") + " |")
A("| 三个文档守卫 | " + T(GSUM) + "，rc=0 | " + T(GT) + " | " + T("doc-guards.txt") + " |")
A("| 入库的核对脚本 " + T("m35/patches/verify-r39.sh") + " | PASS：docs-r43e.py「" + VE.split("；", 2)[2] + "」；docs-r43f.py「" + VF.split("；", 2)[2] + "」；docs-r43g.py「" + VG.split("；", 2)[2] + "」、再干跑「" + VGD.split("；", 1)[1] + "」；六个文档逐字节相同；m35 重出一样（197 行，54 个文件）；树外原件的核对 PASS | " + T(VT) + " | " + T("verify.txt") + "、" + T("verify/verify.out") + " |")
A("| m1 到 m35 的清单 | 12 个目录 " + T("sha256sum -c") + " 都是 rc=0 | — | " + T("sums.txt") + " |")
A("")
A("收尾时检出干净（" + T("git status --porcelain") + " 为空），负载 " + T(END.group(1)) + "，" + T(END.group(2)) + "（" + T("driver.out") + "）。合并提交的树和 " + T(SH) + " 的相同，所以这些数也就是 " + T(SH) + " 的数。")
A("")
A("## 3. 验收清单没有重跑的依据")
A("")
A("驱动开头自己算了两样（" + T("driver.out") + " 的头两行）：" + T(DR[0]) + "；" + T(DR[1]) + "。K-083 改的判据脚本和清单本身都在这三个目录里，所以清单在这一笔上重跑，跑的还是 " + T(PM) + " 上跑过的同一样东西——那两遍都是 14 步一致、0 步不一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 " + T("accept-run.sh") + "（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。")
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
SRC = [("merge.txt", None), ("pr-merge.json", Q + "pr-merge-78.json"), ("pr-merge.txt", Q + "pr-merge-78.txt"), ("driver.out", Q + "postmerge78.out"),
       ("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("verify.txt", P + "verify.txt"), ("verify/verify.out", P + "verify/verify.out"), ("sums.txt", P + "sums.txt"),
       ("patches/mk36.py", W + "mk36.py"), ("patches/post-merge-78.sh", Q + "post-merge-78.sh"),
       ("patches/build-50.sh", W + "build-50.sh"), ("patches/verify-r40.sh", W + "verify-r40.sh"), ("patches/docs-r44a.py", W + "docs-r44a.py"), ("patches/msg-r44a.txt", W + "msg-r44a.txt")]
DESC = {"merge.txt": "合并记录（mk36.py 用 git 和 pr-merge.json 生成）", "pr-merge.json": "合并之后读到的 gh pr view 78 的那一份",
        "pr-merge.txt": "合并那一下的输出（gh pr merge 78 --merge；这一回留了文件）", "driver.out": "post-merge-78.sh 的输出：回测的汇总行和裁决",
        "pytest.txt": "第 2 节的全量输出", "model-check.txt": "第 2 节的 model_check 输出", "doc-guards.txt": "第 2 节的三个文档守卫",
        "verify.txt": "m35 入库的核对脚本 verify-r39.sh 在合并提交上的输出和退出码", "verify/verify.out": "它自己写的那一份汇总", "sums.txt": "m1 到 m35 的 sha256sum -c",
        "mk36.py": "入库和写这一页", "post-merge-78.sh": "合并后回测的驱动（第 2 节；m35 收尾之后写的，核对脚本那一步用的是 m35 的 verify-r39.sh）",
        "build-50.sh": "这一笔的入库脚本（在 f095e31f 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
        "verify-r40.sh": "这一笔的核对脚本：六个文档退回 f095e31f 的状态重放 docs-r44a.py，要和提交里的逐字节相同；m36 重出一样",
        "docs-r44a.py": "这一笔的文档脚本", "msg-r44a.txt": "这一笔的提交说明"}
for rel, src in SRC:
    A("| " + T(rel) + " | " + DESC[rel if rel in DESC else rel.split("/")[-1]] + " |")      # patches/ 下的在 DESC 里按文件名记
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里（要 /tmp/r43-run 在——回测的原件和驱动都在它下面）：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的")
A("bash work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/verify-r40.sh . /tmp/m36-verify   # 六个文档退回 f095e31f 的状态重放 docs-r44a.py，要和提交里的逐字节相同；m36 重出一样")
A("bash work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/post-merge-78.sh f095e31f   # 第 2 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r42pm78、写 /tmp/r43-run/postmerge78/——会把这一遍的原件盖掉，要留就先拷走）")
A(FENCE)
A("")
A("m36 里的文件重出：" + T("python3 work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/mk36.py .") + "（不带 --write 只比对）。")
A("")
text = NL.join(L) + NL
for rel, src in SRC:
    if src is not None: assert os.path.isfile(src), ("要入库的文件不在", rel, src)
    assert T(rel) in text, ("README 里没有点到入库的文件", rel)
assert sorted(k for k, _ in SRC) == sorted(set(k for k, _ in SRC))
if os.path.exists(D + "merge.txt"):
    assert rd(D + "merge.txt") == MERGE, "merge.txt 入库之后被换掉了"
if WRITE:
    for rel, src in SRC:
        os.makedirs(os.path.dirname(D + rel), exist_ok=True)
        if src is not None and src != D + rel: shutil.copyfile(src, D + rel)
    io.open(D + "merge.txt", "w", encoding="utf-8").write(MERGE)
for rel, src in SRC:
    if src is not None and os.path.exists(D + rel) and src != D + rel:
        assert open(D + rel, "rb").read() == open(src, "rb").read(), ("入库之后被换掉了", rel)
NF = sum(len(f) for _, _, f in os.walk(D))      # 目录里现在的文件数（重出之后含 merge.txt、README.md；清单是之后另出的）
if os.path.exists(D + "README.md"):
    cur = rd(D + "README.md")
    if cur != text:
        if WRITE: io.open(D + "README.md", "w", encoding="utf-8").write(text); print("这一页重写了（%d 行，%d 个文件）" % (text.count(NL), NF))
        else: print("这一页和入库的那一份不一样（%d 行对 %d 行）" % (text.count(NL), cur.count(NL))); sys.exit(1)
    else:
        if WRITE: io.open(D + "README.md", "w", encoding="utf-8").write(text)
        print("这一页和重出来的一样（%d 行，%d 个文件）" % (text.count(NL), NF))
elif WRITE:
    os.makedirs(D, exist_ok=True); io.open(D + "README.md", "w", encoding="utf-8").write(text); print("这一页写了（%d 行，%d 个文件）" % (text.count(NL), NF))
else:
    print("m36 的 README 还没有"); sys.exit(1)
