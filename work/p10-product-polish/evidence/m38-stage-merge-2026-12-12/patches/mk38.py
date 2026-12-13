#!/usr/bin/env python3
"""m38（第 45 轮收尾，PR #81）：PR #80 的合并记录、合并后的回测（全量、model_check、四个文档守卫、入库的核对脚本、全部带清单的证据目录），都在合并提交的干净检出上跑；
另有 PR #80 最后一个提交合并之前的整遍、第三次复查（review46-3）和它四条残留的处置。都在合并提交的干净检出上跑的读数。
这一笔只动证据和文档：入库的验收清单没有重跑——相对 f86ad56a 的改动只有证据、文档、work/ 下的四份文件和一条测试，验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些——第 1 步的全量 pytest 读六个文档和证据目录的清单，那一步在合并提交上跑过了（第 2 节）；清单在 4eedec91 上跑过两遍（m35）。
读数都是脚本从输出文件和 git 里读出来的。用法：mk38.py <检出> [--write]"""
import glob, hashlib, io, json, os, re, shutil, subprocess, sys, time
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96); FENCE = BT * 3; NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/"
D = ROOT + "/" + E
Q = "/tmp/r45-run/"; P = Q + "postmerge80/"; P2 = Q + "premerge80c/"; W = "/tmp/r46-run/"
PM, MC, SH, C2, C1 = "f86ad56a", "7ef6e23e", "8ddf36e5", "0a080610", "ba8a23b7"      # 之前的主线（PR #79 的合并提交）、合并提交、PR #80 的头、它的第二个、第一个提交
EVD = "work/p10-product-polish/evidence/"
C1P = "e1f4c624"      # 这一笔的第一个提交（PR #81；第四次核对在它上面做）
WORK4 = ["work/LEARNINGS.md", "work/HANDOFF.md", "work/p10-product-polish/STAGE-REPORT-2026-12-12.md", "work/tickets/receipts/T28b.md"]
TESTF = "scripts/tests/evidence_readme_sources_test.py"
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def rd(p): return io.open(p, encoding="utf-8").read()
def lines(p): return rd(p).rstrip(NL).split(NL)
def only(ls, pre):
    x = [l for l in ls if l.startswith(pre)]
    assert len(x) == 1, (pre, len(x))
    return x[0]
def dl(ls, key): return only(ls, key)[len(key):].strip()
def head(p):      # 输出文件的头一行里：日期时刻、负载
    m = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载 ([\d.]+ [\d.]+ [\d.]+)", lines(p)[0])
    assert m, lines(p)[0]
    return m.group(1), m.group(2)
def moment(p): return re.search(r"(\d\d:\d\d:\d\d)", lines(p)[0]).group(1)
def sha16(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def mtime(p): return time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p)))
# 这一笔自己的脚本、说明和第三次复查的原件：原件在 /tmp/r46-run（和 m36、m37 同一个规矩——只读审查 review45-1 的 N1、K-086）。在就以它为准（--write 的时候入库；只比对的时候要逐字节相同），
# 不在就只用树里入库的那一份。回测的原件（/tmp/r45-run）没有回退，必须在。
OWN = {"patches/mk38.py": W + "mk38.py", "patches/docs-r46a.py": W + "docs-r46a.py", "patches/build-56.sh": W + "build-56.sh", "patches/verify-r46.sh": W + "verify-r46.sh",
       "patches/msg-r46a.txt": W + "msg-r46a.txt", "patches/build-57.sh": W + "build-57.sh", "patches/msg-r46b.txt": W + "msg-r46b.txt", "patches/patch-2.py": W + "patch-2.py", "patches/patch-mk37g.py": W + "patch-mk37g.py", "patches/pre-merge-81.sh": W + "pre-merge-81.sh",
       "reviews/review46-3.md": W + "review46-3.md", "reviews/review46-3-prompt.md": W + "review46-3-prompt.md", "reviews/review46-4.md": W + "review46-4.md", "reviews/review46-4-prompt.md": W + "review46-4-prompt.md"}
