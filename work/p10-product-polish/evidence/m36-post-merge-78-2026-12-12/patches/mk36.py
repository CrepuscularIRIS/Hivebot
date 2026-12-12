#!/usr/bin/env python3
"""m36（第 44 轮第一笔，PR #79）：PR #78 的合并记录和合并后的回测（全量、model_check、三个文档守卫、入库的核对脚本、m1 到 m35 的清单），都在合并提交的干净检出上跑。
这一笔只动证据和文档：入库的验收清单没有重跑——相对 4eedec91 的全部改动只有 m35 和六个文档，验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些——第 1 步的全量 pytest 读六个文档和 m35 的清单，那一步在合并提交上跑过了（第 3 节）；清单在 4eedec91 上跑过两遍（m35）。
第 4 节是只读审查（review45-1）和它的处置；这一页在 PR #79 的第二个提交里重出。
读数都是脚本从输出文件和 git 里读出来的。用法：mk36.py <检出> [--write]"""
import glob, hashlib, io, json, os, re, shutil, subprocess, sys, time
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96); FENCE = BT * 3; NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/"
D = ROOT + "/" + E
Q = "/tmp/r43-run/"; P = Q + "postmerge78/"; W = "/tmp/r44-run/"
PM, MC, SH, C2, C1 = "4eedec91", "f095e31f", "f04799d8", "b21575cf", "e7bf9ef2"
C1P = "6db1ddb7"      # 这一笔的第一个提交（PR #79）
C2P = "038728a7"      # 这一笔的第二个提交（PR #79；复查在它上面做）      # 之前的主线（PR #77 的合并提交）、合并提交、PR #78 的头、它的第二个、第一个提交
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
# 这一笔自己的脚本、说明和审查结论：原件在 /tmp/r44-run（只读审查 review45-1 的 N1）。在就以它为准（--write 的时候入库；只比对的时候要逐字节相同），
# 不在就只用树里入库的那一份——/tmp/r44-run 清掉之后，干净检出里的核对脚本照样跑得通（核对是 patches/ext-test.py；它自己也不读 /tmp/r44-run——复查 review45-2 的 M1 之前它读）。回测的原件（/tmp/r43-run）没有回退，必须在。
OWN = {"patches/mk36.py": W + "mk36.py", "patches/build-50.sh": W + "build-50.sh", "patches/verify-r40.sh": W + "verify-r40.sh", "patches/docs-r44a.py": W + "docs-r44a.py",
       "patches/msg-r44a.txt": W + "msg-r44a.txt", "reviews/review45-1.md": W + "keep/review45-1.md", "reviews/review45-1-prompt.md": W + "review45-1-prompt.final.md",
       "patches/ext-test.py": W + "ext-test.py", "patches/docs-r44b.py": W + "docs-r44b.py", "patches/build-51.sh": W + "build-51.sh", "patches/verify-r41.sh": W + "verify-r41.sh",
       "patches/msg-r44b.txt": W + "msg-r44b.txt",
       "patches/build-52.sh": W + "build-52.sh", "patches/verify-r42.sh": W + "verify-r42.sh", "patches/docs-r44c.py": W + "docs-r44c.py", "patches/msg-r44c.txt": W + "msg-r44c.txt",
       "patches/bwrap-verify.sh": W + "bwrap-verify.sh", "reviews/review45-2.md": W + "keep/review45-2.md", "reviews/review45-2-prompt.md": W + "review45-2-prompt.final.md"}