def own(rel):
    tmp, p = OWN[rel], D + rel
    if not os.path.isfile(tmp):
        assert os.path.isfile(p), ("树里入库的那一份和 /tmp/r46-run 里的都不在", rel)
        return
    b = open(tmp, "rb").read()
    if os.path.isfile(p):
        if open(p, "rb").read() == b: return
        assert WRITE, ("树里入库的和 /tmp/r46-run 里的不一样", rel)
    else:
        assert WRITE, ("树里还没有这一份，要先 --write", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(tmp, p)
def own_rd(rel):
    own(rel); return rd(D + rel)
def own_mt(rel, pinned):
    if os.path.isfile(OWN[rel]):
        got = mtime(OWN[rel]); assert got == pinned, (rel, got, pinned)
    return pinned
L = []
def A(s): L.append(s)
# ---------------- 事实：合并
PRJ = json.loads(rd(Q + "pr-merge-80.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 80 and PRJ["mergedAt"] == "2026-12-13T01:47:26Z" and PRJ["baseRefName"] == "main", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
assert lines(Q + "pr-merge-80.txt") == ["gh pr merge rc=0"], lines(Q + "pr-merge-80.txt")      # 合并那一下只留下退出码那一行（gh 自己的输出没有留）
FULL = git("rev-parse", MC, MC + "^", MC + "^2").split(NL)
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert FULL[1] == git("rev-parse", PM) and FULL[2] == git("rev-parse", SH) and TREE[0] == TREE[1], (FULL, TREE)
CT = git("log", "-1", "--format=%cI", MC); assert CT == "2026-12-13T09:47:25+08:00", CT      # 合并提交带着 +08:00 的时区，换算过来是 01:47:25Z（gh 记的 mergedAt 晚一秒）
import datetime; CTZ = datetime.datetime.fromisoformat(CT).astimezone(datetime.timezone.utc).strftime("%H:%M:%SZ"); assert CTZ == "01:47:25Z", CTZ
COMMITS = [l.split()[0] for l in git("log", "--format=%h %p", PM + ".." + SH).split(NL)]
assert COMMITS == [SH, C2, C1], COMMITS      # PR #80 一共三个提交，从新到旧
ALLF = [f for f in git("diff", "--name-only", PM, MC).split(NL) if f]
DOCS6 = ["work/LOG.md", "work/p10-product-polish/PLAN.md", "docs/product/ACCEPTANCE.md", "docs-public/RELEASE-NOTES.md", "docs/product/AI-HALLUCINATION-LOG.md", "docs/product/KNOWN-ISSUES.md"]
def cls(f): return "证据" if f.startswith(EVD) else ("六个文档" if f in DOCS6 else ("work 的四份" if f in WORK4 else ("测试" if f == TESTF else "别的")))
BAD = [f for f in ALLF if cls(f) == "别的"]; assert BAD == [], BAD      # PR #80 相对主线的全部改动只有这四类
NEV = sum(1 for f in ALLF if cls(f) == "证据"); NW = sum(1 for f in ALLF if cls(f) == "work 的四份"); ND = sum(1 for f in ALLF if cls(f) == "六个文档"); NT = sum(1 for f in ALLF if cls(f) == "测试")
assert (ND, NT) == (6, 1) and set(f for f in ALLF if cls(f) == "work 的四份") == set(WORK4), (ND, NT)
CHANGED = [c for c in git("diff", "--name-only", PM, MC, "--", "scripts", "app").split(NL) if c]
assert CHANGED == [TESTF], CHANGED      # scripts/、app/ 只多了那一条测试
# 验收清单和演示脚本真正调到的脚本所在的目录相对 PM 一个文件都没改（和 m36、m37 同一个查法）
ACC = rd(ROOT + "/" + EVD + "m15-wait-window-2026-12-09/scripts/accept.sh"); DEMO = rd(ROOT + "/scripts/demo/demo-run.sh")
CALLS = sorted(set(re.findall(r"(m\d+-[a-z0-9-]+-2026-12-\d\d)/(scripts/[A-Za-z0-9_./-]+\.sh)", ACC + DEMO))); CALLDIRS = sorted(set(d for d, _ in CALLS))
assert len(CALLS) == 10 and len(CALLDIRS) == 7, (CALLS, CALLDIRS)
NCALL = len([c for c in git("diff", "--name-only", PM, MC, "--", *(EVD + d for d in CALLDIRS), "scripts/demo").split(NL) if c]); assert NCALL == 0, NCALL
MERGE = NL.join([
    "PR #80（第 45 轮阶段收尾）的合并记录。mk38.py 生成。前几行的时刻：gh 记的 mergedAt 是 UTC，后面的括号里换成机器当地时间（EST，UTC-5）；git log 那几行带着提交自己的时区。",
    "合并提交：" + FULL[0] + "（提交时刻 " + CT + "，换算过来是 " + CTZ + "；gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 20:47:26）",
    "父提交：" + FULL[1] + "（main，PR #79 的合并提交 " + PM + "）、" + FULL[2] + "（PR #80 的头 " + SH + "）",
    "树：" + TREE[0] + "（合并提交）、" + TREE[1] + "（" + SH + "）；相同",
    "PR #80 的三个提交（从新到旧）：" + "、".join(COMMITS) + "；相对 " + PM + " 改了 " + str(len(ALLF)) + " 个文件：证据目录里 " + str(NEV) + " 个，六个文档 " + str(ND) + " 个，work/ 下四份 " + str(NW) + " 个，测试 " + str(NT) + " 个（" + TESTF + "）",
    "scripts/、app/ 相对 " + PM + " 的改动：" + str(CHANGED) + "；清单和演示脚本调到的脚本所在的目录改了的文件数：" + str(NCALL),
    FENCE,
    '$ git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 5 ' + MC,
    git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "5", MC),
    FENCE,
    "gh pr view 80 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName：",
    FENCE,
    rd(Q + "pr-merge-80.json").strip(),
    FENCE,
]) + NL
assert '"number":80' in MERGE and PRJ["mergeCommit"]["oid"] in MERGE
# ---------------- 事实：合并后的回测
DR = lines(Q + "postmerge80.out"); assert DR[-1] == "driver rc=0" and DR[-2] == "POST-MERGE RESULT: PASS" and len(DR) == 11, DR
assert DR[0] == "scripts/ app/ 相对 " + PM + " 的改动：[ 1 file changed, 249 insertions(+)]" and DR[2].endswith("里的个数：0（0 就是清单不用重跑的依据）"), DR[:3]
DRV = rd(Q + "post-merge-80.sh"); assert DRV.count("verify-r45") == 4 and "verify-r44" not in DRV and "W=/tmp/bot-wt/r46pm80c" in DRV and "RUN=/tmp/r45-run/postmerge80" in DRV
PY = lines(P + "pytest.txt"); PYS = [l for l in PY if re.match(r"^\d+ (passed|failed)", l)][-1]; PYT0, PYL0 = head(P + "pytest.txt")
assert PYS == "483 passed, 11 subtests passed in 218.65s (0:03:38)" and PY[-1] == "pytest rc=0" and MC + "（PR #80；三个提交，合并之后的回测" in PY[0], (PYS, PY[-1], PY[0][:60])
assert dl(DR, "全量：") == PYS + " pytest rc=0"
MCk = lines(P + "model-check.txt"); MCS = [l for l in MCk if "pass=" in l][-1]; MCT = moment(P + "model-check.txt")
assert MCS.replace(" ", "") == "pass=15fail=0" and MCk[-1] == "model_check rc=0" and dl(DR, "model_check：") == MCS + " model_check rc=0", (MCS, MCk[-1])
G = lines(P + "doc-guards.txt"); GSUM = [l for l in G if " passed" in l][-1]; GT = moment(P + "doc-guards.txt")
assert GSUM == "42 passed in 2.43s" and G[-1] == "guards rc=0" and dl(DR, "文档守卫：") == GSUM + " guards rc=0", (GSUM, G[-1])
V = lines(P + "verify.txt"); VT = moment(P + "verify.txt")
VB, VBD, VC, VCD = only(V, "docs-r45b --strict-first："), only(V, "docs-r45b 再干跑："), only(V, "docs-r45c --strict-first："), only(V, "docs-r45c 再干跑：")
assert VB.endswith("rc=0；已写 6 个文件；已改 24、新加 3、已有 0") and VBD.endswith("rc=0；干跑 6 个文件；已改 0、新加 0、已有 27"), (VB, VBD)
assert VC.endswith("rc=0；已写 9 个文件；已改 22、新加 2、已有 0") and VCD.endswith("rc=0；干跑 9 个文件；已改 0、新加 0、已有 24"), (VC, VCD)
assert only(V, "m37 重出：").endswith("rc=0；这一页和重出来的一样（188 行，71 个文件）") and re.search(r"K-086 的守卫：rc=0；5 passed in [0-9.]+s$", only(V, "K-086 的守卫：")) and "rc=0；REGEN RESULT: PASS" in only(V, "五个重出的页、六个清单、m31 的方法："), V[-5:]
assert "和提交里的逐字节相同" in NL.join(V) and "检出还原干净" in V and V[-2:] == ["VERIFY RESULT: PASS", "verify-r45 rc=0"], V[-3:]
assert dl(DR, "核对脚本：") == "检出还原干净 VERIFY RESULT: PASS verify-r45 rc=0", dl(DR, "核对脚本：")
SUMS = lines(P + "sums.txt"); NSUM = len(SUMS); assert NSUM == 48 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS) and dl(DR, "清单：") == "48 个目录 rc=0", SUMS[-1]
NMAN = len([p for p in glob.glob(ROOT + "/" + EVD + "*/SHA256SUMS") if not (re.match(r"m(\d+)-", p.split("/")[-2]) and int(re.match(r"m(\d+)-", p.split("/")[-2]).group(1)) > 38)]); assert NMAN - (1 if os.path.isfile(D + "SHA256SUMS") else 0) == 48, NMAN      # 这一带清单的证据目录：PR #80 合并之后是 48 个，这一页入库之后 49 个；只数到这一页，后面再加的 m39 起的页不算（product-audit-047 这样不带 m 编号的目录照算；第 46 轮补的）
TESTN = "test_every_manifest_verifies_inside_its_own_directory"; assert TESTN in rd(ROOT + "/scripts/tests/evidence_checksums_test.py")
END = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", DR[8]); assert END, DR[8]
assert PYT0[-8:] < END.group(2) and MCT < END.group(2) and GT < END.group(2) and VT < END.group(2), (PYT0, MCT, GT, VT, END.group(2))
assert PRJ["mergedAt"][11:19] < PYT0[-8:], (PRJ["mergedAt"], PYT0)      # 当地时间比 UTC 早 5 小时：合并 20:47:26，全量起跑 20:47:56
# ---------------- 事实：最后一个提交合并之前的整遍（8ddf36e5）
DR2 = lines(Q + "premerge80c.out"); assert DR2[-1] == "driver rc=0" and DR2[-2] == "PRE-MERGE RESULT: PASS" and len(DR2) == 11, DR2
assert DR2[0] == "scripts/ app/ 相对 " + C2 + " 的改动：[ 1 file changed, 12 insertions(+), 5 deletions(-)]" and DR2[1] == "scripts/、app/ 里相对 " + C2 + " 改了的文件：[" + TESTF + " ]", DR2[:2]
PMD = rd(Q + "pre-merge-80c.sh"); assert PMD.count("verify-r45") == 4 and "W=/tmp/bot-wt/r46pm80c" in PMD and "B=0a080610" in PMD
PY2 = lines(P2 + "pytest.txt"); PYS2 = [l for l in PY2 if re.match(r"^\d+ (passed|failed)", l)][-1]; PY2T0, PY2L0 = head(P2 + "pytest.txt")
assert PYS2 == "483 passed, 11 subtests passed in 219.42s (0:03:39)" and PY2[-1] == "pytest rc=0" and SH in PY2[0] and dl(DR2, "全量：") == PYS2 + " pytest rc=0", (PYS2, PY2[0][:70])
MC2 = lines(P2 + "model-check.txt"); MCS2 = [l for l in MC2 if "pass=" in l][-1]; MC2T = moment(P2 + "model-check.txt"); assert MCS2 == MCS and MC2[-1] == "model_check rc=0"
G2 = lines(P2 + "doc-guards.txt"); GSUM2 = [l for l in G2 if " passed" in l][-1]; G2T = moment(P2 + "doc-guards.txt"); assert GSUM2 == "42 passed in 2.85s"
V2 = lines(P2 + "verify.txt"); V2T = moment(P2 + "verify.txt"); assert V2[-2:] == ["VERIFY RESULT: PASS", "verify-r45 rc=0"]
SUMS2 = lines(P2 + "sums.txt"); assert len(SUMS2) == 48 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS2)
END2 = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", DR2[8]); assert END2, DR2[8]
assert END2.group(2) < PYT0[-8:], (END2.group(2), PYT0)      # 合并之前的整遍先收，才合并
# ---------------- 事实：第三次复查（review46-3，在 8ddf36e5 上）
for rel in OWN: own(rel)
REV3 = own_rd("reviews/review46-3.md"); RVL3 = len(REV3.rstrip(NL).split(NL)); RVS3 = sha16(D + "reviews/review46-3.md")
assert REV3.startswith("通过；阻塞 0 条、不阻塞 4 条（都是处置之后残留的小处") and RVL3 == 57 and RVS3 == "4ecdfd18c9602001" and all(("N%d" % k) in REV3 for k in range(1, 5)), (RVL3, RVS3)
RVT3 = own_mt("reviews/review46-3.md", mtime(W + "review46-3.md") if os.path.isfile(W + "review46-3.md") else "20:45:40")
RPD3 = own_rd("reviews/review46-3-prompt.md"); RPL3 = len(RPD3.rstrip(NL).split(NL)); RPS3 = sha16(D + "reviews/review46-3-prompt.md"); assert SH in RPD3
REV4 = own_rd("reviews/review46-4.md").rstrip(NL).split(NL); RVS4 = sha16(D + "reviews/review46-4.md")      # 第四次核对（在这一笔的第一个提交 C1P 上；新请的一位）
assert REV4[0] == "通过；阻塞 0 条、不阻塞 10 条。" and len(REV4) == 74 and RVS4 == "79d5418b4c52c4fe" and C1P in NL.join(REV4), (REV4[0], len(REV4), RVS4)
RPD4 = own_rd("reviews/review46-4-prompt.md"); RPL4 = len(RPD4.rstrip(NL).split(NL)); assert C1P in RPD4
# K-055 的数（第三次复查按登记的数法数的；审查者数的，作者没有再数）
assert "8996cd52 → 61/59" in REV3 and "ba8a23b7 → 70/67" in REV3 and "8ddf36e5 → 71/68" in REV3
# ---------------- README
A("# m38 · PR #80（第 45 轮阶段收尾）的合并记录和合并后的回测")
A("")
A("一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：")
A("")
A("1. **PR #80 合并。** 合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 20:47:26；父提交 " + T(PM) + "（主线，PR #79 的合并提交）和 " + T(SH) + "（PR #80 的头）；树和 " + T(SH) + " 的相同；" + T("merge.txt") + "）。合并那一下只留下退出码那一行（" + T("pr-merge.txt") + "；gh 自己的输出没有留）。PR 一共三个提交（" + "、".join(T(c) for c in COMMITS) + "），相对 " + T(PM) + " 改了 " + str(len(ALLF)) + " 个文件：证据目录里 " + str(NEV) + " 个，六个文档 " + str(ND) + " 个，" + T("work/") + " 下四份 " + str(NW) + " 个（交接、阶段报告、" + T("LEARNINGS.md") + "、" + T("T28b.md") + " 的回执），测试 1 个（" + T(TESTF) + "）。")
A("2. **合并后回测（在 " + T(MC) + " 的干净检出上，" + T(PYT0[-8:]) + " 起跑、" + T(END.group(2)) + " 收）。** 全量 " + T(PYS) + "，rc=0（" + T("pytest.txt") + "）；model_check " + T(MCS) + "（" + T("model-check.txt") + "）；四个文档守卫 " + T(GSUM) + "（" + T("doc-guards.txt") + "）；m37 入库的核对脚本 " + T("verify-r45.sh") + " PASS（" + T("verify.txt") + "）；48 个带清单的证据目录 " + T("sha256sum -c") + " 都是 rc=0（" + T("sums.txt") + "）；" + T("POST-MERGE RESULT: PASS") + "（" + T("driver.out") + "）。合并提交的树和 " + T(SH) + " 的相同，所以这些数也就是 " + T(SH) + " 的数。")
A("3. **入库的验收清单没有重跑。** 相对 " + T(PM) + " 的改动只有上面那四类（第 3 节），验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些；清单在 " + T("4eedec91") + " 上跑过两遍，都是 14 步一致（m35）。")
A("")
A("产品代码、安装器、教程、判据脚本都没动，" + T("scripts/") + "、" + T("app/") + " 里只多了一条文档守卫的测试。这一页是第 45 轮收尾那一笔（PR #81）的证据：PR #80 自己的内容（证据页 m37、整段只读审查 review46-1、复查 review46-2 和它们的处置）见 " + T(EVD + "m37-stage-close-2026-12-12/README.md") + "；第三次复查（review46-3）和它四条残留的处置在第 4 节。读数都是脚本（" + T("patches/mk38.py") + "）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。")
A("")
A("## 1. 合并")
A("")
A("合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 20:47:26）；父提交是 " + T(PM) + "（主线，PR #79 的合并提交）和 " + T(SH) + "（PR #80 的头）；合并提交的树和 " + T(SH) + " 的相同——主线在 PR #79 合并之后没有别的改动。合并记录全文（提交、父提交、树、git log、gh 的那一份 json）在 " + T("merge.txt") + "。合并之前：最后一个提交 " + T(SH) + " 的整遍通过（2b 节），第三次复查通过（第 4 节）。")
A("")
A("## 2. 合并后回测（都在合并提交的干净检出上）")
A("")
A("游离检出在 " + T(MC) + " 上，跑之前 " + T("git status --porcelain") + " 为空；驱动是 " + T("patches/post-merge-80.sh") + "（作者的输出在 " + T("driver.out") + "）。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。")
A("")
A("| 项 | 结果 | 起跑时刻，负载（1、5、15 分钟） | 原件 |")
A("|---|---|---|---|")
A("| 全量 pytest（" + T("scripts/tests") + "） | " + T(PYS) + "，rc=0 | " + T(PYT0[-8:]) + "，" + T(PYL0) + " | " + T("pytest.txt") + " |")
A("| model_check | " + T(MCS) + "，rc=0 | " + T(MCT) + " | " + T("model-check.txt") + " |")
A("| 四个文档守卫 | " + T(GSUM) + "，rc=0 | " + T(GT) + " | " + T("doc-guards.txt") + " |")
A("| 入库的核对脚本 " + T("m37/patches/verify-r45.sh") + " | PASS：docs-r45b.py「" + VB.split("；", 2)[2] + "」、再干跑「" + VBD.split("；", 1)[1] + "」；docs-r45c.py「" + VC.split("；", 2)[2] + "」、再干跑「" + VCD.split("；", 1)[1] + "」；六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同；m37 重出一样（188 行，71 个文件）；守卫 5 passed；" + T("k086-regen.sh") + " PASS | " + T(VT) + " | " + T("verify.txt") + "、" + T("verify/verify.out") + " |")
A("| 带清单的证据目录 | " + str(NSUM) + " 个 " + T("sha256sum -c") + " 都是 rc=0（PR #80 合并之后一共 " + str(NSUM) + " 个；这一页入库之后 " + str(NSUM + 1) + " 个） | — | " + T("sums.txt") + " |")
A("")
A("收尾时检出干净（" + T("git status --porcelain") + " 为空），负载 " + T(END.group(1)) + "，" + T(END.group(2)) + "（" + T("driver.out") + "）。合并提交的树和 " + T(SH) + " 的相同，所以这些数也就是 " + T(SH) + " 的数。驱动开头自己算的三行（" + T("driver.out") + " 的头三行）：" + T(DR[0]) + "；" + T(DR[1]) + "；" + T(DR[2]) + "。")
A("")
A("### 2b. 最后一个提交合并之前的整遍（" + T(SH) + " 的干净检出上）")
A("")
A("PR #80 的第三个提交 " + T(SH) + " 推上去之后、请第三次复查的同时跑的（驱动 " + T("patches/pre-merge-80c.sh") + "；这一份只读，不在这一页重跑）：全量 " + T(PYS2) + "（" + T(PY2T0[-8:]) + " 起跑，" + T(PY2L0) + "）；model_check " + T(MCS2) + "；四个文档守卫 " + T(GSUM2) + "；" + T("verify-r45.sh") + " PASS；48 个目录的清单 rc=0；相对 " + T(C2) + " 的改动里 " + T("scripts/") + "、" + T("app/") + " 只有那一条测试，不在证据目录、六个文档、那一条测试、三份工作文件和 T28b 的回执里的改动数 0；" + T(PY2T0[-8:]) + " 起跑、" + T(END2.group(2)) + " 收（负载 " + T(END2.group(1)) + "）。原件在 " + T("premerge/") + "（" + "、".join(T("premerge/" + f) for f in ("driver.out", "pytest.txt", "model-check.txt", "doc-guards.txt", "verify.txt", "sums.txt")) + "）。合并提交的树和 " + T(SH) + " 相同，这一遍的读数和第 2 节是同一个树上的两遍。原件的抬头（" + T("premerge/pytest.txt") + " 第 1 行和驱动里对应的那一行）把 " + T(SH) + " 写成「PR #80 的第二个提交」——那一份驱动是照第二个提交那一遍改的，抬头没有跟着改；实际是第三个提交（第四次核对 review46-4 指出）。原件不改。")
A("")
A("## 3. 验收清单没有重跑的依据")
A("")
A("相对 " + T(PM) + " 的全部改动只有四类：证据目录 " + str(NEV) + " 个文件、六个文档 " + str(ND) + " 个、" + T("work/") + " 下四份（" + "、".join(T(f) for f in WORK4) + "）、一条测试（" + T(TESTF) + "）——共 " + str(len(ALLF)) + " 个，" + T("patches/mk38.py") + " 里有断言。验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些（清单第 1 步是全量 pytest，里面的文档守卫读六个文档和证据页、evidence_checksums_test 读证据目录的清单——那一步在合并提交上跑过了，就是第 2 节的全量）。验收清单（m15 的 " + T("scripts/accept.sh") + "）和演示脚本（" + T("scripts/demo/demo-run.sh") + "）调到的脚本在这几个目录里：" + "、".join(T(d) for d in CALLDIRS) + "；这些目录和 " + T("scripts/demo") + " 相对 " + T(PM) + " 一个文件都没改（" + T("patches/mk38.py") + " 里也有断言）。清单上一次整遍跑是 PR #77 合并之后在 " + T("4eedec91") + " 上的两遍，都是 14 步一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 " + T("accept-run.sh") + "（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。")
A("")
A("## 4. 第三次复查（review46-3，在 " + T(SH) + " 上）和它的处置")
A("")
A("第三个提交推上去之后请的复查：还是 review-r46a 那一位（接着前两次的上下文），只核 C1 到 C10 的处置和有没有改出新错。任务书 " + T("reviews/review46-3-prompt.md") + "（" + str(RPL3) + " 行，sha16 " + T(RPS3) + "），结论 " + T("reviews/review46-3.md") + "（" + str(RVL3) + " 行，sha16 " + T(RVS3) + "）。结论：**通过，阻塞 0 条、不阻塞 4 条**。")
A("")
A("它核过的：C1 到 C10 和顺带那一条都处置了（逐条）；守卫补上裸名字之后 5 passed、" + T("gaps()") + " 还是 6 页 53 处、34 页——多拉进来的一页是 m9-first-run，另 7 页多 13 份脚本，都写到了；第三版的测试放到 " + T(C2) + " 上红在 m37，它复现了；K-055 按登记的数法数是 8996cd52 上 61 行、59 个文件，" + T(C1) + " 上 70 行、67 个文件，" + T(SH) + " 上 71 行、68 个文件；" + T("verify-r45.sh") + " 它跑了一遍 PASS；m37 重出一样；新增行的凭证扫描 0 命中；H-295 到 H-299 各格属实。它没核的：全量、model_check、验收清单、演示、20 单元；" + T("docs-r45c.py") + " 没有通读（重放经 " + T("verify-r45.sh") + "）。")
A("")
A("| 条 | 它指出的 | 处置（这一笔） |")
A("|---|---|---|")
A("| N1 | ACCEPTANCE 表头改成「多数行的提交号写在证据列里」还是说满：证据列带提交号的只有 AC-1、AC-6、AC-8、AC-10 四行，AC-2 的在「怎么验」列，AC-9 引的是文档 | 改成「四行的提交号写在证据列里，AC-2 的写在「怎么验」列，其余各行没有写提交号」；记 H-300 |")
A("| N2 | PLAN 的 K-055 行「70 行、67 个文件」是 " + T(C1) + " 上的数，没写提交号；" + T(SH) + " 上是 71 行、68 个文件 | 两个提交上的数都写上，并写明是审查者按登记的数法数的、每收一批证据脚本就多几行；记 H-301 |")
A("| N3 | 更新说明里「m37 的 README 里两处错」，实为三处（C2、C8、C9） | 改成三处；记 H-302 |")
A("| N4 | m37 的 3c 节「docs-r45b.py 改了一处文字」，实际四处（为守卫改的一处，跟着 34 页和更新说明的说法改的三处） | m37 的 3c 节和 work/LOG.md 那一句改成四处（m37 的生成脚本 " + T("patches/patch-mk37g.py") + " 改，重出）；记 H-302 |")
A("")
A("### 4b. 第四次核对（review46-4，在这一笔的第一个提交 " + T(C1P) + " 上；新请的一位）")
A("")
A("这一笔的第一个提交推上去之后请的核对（上一位审查者这次上下文用满了、没有看完，换了一位新请的；任务书 " + T("reviews/review46-4-prompt.md") + "，" + str(RPL4) + " 行，sha16 " + T(sha16(D + "reviews/review46-4-prompt.md")) + "；结论 " + T("reviews/review46-4.md") + "，" + str(len(REV4)) + " 行，sha16 " + T(RVS4) + "）：通过；阻塞 0 条、不阻塞 10 条（新错 7、残留 3）。"
  "它核过：N1 到 N4 的处置；" + T("merge.txt") + " 和 git 一致，这一页 26 个文件和原件 sha256 相同；m37 三个脚本的改法没有改变以前的文档——在干净克隆里用改过的 " + T("docs-r45b.py") + "、" + T("docs-r45c.py") + " 重放，九个文件和 " + T(SH) + " 逐字节相同；" + T("verify-r46.sh") + " PASS；幻觉日志 302 条的分类对；" + T("scripts/") + "、" + T("app/") + " 一个文件没动，新增行的凭证扫描 0 命中。"
  "十条的处置（第二个提交）：" + T("work/LOG.md") + " 里 PR #80 改动分类的两个数抄反（六个文档、work/ 下四份）；PLAN 的「主工作区快进」那一行没做的事打了勾；这一页把验收清单上一遍所在的提交写成 PR #78 的合并提交（实为 PR #77 的 " + T("4eedec91") + "）；" + T("work/LOG.md") + " 两处指错（「同 m37 第 3 节」、「读数记在 PLAN 那一行里」）；ACCEPTANCE 表头多一个右括号；这一页没有点出原件抬头的错（2b 节末尾）；交接的待办第 1 条和阶段报告里两处没跟上 PR #80 合并；" + T("patches/pre-merge-81.sh") + " 里照抄来的旧话。记 H-303 到 H-305。")