def own(rel):
    tmp, p = OWN[rel], D + rel
    if not os.path.isfile(tmp):
        assert os.path.isfile(p), ("树里入库的那一份和 /tmp/r44-run 里的都不在", rel)
        return
    b = open(tmp, "rb").read()
    if os.path.isfile(p):
        if open(p, "rb").read() == b: return
        assert WRITE, ("树里入库的和 /tmp/r44-run 里的不一样", rel)
    else:
        assert WRITE, ("树里还没有这一份，要先 --write", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(tmp, p)
def own_rd(rel):
    own(rel); return rd(D + rel)
def own_mt(rel, pinned):     # 原件的修改时刻：/tmp/r44-run 里在就取它（要和记下的那个相同），不在就用记下的那一个值
    if os.path.isfile(OWN[rel]):
        got = time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(OWN[rel]))); assert got == pinned, (rel, got, pinned)
    return pinned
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
# 验收清单和演示脚本真正调到的脚本（只读审查 review45-1 的 N2：驱动查的四个路径只是其中一部分）；它们所在的目录相对 PM 也一个文件都没改
ACC = rd(ROOT + "/" + EVD + "m15-wait-window-2026-12-09/scripts/accept.sh"); DEMO = rd(ROOT + "/scripts/demo/demo-run.sh")
CALLS = sorted(set(re.findall(r"(m\d+-[a-z0-9-]+-2026-12-\d\d)/(scripts/[A-Za-z0-9_./-]+\.sh)", ACC + DEMO)))
assert CALLS == sorted([("m15-wait-window-2026-12-09", "scripts/settle-home.sh"), ("m15-wait-window-2026-12-09", "scripts/startup-timing.sh"), ("m1-clean-install-2026-12-09", "scripts/ac1-walk.sh"),
                         ("m2-idle-look-2026-12-08", "scripts/idle-look-check.sh"), ("m2-ui-footprint-2026-12-08", "scripts/gui-footprint-check.sh"),
                         ("m3-crash-recovery-2026-12-08", "scripts/gui-up.sh"), ("m3-crash-recovery-2026-12-08", "scripts/crash-recovery-check.sh"),
                         ("m3-fault-injection-2026-12-08", "scripts/fault-injection-check.sh"), ("m1-clean-install-2026-12-09", "scripts/ac1-lib.sh"), ("m1-main-path-2026-12-09", "scripts/main-path-walk.sh")]), CALLS
CALLDIRS = sorted(set(d for d, _ in CALLS)); assert len(CALLDIRS) == 7, CALLDIRS
NCALL = len([c for c in git("diff", "--name-only", PM, MC, "--", *(EVD + d for d in CALLDIRS), "scripts/demo", "scripts", "app").split(NL) if c]); assert NCALL == 0, NCALL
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
NMAN = len(glob.glob(ROOT + "/" + EVD + "*/SHA256SUMS")); assert NMAN == 47, NMAN      # 带清单的证据目录一共这么多；名单沿用上一页的 12 个，其余的由文档守卫管（只读审查 review45-1 的 N5）
TESTN = "test_every_manifest_verifies_inside_its_own_directory"; assert TESTN in rd(ROOT + "/scripts/tests/evidence_checksums_test.py")
assert [l.split()[0] for l in SUMS] == DIRS12, SUMS
END = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", DR[7]); assert END, DR[7]
assert PYT0[-8:] < END.group(2) and MCT < END.group(2) and GT < END.group(2) and VT < END.group(2), (PYT0, MCT, GT, VT, END.group(2))
# 只读审查（review45-1，在 6db1ddb7 上）
for rel in OWN: own(rel)
REV45 = own_rd("reviews/review45-1.md"); RVL45 = len(REV45.rstrip(NL).split(NL)); RVS45 = hashlib.sha256(REV45.encode("utf-8")).hexdigest()[:16]
assert REV45.startswith("通过；阻塞 0 条、不阻塞 7 条（N1 到 N7）。") and RVL45 == 118 and RVS45 == "6e33da93c00fa047" and all(("### N%d" % k) in REV45 for k in range(1, 8)), (RVL45, RVS45)
RVT45 = own_mt("reviews/review45-1.md", "17:12:23")
RPD45 = own_rd("reviews/review45-1-prompt.md"); RPS45 = hashlib.sha256(RPD45.encode("utf-8")).hexdigest()[:16]
assert len(RPD45.rstrip(NL).split(NL)) == 13 and RPS45 == "23176c050c06880f" and "6db1ddb7" in RPD45, (RPS45,)
RPM45 = own_mt("reviews/review45-1-prompt.md", "16:58:07")
# 复查（review45-2，在 038728a7 上；同一位审查者，接着上一次的上下文）
REV2 = own_rd("reviews/review45-2.md"); RVL2 = len(REV2.rstrip(NL).split(NL)); RVS2 = hashlib.sha256(REV2.encode("utf-8")).hexdigest()[:16]
assert REV2.startswith("通过；阻塞 0 条、不阻塞 7 条（M1 到 M7）。") and RVL2 == 110 and len(re.findall(r"(?m)^### M[1-7]（", REV2)) == 7, (RVL2, REV2[:40])
RVT2 = own_mt("reviews/review45-2.md", "17:45:47"); assert RVS2 == "9d353a3ec9d1dc89"
RPD2 = own_rd("reviews/review45-2-prompt.md"); RPS2 = hashlib.sha256(RPD2.encode("utf-8")).hexdigest()[:16]
assert len(RPD2.rstrip(NL).split(NL)) == 12 and "038728a7" in RPD2 and RPS2 == "7db6ef8b4bd033b5", len(RPD2.rstrip(NL).split(NL))
RPM2 = own_mt("reviews/review45-2-prompt.md", "17:36:11")
X35 = rd(ROOT + "/work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/ext-test.py")      # m35 的那一份也在这一笔里改了（M1）：自己不读 /tmp/r39-run、/tmp/r38-run
assert "被改过的「原件」是从树里入库的那一份拷到临时目录再改的——这个脚本自己不读 /tmp/r39-run、/tmp/r38-run" in X35 and "shutil.copyfile(R + \"/\" + E + \"reviews/review44-1.md\"" in X35, X35[:80]
# ---------------- README
A("# m36 · PR #78（第 43 轮收尾）的合并记录和合并后的回测")
A("")
A("一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：")
A("")
A("1. **PR #78 合并。** 合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 16:43:28；父提交 " + T(PM) + "（主线，PR #77 的合并提交）和 " + T(SH) + "（PR #78 的头）；树和 " + T(SH) + " 的相同；" + T("merge.txt") + "）。合并那一段只留下外面记的退出码那一行（" + T("pr-merge.txt") + "；gh 自己的输出没有留），合并这件事靠的是 " + T("pr-merge.json") + " 和 git。PR 一共三个提交（" + "、".join(T(c) for c in COMMITS) + "），相对 " + T(PM) + " 改了 " + str(len(ALLF)) + " 个文件：m35 里 " + str(NM35) + " 个，其余是六个文档。")
A("2. **合并后回测（在 " + T(MC) + " 的干净检出上，" + T(PYT0[-8:]) + " 起跑、" + T(END.group(2)) + " 收）。** 全量 " + T(PYS) + "，rc=0（" + T("pytest.txt") + "）；model_check " + T(MCS) + "（" + T("model-check.txt") + "）；三个文档守卫 " + T(GSUM) + "（" + T("doc-guards.txt") + "）；m35 入库的核对脚本 " + T("verify-r39.sh") + " PASS（" + T("verify.txt") + "）；m1 到 m35 十二个证据目录的清单都是 rc=0（" + T("sums.txt") + "；名单沿用上一页——带清单的证据目录一共 " + str(NMAN) + " 个，其余 " + str(NMAN - 12) + " 个由文档守卫里的 " + T("evidence_checksums_test.py") + " 管，也在这一遍的 37 passed 里）；" + T("POST-MERGE RESULT: PASS") + "（" + T("driver.out") + "）。")
A("3. **入库的验收清单没有重跑。** " + T("scripts/") + "、" + T("app/") + " 相对 " + T(PM) + " 的改动是 " + T("[]") + "，清单和判据脚本所在的目录改了的文件数是 0（驱动自己算的，第 3 节）；清单在 " + T(PM) + " 上跑过两遍，都是 14 步一致（m35）。")
A("")
A("产品代码、安装器、教程、判据脚本、测试都没动；这一页是第 44 轮第一笔（PR #79）的证据。合并记录（" + T("merge.txt") + "）和读数都是脚本（" + T("patches/mk36.py") + "）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。第一个提交的入库脚本是 " + T("patches/build-50.sh") + "、文档脚本是 " + T("patches/docs-r44a.py") + "、核对脚本是 " + T("patches/verify-r40.sh") + "、提交说明是 " + T("patches/msg-r44a.txt") + "；第二个提交 " + T(C2P) + " 之后做了复查（4.1 节），这一页在第三个提交里重出。")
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
A("| m1 到 m35 的清单 | 12 个目录 " + T("sha256sum -c") + " 都是 rc=0（名单沿用上一页；其余 " + str(NMAN - 12) + " 个带清单的目录由 " + T("scripts/tests/evidence_checksums_test.py") + " 的 " + T(TESTN) + " 管） | — | " + T("sums.txt") + " |")
A("")
A("收尾时检出干净（" + T("git status --porcelain") + " 为空），负载 " + T(END.group(1)) + "，" + T(END.group(2)) + "（" + T("driver.out") + "）。合并提交的树和 " + T(SH) + " 的相同，所以这些数也就是 " + T(SH) + " 的数。")
A("")
A("## 3. 验收清单没有重跑的依据")
A("")
A("依据是这样一个更宽的事实：相对 " + T(PM) + " 的全部改动只有 m35 的 " + str(NM35) + " 个文件和六个文档（共 " + str(len(ALLF)) + " 个，" + T("patches/mk36.py") + " 里有断言），验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些（清单第 1 步是全量 pytest，里面的文档守卫读六个文档、evidence_checksums_test 读 m35 的清单——那一步在合并提交上跑过了，就是第 2 节的全量；复查 review45-2 的 M2 指出原来写的「都不读这些」说满了）。验收清单（m15 的 " + T("scripts/accept.sh") + "）和演示脚本（" + T("scripts/demo/demo-run.sh") + "）调到的脚本在这几个目录里：" + "、".join(T(d) for d in CALLDIRS) + "（演示脚本用的是 m1-clean-install、m1-main-path 下的两个库，其余是验收清单的）。这些目录相对 " + T(PM) + " 一个文件都没改（" + T("patches/mk36.py") + " 里也有断言）。驱动开头自己算的只是其中四个路径——" + T(DR[0]) + "；" + T(DR[1]) + "（" + T("driver.out") + " 的头两行；只读审查 review45-1 的 N2 指出它写窄了，驱动原件不改）。清单上一次整遍跑是 PR #77 合并之后在 " + T(PM) + " 上的两遍，都是 14 步一致、0 步不一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 " + T("accept-run.sh") + "（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。")
A("")
A("## 4. 只读审查（review45-1，在 " + T(C1P) + " 上）")
A("")
A("第一个提交 " + T(C1P) + " 入库之后、合并之前派的只读审查（review-r45a，另一家厂商的模型，全新的小上下文；任务书 " + T("reviews/review45-1-prompt.md") + "，sha16 " + T(RPS45) + "，mtime " + T(RPM45) + "，13 行；结论 " + T("reviews/review45-1.md") + "，" + str(RVL45) + " 行，sha16 " + T(RVS45) + "，mtime " + T(RVT45) + "）。结论：**通过，阻塞 0 条、不阻塞 7 条**。")
A("")
A("它核过的：m36 里 10 份输出和 /tmp/r43-run/postmerge78/ 的原件逐字节相同；" + T("merge.txt") + " 和 git 一致；时间线自洽（合并 16:43:28，游离检出 16:43:47，全量 16:43:50 起跑，收 16:47:34）；在 " + T(C1P) + " 的干净检出里重跑 " + T("verify-r40.sh") + " PASS，三个文档守卫 37 passed，47 个带清单的目录 " + T("sha256sum -c") + " 都是 rc=0；抽 10 组数回到原件都对。它没重跑的：全量 pytest、model_check 和回测的驱动（会把原件盖掉）。")
A("")
A("| 条 | 它指出的 | 处置（第二个提交） |")
A("|---|---|---|")
A("| N1 | " + T("patches/mk36.py") + " 读它自己那一笔的五个脚本时只认 /tmp/r44-run，「复现」一节和 " + T("verify-r40.sh") + " 的头注释只写「要 /tmp/r43-run 在」——/tmp/r44-run 一清掉，干净检出里的核对就会失败（和 H-272 同一类） | 这一笔自己的脚本、说明和审查结论改成「/tmp/r44-run 里在就以它为准（只比对时要逐字节相同），不在就只用树里入库的那一份」；核对是 " + T("patches/ext-test.py") + "（三种情形）；「复现」一节和 " + T("verify-r41.sh") + " 的头注释写明。记 H-278、K-086（要落成文档守卫里的一条测试） |")
A("| N2 |「验收清单不用重跑」的依据写窄了：驱动只查四个路径，清单还调 m3-crash-recovery、m2-idle-look、m3-fault-injection、m1-clean-install 下的脚本，演示脚本还用 m1-main-path 的（结论仍成立） | 第 3 节改成更宽的依据（全部改动只有 m35 和六个文档，清单不读它们），列出清单和演示脚本真正调到的脚本，" + T("patches/mk36.py") + " 里有断言；驱动原件不改 |")
A("| N3 | 四条幻觉日志里有三条的「何时」和「这一笔里白跑的」对不上盘上的时刻：那四次里三次出在 PR #78 合并之前，是第 43 轮收尾的事 | H-274、H-275、H-276 的「何时」改成「第 43 轮收尾……（记在第 44 轮第一笔）」；work/LOG.md 那一段的小标题改成「这一笔记下的四次」；第一个提交的说明和 " + T("patches/docs-r44a.py") + " 的说明不回改，在这里记一句 |")
A("| N4 | " + T("pr-merge.txt") + " 里只有退出码那一行，说成「合并那一下的输出」过了头 | 第 1 节、文件表和 work/LOG.md 改成「只留下退出码那一行」；第二个提交里顺手写的「gh pr merge 自己的输出是空的」核不了，第三个提交改成「gh 自己的输出没有留」（复查 M4） |")
A("| N5 |「m1 到 m35 十二个证据目录」是沿用上一页的名单；带清单的目录一共 " + str(NMAN) + " 个 | 各处加半句「名单沿用上一页；其余 " + str(NMAN - 12) + " 个由 " + T("evidence_checksums_test.py") + " 管」 |")
A("| N6 | 该记而没记的：拿 --help 当参数跑 docs-r43g.py 那一次；build-50 第一遍是过还是没过，盘上看不出来 | 并进 H-275；build-50 第一遍（16:55:28）也是 BUILD RESULT: PASS——作者在屏幕上看到的，输出文件被第二遍盖掉了；strict-a.txt 是第一遍的严跑输出（/tmp/r44-run），和第二遍的逐字节相同。build-51 也是两遍：第一遍（17:30）同样 BUILD RESULT: PASS，也是作者在屏幕上看到的；strict-b.txt 是第一遍的严跑输出，和第二遍的逐字节相同（复查 M6） |")
A("| N7 | work/LOG.md 第一段没有点全入库的文件（pr-merge.json、driver.out、verify/verify.out、mk36.py 没点到；msg-r44a.txt 是提交说明，不是脚本）；PR 正文说「六个文档」，实际改了五个（KNOWN-ISSUES 没动） | 第一段重写；PR 正文改正 |")
A("")
A("处置里新记的：H-277（这一笔里又白跑一次——在 JS 程序的第一行写了 Python 的 chr(96)）、H-278（N1）、H-279（在 JS 的 String.raw 模板里写了 bash 的 PIPESTATUS 取值，模板把它当成插值）；KNOWN-ISSUES 加 K-086、PLAN 加一行。第二个提交的入库脚本是 " + T("patches/build-51.sh") + "、文档脚本是 " + T("patches/docs-r44b.py") + "、核对脚本是 " + T("patches/verify-r41.sh") + "、提交说明是 " + T("patches/msg-r44b.txt") + "。")
A("")
A("### 4.1 复查（review45-2，在 " + T(C2P) + " 上）")
A("")
A("第二个提交入库之后请的复查：还是 review-r45a 那一位（接着上一次的上下文），只核第二个提交；17:36:11 发的任务书 " + T("reviews/review45-2-prompt.md") + "（sha16 " + T(RPS2) + "，mtime " + T(RPM2) + "，12 行），结论 " + T("reviews/review45-2.md") + "（" + str(RVL2) + " 行，sha16 " + T(RVS2) + "，mtime " + T(RVT2) + "）。结论：**通过，阻塞 0 条、不阻塞 7 条**。")
A("")
A("它核过的：N1 的处置——" + T("patches/mk36.py") + " 的回退是对的，它另换了八种情形，该拦的都拦下、该回退的都回退；N2——第 3 节的依据换成了更宽的那一个，调到的脚本确是从 accept.sh、demo-run.sh 里读出来的，它用同一个正则独立跑了一遍，再往下查一层也没有漏；N3 到 N7 逐条对过；干净检出里 " + T("verify-r41.sh") + " PASS、三个文档守卫 37 passed、13 个和 47 个目录的清单都 rc=0；抽 6 组数回到原件都对。它没重跑的：全量、model_check 和回测的驱动。")
A("")
A("| 条 | 它指出的 | 处置（第三个提交） |")
A("|---|---|---|")
A("| M1 | " + T("patches/ext-test.py") + " 自己硬读 /tmp/r44-run（情形 B 里拷原件的那一行）；/tmp/r44-run 清掉之后 " + T("verify-r41.sh") + " 整个是 FAIL——它用 bwrap 把那个目录挡成空目录实测的；m35 的 " + T("m35…/patches/verify-r39.sh") + " 挡掉 /tmp/r39-run、/tmp/r38-run 也是 FAIL。「复现」一节和核对脚本头注释里「清掉之后照样跑得通」不成立 | 两页的 ext-test.py 改成不读那几个目录（被改过的「原件」从树里入库的那一份拷出来再改）；m35 的 SHA256SUMS 重出；" + T("patches/bwrap-verify.sh") + " 在挡掉那些目录的名字空间里把两页的核对脚本各跑一遍留证（下面）；「复现」一节、" + T("verify-r42.sh") + " 的头注释、K-086 改准；记 H-281 |")
A("| M2 | 第 3 节「验收清单、它调的脚本和演示脚本都不读这些」说满了：清单第 1 步就是全量 pytest，里面的文档守卫读六个文档、evidence_checksums_test 读 m35 的清单；少一个右括号；PR 正文「回测的读数」那一条还是驱动那个窄的说法 | 第 3 节改成「第 2 到 12 步、它调的脚本和演示脚本都不读；第 1 步的全量 pytest 读，那一步在合并提交上跑过了」；补上括号；work/LOG.md「合并和回测」那一段、ACCEPTANCE §4、PR 正文同步；记 H-285 |")
A("| M3 | 两处数字：第二个提交的说明和 PR 正文「幻觉日志共 280」，实际是 279 条（按行数、按类别都是 279）；PR 正文「实际改了五个文档」在这个提交之后是六个 | PR 正文改成 279、六个文档（第一个提交五个，第二个提交又改了 KNOWN-ISSUES）；提交说明不回改，文件表里记一句；记 H-282 |")
A("| M4 | 「gh pr merge 自己的输出是空的」核不了：盘上只有 pr-merge.txt 那 17 个字节，gh 当时打印了什么没有记录 | 第 1 节、文件表、work/LOG.md、PR 正文改成「只留下退出码那一行；gh 自己的输出没有留」；记 H-283 |")
A("| M5 | H-279 里美元符号的位置留下了一个占位（DL）；H-277 和 K-086 的「参考」指到「只读审查」一段，实际在「处置（第二个提交）」一段；H-273 到 H-276 的「参考」还是旧的小标题 | 逐处改准；记 H-284 |")
A("| M6 | 该记而没记的：改 PR 正文的补丁脚本第一遍断言失败（17:31:58，锚点在正文里出现两次）；build-51 也跑过两遍，第一遍是过还是没过盘上看不出来 | 记 H-280；第 4 节 N6 那一行补上 build-51 第一遍（也是 PASS，作者在屏幕上看到的） |")
A("| M7 | 小处：「文件表」前面少一个空行；work/LOG.md「合并和回测」那一段还是驱动那个窄的说法 | 补上空行；那一段指到第 3 节 |")
A("")
A("M1 的实证：" + T("patches/bwrap-verify.sh") + " 用 bwrap 的挂载名字空间把 /tmp/r44-run、/tmp/r39-run、/tmp/r38-run 挡成空目录（只对那一个进程有效），原样跑两页入库的核对脚本：这一页的 " + T("verify-r42.sh") + " 在这个提交的干净检出上（挡掉 /tmp/r44-run）；m35 的 " + T("verify-r39.sh") + " 只适用于它自己的那个提交（它比的是六个文档和提交里的逐字节相同），所以在 " + T("f095e31f") + " 的干净检出上叠上这一笔改的那两个文件、做成一个不入库的临时提交再跑（挡掉 /tmp/r39-run、/tmp/r38-run）——都是 PASS（输出在 /tmp/r44-run/bwrap-verify.out，没有入库；作者在屏幕上看到的，入库脚本里要求它 PASS）。复查的人用同样的办法实测过改之前的样子：两页都是 FAIL，停在各页 ext-test.py 的第 29 行。作者第一遍（17:55）在后来的提交上原样跑 m35 的那一份，停在「六个文档和提交里的不一样」——文档已经被 PR #79 改过了，和这里说的无关，所以才换成上面的做法。")
A("")
A("所以 m35 的两个文件在这一笔里动了：" + T("m35…/patches/ext-test.py") + "（情形 B、C、D 改成从树里入库的那一份拷出来再改，自己不读 /tmp/r39-run、/tmp/r38-run）和它的 " + T("SHA256SUMS") + "（跟着重出）。m35 的 README 没有重出：它的入库脚本只比对，照样过。")
A("")
A("第三个提交的入库脚本是 " + T("patches/build-52.sh") + "、核对脚本是 " + T("patches/verify-r42.sh") + "、文档脚本是 " + T("patches/docs-r44c.py") + "、提交说明是 " + T("patches/msg-r44c.txt") + "（前两个提交的不动）；按约定不再单独复查。")
A("## 5. 没做的")
A("")
A("- 入库的验收清单、演示 3 遍、20 单元没有重跑（这一笔和 PR #78 都没动代码、判据脚本和清单）。")
A("- 主工作区还没有快进到 " + T(MC) + "（另一个会话的暂存区里还有文件）。")
A("- K-086 还没有落成文档守卫里的测试（下一笔做）。")
A("- bwrap-verify.out 没有入库（复现一节的那条命令几秒钟就能重跑；要 bwrap 在）。")