A("")
A("## 5. 没做的")
A("")
A("- 入库的验收清单、演示 3 遍、20 单元没有重跑（PR #80 和这一笔都没动代码、判据脚本和清单）。")
A("- 主工作区还没有快进到 " + T(MC) + "（另一个会话的暂存区里还有文件）。")
A("- 要用户拍板的 11 条和 M1 出口的补审还没有问清（三条已经在等答复）。")
A("- K-055 的三个数是审查者数的，作者没有再数。")
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
SRC = [("merge.txt", None), ("pr-merge.json", Q + "pr-merge-80.json"), ("pr-merge.txt", Q + "pr-merge-80.txt"), ("driver.out", Q + "postmerge80.out"),
       ("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("verify.txt", P + "verify.txt"), ("verify/verify.out", P + "verify/verify.out"), ("sums.txt", P + "sums.txt"),
       ("patches/post-merge-80.sh", Q + "post-merge-80.sh"), ("patches/pre-merge-80c.sh", Q + "pre-merge-80c.sh"),
       ("premerge/driver.out", Q + "premerge80c.out"), ("premerge/pytest.txt", P2 + "pytest.txt"), ("premerge/model-check.txt", P2 + "model-check.txt"),
       ("premerge/doc-guards.txt", P2 + "doc-guards.txt"), ("premerge/verify.txt", P2 + "verify.txt"), ("premerge/sums.txt", P2 + "sums.txt"),
       ("reviews/review46-3.md", None), ("reviews/review46-3-prompt.md", None),
       ("patches/mk38.py", None), ("patches/docs-r46a.py", None), ("patches/build-56.sh", None), ("patches/verify-r46.sh", None), ("patches/msg-r46a.txt", None),
       ("patches/patch-mk37g.py", None), ("patches/pre-merge-81.sh", None),
       ("patches/build-57.sh", None), ("patches/msg-r46b.txt", None), ("patches/patch-2.py", None),
       ("reviews/review46-4.md", None), ("reviews/review46-4-prompt.md", None)]
DESC = {"merge.txt": "合并记录（mk38.py 用 git 和 pr-merge.json 生成）", "pr-merge.json": "合并之后读到的 gh pr view 80 的那一份",
        "pr-merge.txt": "合并那一下留下的退出码那一行（gh pr merge 80 --merge；gh 自己的输出没有留）", "driver.out": "post-merge-80.sh 的输出：范围核对的几行、回测的汇总行和裁决",
        "pytest.txt": "第 2 节的全量输出", "model-check.txt": "第 2 节的 model_check 输出", "doc-guards.txt": "第 2 节的四个文档守卫",
        "verify.txt": "m37 入库的核对脚本 verify-r45.sh 在合并提交上的输出和退出码", "verify/verify.out": "它自己写的那一份汇总", "sums.txt": "48 个带清单的证据目录的 sha256sum -c",
        "post-merge-80.sh": "合并后回测的驱动（第 2 节；照 pre-merge-80c.sh 改的，核对脚本那一步用的是 m37 的 verify-r45.sh）",
        "pre-merge-80c.sh": "最后一个提交合并之前那一遍的驱动（2b 节；照 pre-merge-80b.sh 改的）",
        "driver.out": "post-merge-80.sh 的输出：范围核对的几行、回测的汇总行和裁决",
        "review46-3.md": "第三次复查的结论（在 8ddf36e5 上；第 4 节；原件在 /tmp/r46-run，不在时只用树里的这一份）", "review46-3-prompt.md": "第三次复查的任务书",
         "build-57.sh": "这一笔第二个提交的入库脚本（在 e1f4c624 上跑；其余同 build-56.sh）", "msg-r46b.txt": "这一笔第二个提交的提交说明", "patch-2.py": "第二次提交要改的那几处（改 mk38.py、pre-merge-81.sh、docs-r46a 的正文）",
         "review46-4.md": "第四次核对的结论（在这一笔的第一个提交上，新请的一位；4b 节；原件在 /tmp/r46-run，不在时只用树里的这一份）", "review46-4-prompt.md": "第四次核对的任务书",
        "mk38.py": "入库和写这一页（这一笔自己的脚本、说明和复查的原件：原件在 /tmp/r46-run，不在时只用树里的这一份）", "docs-r46a.py": "这一笔的文档脚本",
        "build-56.sh": "这一笔的入库脚本（在 7ef6e23e 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
        "verify-r46.sh": "这一笔的核对脚本：六个文档、阶段报告、交接、T28b 的回执退回去，依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py，要和提交里的逐字节相同；m37、m38 重出一样；守卫；清单",
        "premerge/driver.out": "最后一个提交合并之前那一遍的汇总行和裁决（pre-merge-80c.sh 的输出）", "premerge/pytest.txt": "2b 节的全量输出", "premerge/model-check.txt": "2b 节的 model_check 输出",
        "premerge/doc-guards.txt": "2b 节的四个文档守卫", "premerge/verify.txt": "m37 入库的核对脚本在 8ddf36e5 上的输出和退出码", "premerge/sums.txt": "2b 节的 48 个带清单的证据目录的 sha256sum -c",
        "msg-r46a.txt": "这一笔的提交说明", "patch-mk37g.py": "给 m37 的生成脚本改 3c 节那一句（复查的 N4）", "pre-merge-81.sh": "这一笔合并之前那一遍的驱动（读数写在 PR #81 的正文里，不进这一页）"}
for rel, src in SRC:
    if rel == "merge.txt":      # 这一份是脚本生成的
        p = D + rel
        if os.path.isfile(p):
            if rd(p) == MERGE: continue
            assert WRITE, "树里的 merge.txt 和重出来的不一样"
        else:
            assert WRITE, "树里还没有 merge.txt，要先 --write"
        io.open(p, "w", encoding="utf-8").write(MERGE)
        continue
    if src is None:
        own(rel)
        continue
    p = D + rel; b = open(src, "rb").read()
    if os.path.isfile(p):
        if open(p, "rb").read() == b: continue
        assert WRITE, ("树里入库的和原件不一样", rel)
    else:
        assert WRITE, ("树里还没有这一份，要先 --write", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(src, p)
for rel, src in SRC:
    A("| " + T(rel) + " | " + DESC[rel if rel in DESC else rel.split("/")[-1]] + " |")      # patches/、premerge/ 下的在 DESC 里按文件名记；premerge/driver.out 单独记在上面
A("")
A("## 复现")
A("")
A("这一页的读数来自 PR #80 合并之后的那一遍和它最后一个提交合并之前的那一遍，两遍的原件在 " + T("/tmp/r45-run") + "（合并记录、两个驱动、两遍的输出）；这一笔自己的脚本和第三次复查的原件在 " + T("/tmp/r46-run") + "；驱动里游离检出的位置在 " + T("/tmp/bot-wt") + " 下（post-merge-80.sh、pre-merge-80c.sh 写死的）。这些目录清掉之后：只比对会失败（回测的原件没有回退），这一页的文件照样在树里。重出这一页（只比对）：")
A("")
A(FENCE)
A("python3 work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/patches/mk38.py .        # 要 /tmp/r45-run 在（合并记录、回测的原件、两个驱动）；这一笔自己的脚本在 /tmp/r46-run，不在就只用树里的")
A("bash work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/patches/verify-r46.sh . /tmp/m38-verify   # 六个文档、阶段报告、交接、T28b 的回执退回去依次重放三个文档脚本，要和提交里的逐字节相同；m37、m38 重出一样；守卫、全部清单。要 /tmp/r46-run、/tmp/r45-run、/tmp/r44-run、/tmp/r43-run、/tmp/r32-run 在（k086-regen.sh 要的那几个目录见 m37 的「复现」）")
A(FENCE)
A("")
A("重出清单用 m32 入库的 " + T("mksums.py") + "（原件在 " + T("/tmp/r32-run") + "）。合并后回测的驱动 " + T("patches/post-merge-80.sh") + " 写死了开发机的路径和游离检出的位置，照着改，别原样跑（用法在它的头注释里）。")
A("")
def NFILES(): return sum(len(fs) for _, _, fs in os.walk(D)) - (1 if os.path.isfile(D + "SHA256SUMS") else 0)      # 连子目录一起数，不算清单自己
RD = D + "README.md"
old = rd(RD) if os.path.isfile(RD) else None
new = NL.join(L) + NL
if old == new:
    print("这一页和重出来的一样（%d 行，%d 个文件）" % (len(L), NFILES()))
    if not WRITE: sys.exit(0)
else:
    assert WRITE, "这一页和重出来的不一样"
    io.open(RD, "w", encoding="utf-8").write(new)
    print("这一页重写了（%d 行）" % len(L))