A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
SRC = [("merge.txt", None), ("pr-merge.json", Q + "pr-merge-78.json"), ("pr-merge.txt", Q + "pr-merge-78.txt"), ("driver.out", Q + "postmerge78.out"),
       ("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("verify.txt", P + "verify.txt"), ("verify/verify.out", P + "verify/verify.out"), ("sums.txt", P + "sums.txt"),
       ("patches/mk36.py", None), ("patches/post-merge-78.sh", Q + "post-merge-78.sh"),
       ("patches/build-50.sh", None), ("patches/verify-r40.sh", None), ("patches/docs-r44a.py", None), ("patches/msg-r44a.txt", None),
       ("reviews/review45-1.md", None), ("reviews/review45-1-prompt.md", None), ("patches/ext-test.py", None),
       ("patches/docs-r44b.py", None), ("patches/build-51.sh", None), ("patches/verify-r41.sh", None), ("patches/msg-r44b.txt", None),
       ("patches/docs-r44c.py", None), ("patches/build-52.sh", None), ("patches/verify-r42.sh", None), ("patches/msg-r44c.txt", None), ("patches/bwrap-verify.sh", None),
       ("reviews/review45-2.md", None), ("reviews/review45-2-prompt.md", None)]
DESC = {"merge.txt": "合并记录（mk36.py 用 git 和 pr-merge.json 生成）", "pr-merge.json": "合并之后读到的 gh pr view 78 的那一份",
        "pr-merge.txt": "合并那一段留下的退出码那一行（gh pr merge 78 --merge；gh 自己的输出没有留）", "driver.out": "post-merge-78.sh 的输出：回测的汇总行和裁决",
        "pytest.txt": "第 2 节的全量输出", "model-check.txt": "第 2 节的 model_check 输出", "doc-guards.txt": "第 2 节的三个文档守卫",
        "verify.txt": "m35 入库的核对脚本 verify-r39.sh 在合并提交上的输出和退出码", "verify/verify.out": "它自己写的那一份汇总", "sums.txt": "m1 到 m35 的 sha256sum -c（名单沿用上一页；带清单的目录一共 47 个，其余的由文档守卫管）",
        "mk36.py": "入库和写这一页（这一笔自己的脚本、说明和审查结论：原件在 /tmp/r44-run，不在时只用树里的这一份）", "post-merge-78.sh": "合并后回测的驱动（第 2 节；m35 收尾之后写的，核对脚本那一步用的是 m35 的 verify-r39.sh）",
        "build-50.sh": "第一个提交的入库脚本（在 f095e31f 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
        "verify-r40.sh": "第一个提交的核对脚本：六个文档退回 f095e31f 的状态重放 docs-r44a.py，要和提交里的逐字节相同；m36 重出一样",
        "docs-r44a.py": "第一个提交的文档脚本", "msg-r44a.txt": "第一个提交的提交说明",
        "review45-1.md": "只读审查的结论（在 6db1ddb7 上；第 4 节；原件在 /tmp/r44-run/keep/，不在时只用树里的这一份）", "review45-1-prompt.md": "只读审查的任务书",
        "ext-test.py": "N1 的核对：/tmp/r44-run 不在时改读树里入库的那一份（重出来的一样），里面的脚本被改过、回测的原件不在时拦下（三种情形；都不读 /tmp/r44-run——复查 M1 之后改的）",
        "docs-r44b.py": "第二个提交的文档脚本",
        "build-51.sh": "第二个提交的入库脚本（在 6db1ddb7 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
        "verify-r41.sh": "第二个提交的核对脚本：六个文档退回 f095e31f，依次重放 docs-r44a.py、docs-r44b.py，要和提交里的逐字节相同；m36 重出一样；最后跑 ext-test.py",
        "msg-r44b.txt": "第二个提交的提交说明（里面「幻觉日志共 280」写错了，是 279；复查 M3，记 H-282）",
        "docs-r44c.py": "第三个提交的文档脚本", "msg-r44c.txt": "第三个提交的提交说明",
        "build-52.sh": "第三个提交的入库脚本（在 038728a7 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名；另在挡掉运行目录的名字空间里跑一遍两页的核对脚本）",
        "verify-r42.sh": "第三个提交的核对脚本：六个文档退回 f095e31f，依次重放 docs-r44a.py、docs-r44b.py、docs-r44c.py，要和提交里的逐字节相同；m36 重出一样；两页的 ext-test.py",
        "bwrap-verify.sh": "复查 M1 的实证：用 bwrap 把 /tmp/r44-run、/tmp/r39-run、/tmp/r38-run 挡成空目录，原样跑两页入库的核对脚本（要 bwrap 在；m35 的那一份在 f095e31f 加这一笔改的两个文件上跑）",
        "review45-2.md": "复查的结论（在 038728a7 上；4.1 节；原件在 /tmp/r44-run/keep/，不在时只用树里的这一份）", "review45-2-prompt.md": "复查的任务书"}
for rel, src in SRC:
    A("| " + T(rel) + " | " + DESC[rel if rel in DESC else rel.split("/")[-1]] + " |")      # patches/ 下的在 DESC 里按文件名记
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里（要 /tmp/r43-run 在——回测的原件和驱动都在它下面。这一笔自己的脚本、说明和审查结论的原件在 /tmp/r44-run 里：在就和树里入库的那一份逐字节比，不在就只用树里的——它清掉之后这里照样跑得通——" + T("patches/ext-test.py") + " 核的就是这件事，它自己也不读 /tmp/r44-run；" + T("patches/bwrap-verify.sh") + " 在挡掉 /tmp/r44-run 的名字空间里把这个核对脚本整个跑了一遍，PASS）：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的")
A("bash work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/verify-r42.sh . /tmp/m36-verify   # 六个文档退回 f095e31f，依次重放 docs-r44a.py、docs-r44b.py、docs-r44c.py；m36 重出一样；两页的 ext-test.py")
A("python3 work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/ext-test.py .   # /tmp/r44-run 不在、里面的脚本被改过、回测的原件不在，各会怎样（把 mk36.py 拷到临时目录里改了路径跑，几秒钟；不动检出里的文件）")
A("bash work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/bwrap-verify.sh . /tmp/m36-bwrap   # 把 /tmp/r44-run、/tmp/r39-run、/tmp/r38-run 挡成空目录，原样跑两页入库的核对脚本（要 bwrap 在；几秒钟；输出目录别放在被挡的目录里）")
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
