#!/usr/bin/env python3
"""m40（第 46 轮收尾，PR #83）：PR #82（第 46 轮，补记 PR #81 的那一笔）的合并记录和合并后的回测（全量、model_check、四个文档守卫、入库的核对脚本、全部带清单的证据目录），都在合并提交的干净检出上跑；
另有它三个提交合并之前的那三遍、第三个提交的确认（review47-3）和它两条小处的处置。
这一笔（PR #83）只动证据和文档：入库的验收清单没有重跑——相对 1add7b5c 的改动只有证据、六个文档里的五个和交接，验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些——
第 1 步的全量 pytest 读六个文档和证据目录的清单，那一步在合并提交上跑过了；清单在 4eedec91 上跑过两遍（m35）。
读数都是脚本从输出文件和 git 里读出来的；前两个提交合并之前那两遍只留了汇总行（逐项输出被后一遍盖掉了），没有原件的数这一页不写。
用法：mk40.py <检出> [--write]"""
import glob, hashlib, io, json, os, re, shutil, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96); FENCE = BT * 3; NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m40-merge-82-2026-12-12/"
D = ROOT + "/" + E
Q = "/tmp/r47-run/"; P = Q + "postmerge82/"; P3 = Q + "premerge82/"; W = "/tmp/r48-run/"
PM, MC, SH, C2, C1 = "52ac7fd5", "1add7b5c", "7bdfd468", "dd32784e", "c97ee0f5"      # 之前的主线（PR #81 的合并提交）、合并提交、PR #82 的头、它的第二个、第一个提交
EVD = "work/p10-product-polish/evidence/"
WORK2 = ["work/HANDOFF.md", "work/p10-product-polish/STAGE-REPORT-2026-12-12.md"]
DOCS6 = ["work/LOG.md", "work/p10-product-polish/PLAN.md", "docs/product/ACCEPTANCE.md", "docs-public/RELEASE-NOTES.md", "docs/product/AI-HALLUCINATION-LOG.md", "docs/product/KNOWN-ISSUES.md"]
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def rd(p): return io.open(p, encoding="utf-8").read()
def lines(p): return rd(p).rstrip(NL).split(NL)
def only(ls, pre):
    x = [l for l in ls if l.startswith(pre)]
    assert len(x) == 1, (pre, len(x))
    return x[0]
def dl(ls, key): return only(ls, key)[len(key):].strip()
def sha16(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def tail_line(ls, n):      # 汇总输出里某一行的末尾三项（结论、rc）
    return " ".join(ls[n].split("：", 1)[1].split()[-2:])
# 这一笔自己的脚本、说明和确认的原件：原件在 /tmp/r48-run（和 m36 到 m39 同一个规矩）。在就以它为准（--write 入库；只比对时要逐字节相同），不在就只用树里入库的那一份。
OWN = {"patches/mk40.py": W + "mk40.py", "patches/docs-r48a.py": W + "docs-r48a.py", "patches/build-61.sh": W + "build-61.sh", "patches/verify-r48.sh": W + "verify-r48.sh",
       "patches/msg-r48a.txt": W + "msg-r48a.txt", "patches/patch-m39.py": W + "patch-m39.py", "patches/pre-merge-83.sh": W + "pre-merge-83.sh",
       "patches/build-62.sh": W + "build-62.sh", "reviews/review48-1.md": W + "review48-1.md", "reviews/review48-1-prompt.md": W + "review48-1-prompt.md",
       "reviews/review47-3.md": W + "review47-3.md", "reviews/review47-3-prompt.md": W + "review47-3-prompt.md"}
def put(rel, data):
    p = D + rel
    if os.path.isfile(p):
        if open(p, "rb").read() == data: return
        assert WRITE, ("树里入库的和重出来的不一样", rel)
    else:
        assert WRITE, ("树里还没有这一份，要先 --write", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(data)
def own(rel):
    tmp, p = OWN[rel], D + rel
    if not os.path.isfile(tmp):
        assert os.path.isfile(p), ("树里入库的那一份和 /tmp/r48-run 里的都不在", rel)
        return
    put(rel, open(tmp, "rb").read())
def own_rd(rel):
    own(rel); return rd(D + rel)
L = []
def A(s): L.append(s)
# ---------------- 事实：合并
PRJ = json.loads(rd(Q + "pr-merge-82.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 82 and PRJ["mergedAt"] == "2026-12-13T04:23:08Z" and PRJ["baseRefName"] == "main", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
assert lines(Q + "pr-merge-82.txt") == ["gh pr merge rc=0"], lines(Q + "pr-merge-82.txt")      # 合并那一下只留下退出码那一行（gh 自己的输出没有留）
FULL = git("rev-parse", MC, MC + "^", MC + "^2").split(NL)
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert FULL[1] == git("rev-parse", PM) and FULL[2] == git("rev-parse", SH) and TREE[0] == TREE[1], (FULL, TREE)
CT = git("log", "-1", "--format=%cI", MC); assert CT == "2026-12-13T12:23:07+08:00", CT      # 合并提交带着 +08:00 的时区，换算过来是 04:23:07Z，和 gh 记的差一秒（四舍五入）
COMMITS = [l.split()[0] for l in git("log", "--format=%h %p", PM + ".." + SH).split(NL)]
assert COMMITS == [SH, C2, C1], COMMITS      # PR #82 一共三个提交，从新到旧
ALLF = [f for f in git("diff", "--name-only", PM, MC).split(NL) if f]
def cls(f): return "证据" if f.startswith(EVD) else ("六个文档" if f in DOCS6 else ("work 的两份" if f in WORK2 else "别的"))
BAD = [f for f in ALLF if cls(f) == "别的"]; assert BAD == [], BAD
NEV = sum(1 for f in ALLF if cls(f) == "证据"); NW = sum(1 for f in ALLF if cls(f) == "work 的两份"); ND = sum(1 for f in ALLF if cls(f) == "六个文档")
assert (ND, NW) == (5, 2) and set(f for f in ALLF if cls(f) == "六个文档") == set(DOCS6) - {"docs/product/KNOWN-ISSUES.md"} and NEV + ND + NW == len(ALLF), (NEV, ND, NW, len(ALLF))
CHANGED = [c for c in git("diff", "--name-only", PM, MC, "--", "scripts", "app").split(NL) if c]
assert CHANGED == [], CHANGED      # scripts/、app/ 一个文件都没动
ACC = rd(ROOT + "/" + EVD + "m15-wait-window-2026-12-09/scripts/accept.sh"); DEMO = rd(ROOT + "/scripts/demo/demo-run.sh")
CALLS = sorted(set(re.findall(r"(m\d+-[a-z0-9-]+-2026-12-\d\d)/(scripts/[A-Za-z0-9_./-]+\.sh)", ACC + DEMO))); CALLDIRS = sorted(set(d for d, _ in CALLS))
assert len(CALLS) == 10 and len(CALLDIRS) == 7, (CALLS, CALLDIRS)
NCALL = len([c for c in git("diff", "--name-only", PM, MC, "--", *(EVD + d for d in CALLDIRS), "scripts/demo").split(NL) if c]); assert NCALL == 0, NCALL
MERGE = NL.join([
    "PR #82（第 46 轮，补记 PR #81 的那一笔）的合并记录。mk40.py 生成。gh 记的 mergedAt 是 UTC，括号里换成机器当地时间（EST，UTC-5）；git log 那几行带着提交自己的时区。",
    "合并提交：" + FULL[0] + "（提交时刻 " + CT + "，换算过来是 04:23:07Z；gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 23:23:08）",
    "父提交：" + FULL[1] + "（main，PR #81 的合并提交 " + PM + "）、" + FULL[2] + "（PR #82 的头 " + SH + "）",
    "树：" + TREE[0] + "（合并提交）、" + TREE[1] + "（" + SH + "）；相同",
    "PR #82 的三个提交（从新到旧）：" + "、".join(COMMITS) + "；相对 " + PM + " 改了 " + str(len(ALLF)) + " 个文件：证据目录里 " + str(NEV) + " 个，六个文档里的五个 " + str(ND) + " 个（KNOWN-ISSUES 没动），work/ 下两份 " + str(NW) + " 个（交接、阶段报告）",
    "scripts/、app/ 相对 " + PM + " 的改动：[]；清单和演示脚本调到的脚本所在的目录改了的文件数：" + str(NCALL),
    FENCE,
    '$ git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 5 ' + MC,
    git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "5", MC),
    FENCE,
    "gh pr view 82 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName：",
    FENCE,
    rd(Q + "pr-merge-82.json").strip(),
    FENCE,
]) + NL
assert '"number":82' in MERGE and PRJ["mergeCommit"]["oid"] in MERGE
# ---------------- 事实：合并后的回测
DR = lines(Q + "postmerge82.out"); assert DR[-1] == "post-merge-82 driver rc=0" and DR[-2] == "POST-MERGE RESULT: PASS" and len(DR) == 11, DR
assert DR[0] == "scripts/ app/ 相对 " + PM + " 的改动：[]" and DR[1] == "scripts/、app/ 里相对 " + PM + " 改了的文件：[]" and DR[2].endswith("里的个数：0（0 就是清单不用重跑的依据）"), DR[:3]
DRV = rd(Q + "post-merge-82.sh"); assert DRV.count("verify-r47") == 4 and "W=/tmp/bot-wt/r48pm82" in DRV and "RUN=/tmp/r47-run/postmerge82" in DRV
PY = lines(P + "pytest.txt"); PYS = [l for l in PY if re.match(r"^\d+ (passed|failed)", l)][-1]
mh = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载 ([\d.]+ [\d.]+ [\d.]+)", PY[0]); assert mh, PY[0]
PYT0, PYL0 = mh.group(1), mh.group(2)
assert PYS == "483 passed, 11 subtests passed in 222.12s (0:03:42)" and PY[-1] == "pytest rc=0" and MC + "（PR #82；一个提交，合并之后的回测" in PY[0] and PYT0[-8:] == "23:24:05", (PYS, PY[-1], PY[0][:60], PYT0)
assert dl(DR, "全量：") == PYS + " pytest rc=0"
MCk = lines(P + "model-check.txt"); MCS = [l for l in MCk if "pass=" in l][-1]; MCT = re.search(r"(\d\d:\d\d:\d\d)", MCk[0]).group(1)
assert MCS.replace(" ", "") == "pass=15fail=0" and MCk[-1] == "model_check rc=0" and dl(DR, "model_check：") == MCS + " model_check rc=0", (MCS, MCk[-1])
G = lines(P + "doc-guards.txt"); GSUM = [l for l in G if " passed" in l][-1]; GT = re.search(r"(\d\d:\d\d:\d\d)", G[0]).group(1)
assert GSUM == "42 passed in 3.11s" and G[-1] == "guards rc=0" and dl(DR, "文档守卫：") == GSUM + " guards rc=0", (GSUM, G[-1])
V = lines(P + "verify.txt"); VT = re.search(r"(\d\d:\d\d:\d\d)", V[0]).group(1); assert V[-2:] == ["VERIFY RESULT: PASS", "verify-r47 rc=0"], V[-3:]
VA, VAD = only(V, "docs-r47a --strict-first："), only(V, "docs-r47a 再干跑：")
assert VA.endswith("rc=0；已写 7 个文件；已改 17、新加 4、已有 0") and VAD.endswith("rc=0；干跑 7 个文件；已改 0、新加 0、已有 21"), (VA, VAD)
assert "和提交里的逐字节相同" in NL.join(V) and "m39 重出：rc=0；这一页和重出来的一样（155 行，39 个文件）" in V and "带清单的证据目录：50 个，不过的 0 个" in V, V
assert dl(DR, "核对脚本：") == "检出还原干净 VERIFY RESULT: PASS verify-r47 rc=0", dl(DR, "核对脚本：")
SUMS = lines(P + "sums.txt"); NSUM = len(SUMS); assert NSUM == 50 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS) and dl(DR, "清单：") == "50 个目录 rc=0", SUMS[-1]
def counted(f):      # 带清单的目录：驱动数的是全部；这里只数到这一页——m 开头的页只数到 m40，不带编号的目录（product-audit-047）照数
    n = os.path.basename(os.path.dirname(f)); return (not re.match(r"^m\d+-", n)) or int(n[1:n.index("-")]) <= 40
NMAN = len([f for f in glob.glob(ROOT + "/" + EVD + "*/SHA256SUMS") if counted(f)])
assert NMAN - (1 if os.path.isfile(D + "SHA256SUMS") else 0) == 50, NMAN      # 带清单的证据目录：PR #82 合并之后是 50 个，这一页入库之后 51 个（只数到这一页）
END = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", DR[8]); assert END and END.group(2) == "23:28:05", DR[8]
assert "23:23:08" < PYT0[-8:] <= MCT <= GT <= VT < END.group(2), (PYT0, MCT, GT, VT, END.group(2))      # model_check 和守卫同一秒起跑      # 当地时间：合并 23:23:08，全量 23:24:05 起跑
# ---------------- 事实：三个提交合并之前的三遍（只留了汇总行；第三遍另有逐项原件）
def pre(out, t1):
    d = lines(Q + out); assert d[-1] == "pre-merge-82 driver rc=0" and d[-2] == "PRE-MERGE RESULT: PASS" and len(d) == 11, d[-3:]
    assert d[0] == DR[0] and d[1] == DR[1] and d[2].endswith("里的个数：0（0 就是清单不用重跑的依据；grep 的名单还放行了那一条测试、LEARNINGS.md 和 T28b.md 的回执——这一笔没动它们；相对 PR #81 的合并提交，scripts/、app/ 一个文件都没动）"), d[2]
    e = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", d[8]); assert e and e.group(2) == t1, d[8]
    return dl(d, "全量：").rsplit(" ", 2)[0], dl(d, "文档守卫：").rsplit(" ", 2)[0], e.group(1), e.group(2)
R1 = pre("premerge82.out", "22:14:33"); assert R1[0] == "483 passed, 11 subtests passed in 221.29s (0:03:41)" and R1[1] == "42 passed in 3.01s", R1
R2 = pre("premerge82b.out", "22:58:27"); assert R2[0] == "483 passed, 11 subtests passed in 222.10s (0:03:42)" and R2[1] == "42 passed in 3.00s", R2
R3 = pre("premerge82c.out", "23:19:24"); assert R3[0] == "483 passed, 11 subtests passed in 220.80s (0:03:40)" and R3[1] == "42 passed in 2.73s", R3
PY3 = lines(P3 + "pytest.txt"); mh3 = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载 ([\d.]+ [\d.]+ [\d.]+)", PY3[0])
assert SH in PY3[0] and mh3.group(1)[-8:] == "23:15:27" and PY3[-1] == "pytest rc=0" and [l for l in PY3 if re.match(r"^\d+ (passed|failed)", l)][-1] == R3[0]
V3 = lines(P3 + "verify.txt"); assert V3[-2:] == ["VERIFY RESULT: PASS", "verify-r47 rc=0"]
SUMS3 = lines(P3 + "sums.txt"); assert len(SUMS3) == 50 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS3)
assert R1[3] < R2[3] < mh3.group(1)[-8:] < R3[3] < "23:23:08" < PYT0[-8:], (R1[3], R2[3], mh3.group(1), R3[3])      # 第一个提交那一遍 → 第二个 → 第三个 → 合并 → 合并后
PMD = rd(Q + "pre-merge-82.sh"); assert PMD.count("verify-r47") == 4 and "B=52ac7fd5" in PMD
# ---------------- 事实：第三个提交的确认（review47-3，在 7bdfd468 上）
for rel in OWN: own(rel)
REV = own_rd("reviews/review47-3.md").rstrip(NL).split(NL); RVS = sha16(D + "reviews/review47-3.md")
assert REV[0] == "通过；阻塞 0 条、不阻塞 2 条" and len(REV) == 111 and RVS == "58ea6611c28a80a7" and SH in NL.join(REV), (REV[0], len(REV), RVS)
RPD = own_rd("reviews/review47-3-prompt.md"); RPL = len(RPD.rstrip(NL).split(NL)); assert SH in RPD
# ---------------- 事实：这一笔的只读审查（review48-1，在 6e0e441a 上）和它七条的处置要用到的
C83F = "6e0e441a"      # 这一笔的第一个提交（只读审查 review48-1 审的就是它）
CTs = {l.split()[0][:8]: (l.split()[2], l.split()[3]) for l in git("log", "--format=%h %ci", PM + ".." + SH).split(NL)}      # 三个提交的提交时刻（当地时间，带时区）
assert CTs == {SH: ("23:15:05", "-0500"), C2: ("22:54:01", "-0500"), C1: ("22:10:18", "-0500")}, CTs
assert CTs[C1][0] < R1[3] < CTs[C2][0] < R2[3] < CTs[SH][0] < mh3.group(1)[-8:] < R3[3] < "23:23:08", (CTs, R1[3], R2[3], PY3T0, R3[3])      # 汇总行里没有提交号：提交的时刻和那一遍收的时刻一前一后交错，中间没有别的提交
PRB82 = rd(Q + "pr-body-82.md"); assert C1 in PRB82 and C2 in PRB82 and T(C1) + " 221.29s" in PRB82 and T(C2) + " 222.10s" in PRB82, "PR #82 的正文里没有这三遍的读数"
V47 = lines(W + "verify47-on-7bdfd468.out"); assert len(V47) == 22 and V47[11].startswith("m39 重出（第一次，只比对）：rc=1") and V47[-2:] == ["VERIFY RESULT: FAIL", "verify-r47(7bdfd468) rc=1"], (len(V47), V47[11][:40], V47[-2:])
REV48 = own_rd("reviews/review48-1.md").rstrip(NL).split(NL); RS48 = sha16(D + "reviews/review48-1.md")
assert REV48[0] == "通过；阻塞 0 条、不阻塞 7 条。" and len(REV48) == 151 and RS48 == "0b291cc6270a9265" and C83F in NL.join(REV48), (REV48[0], len(REV48), RS48)
RPL48 = len(own_rd("reviews/review48-1-prompt.md").rstrip(NL).split(NL)); assert C83F in own_rd("reviews/review48-1-prompt.md")
CMT = rd(Q + "pr-comment-82.md"); assert "483 passed, 11 subtests passed in 222.12s (0:03:42)" in CMT and MC in CMT
# ---------------- README
A("# m40 · PR #82（第 46 轮）的合并记录和合并后的回测")
A("")
A("一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：")
A("")
A("1. **PR #82 合并。** 合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 23:23:08；父提交 " + T(PM) + "（主线，PR #81 的合并提交）和 " + T(SH) + "（PR #82 的头）；树和 " + T(SH) + " 的相同；" + T("merge.txt") + "）。合并那一下只留下退出码那一行（" + T("pr-merge.txt") + "；gh 自己的输出没有留）。PR 一共三个提交（从新到旧 " + "、".join(T(c) for c in COMMITS) + "），相对 " + T(PM) + " 改了 " + str(len(ALLF)) + " 个文件：证据目录里 " + str(NEV) + " 个，六个文档里的五个 " + str(ND) + " 个，" + T("work/") + " 下两份 " + str(NW) + " 个（交接、阶段报告）。")
A("2. **合并后回测（在 " + T(MC) + " 的干净检出上，" + T(PYT0[-8:]) + " 起跑、" + T(END.group(2)) + " 收）。** 全量 " + T(PYS) + "，rc=0（" + T("pytest.txt") + "）；model_check " + T(MCS) + "（" + T("model-check.txt") + "）；四个文档守卫 " + T(GSUM) + "（" + T("doc-guards.txt") + "）；m39 入库的核对脚本 " + T("verify-r47.sh") + " PASS（" + T("verify.txt") + "）；50 个带清单的证据目录 " + T("sha256sum -c") + " 都是 rc=0（" + T("sums.txt") + "）；" + T("scripts/") + "、" + T("app/") + " 一个文件都没动；" + T("POST-MERGE RESULT: PASS") + "（" + T("driver.out") + "）。合并提交的树和 " + T(SH) + " 的相同，所以这些数也就是 " + T(SH) + " 的数。")
A("3. **入库的验收清单没有重跑。** 相对 " + T(PM) + " 的改动只有上面那三类（第 3 节），验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些；清单在 " + T("4eedec91") + " 上跑过两遍，都是 14 步一致（m35）。")
A("")
A("这一页是第 46 轮收尾那一笔（PR #83）的证据。按约定，PR #82 合并之后没有为它单开一轮文档——它的读数先写进了 PR 的评论（" + T("reviews/pr-comment-82.md") + "），这一笔补记。PR #82 自己的内容（证据页 m39、两次审查意见的处置）见 " + T(EVD + "m39-merge-81-2026-12-12/README.md") + "；第三个提交的确认（review47-3）和它两条小处的处置在第 4 节；这一笔自己的只读审查（review48-1）和它七条不阻塞的处置在 4b 节。读数都是脚本（" + T("patches/mk40.py") + "）从输出文件和 git 里读出来的；前两个提交合并之前那两遍只留了汇总行，没有原件的数（比如它们的起跑时刻）这一页不写。")
A("")
A("## 1. 合并")
A("")
A("合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 23:23:08）；父提交是 " + T(PM) + "（主线，PR #81 的合并提交）和 " + T(SH) + "（PR #82 的头）；合并提交的树和 " + T(SH) + " 的相同——主线在 PR #81 合并之后没有别的改动。合并记录全文在 " + T("merge.txt") + "。合并之前：三个提交各有一遍整遍通过（2b 节），第一个提交请了只读审查（review47-1），第二、三个提交各请了一次确认（review47-2、review47-3），意见都在后面的提交里处置（m39 的 4b 节和这一页的第 4 节）。")
A("")
A("## 2. 合并后回测（都在合并提交的干净检出上）")
A("")
A("游离检出在 " + T(MC) + " 上，跑之前 " + T("git status --porcelain") + " 为空；驱动是 " + T("patches/post-merge-82.sh") + "（作者的输出在 " + T("driver.out") + "）。原件的抬头把 PR #82 写成「一个提交」——驱动的抬头是从上一份照抄的，实际是三个提交；原件不改。合并之后第一遍没有开检出（合并提交还没取到本地，驱动以 rc=2 退出，一项都没跑）；" + T("git fetch") + " 之后重跑，入库的是重跑的那一遍，第一遍的输出被它盖掉了。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。")
A("")
A("| 项 | 结果 | 起跑时刻，负载（1、5、15 分钟） | 原件 |")
A("|---|---|---|---|")
A("| 全量 pytest（" + T("scripts/tests") + "） | " + T(PYS) + "，rc=0 | " + T(PYT0[-8:]) + "，" + T(PYL0) + " | " + T("pytest.txt") + " |")
A("| model_check | " + T(MCS) + "，rc=0 | " + T(MCT) + " | " + T("model-check.txt") + " |")
A("| 四个文档守卫 | " + T(GSUM) + "，rc=0 | " + T(GT) + " | " + T("doc-guards.txt") + " |")
A("| 入库的核对脚本 " + T("m39/patches/verify-r47.sh") + " | PASS：docs-r47a.py「" + VA.split("；", 2)[2] + "」、再干跑「" + VAD.split("；", 1)[1] + "」；九个文件和提交里的逐字节相同；m37、m38、m39 重出一样 | " + T(VT) + " | " + T("verify.txt") + "、" + T("verify/verify.out") + " |")
A("| 带清单的证据目录 | " + str(NSUM) + " 个 " + T("sha256sum -c") + " 都是 rc=0（PR #82 合并之后一共 " + str(NSUM) + " 个；这一页入库之后 " + str(NSUM + 1) + " 个） | — | " + T("sums.txt") + " |")
A("")
A("收尾时检出干净，负载 " + T(END.group(1)) + "，" + T(END.group(2)) + "（" + T("driver.out") + "）。驱动开头自己算的三行：" + T(DR[0]) + "；" + T(DR[1]) + "；" + T(DR[2]) + "。")
A("")
A("### 2b. 三个提交合并之前的三遍（都在各自提交的干净检出上）")
A("")
A("驱动是 " + T("patches/pre-merge-82.sh") + "（这一份只读，不在这一页重跑）。前两遍的逐项输出在同一个目录里，被后一遍盖掉了——只留了汇总行，所以表里不写它们的起跑时刻和负载。前两遍的汇总行里没有提交号。把它们归到 " + T(C1) + "、" + T(C2) + " 的依据有三样：三个提交的提交时刻（" + CTs[C1][0] + "、" + CTs[C2][0] + "、" + CTs[SH][0] + "）和三遍收的时刻（" + R1[3] + "、" + R2[3] + "、" + R3[3] + "）一前一后交错，中间没有别的提交（" + T("patches/mk40.py") + " 里有断言）；三份汇总行是同一个驱动按先后写出来的；PR #82 的正文（" + T("reviews/pr-body-82.md") + "）里就是这么报的（只读审查 review48-1 的第 3 条）。")
A("")
A("| 提交 | 全量 | 文档守卫 | 收的时刻 | 原件 |")
A("|---|---|---|---|---|")
A("| " + T(C1) + "（第一个提交） | " + T(R1[0]) + " | " + T(R1[1]) + " | " + T(R1[3]) + " | 只留了汇总行：" + T("premerge/first-out.txt") + " |")
A("| " + T(C2) + "（第二个提交） | " + T(R2[0]) + " | " + T(R2[1]) + " | " + T(R2[3]) + " | 只留了汇总行：" + T("premerge/second-out.txt") + " |")
A("| " + T(SH) + "（第三个提交，合并的对象） | " + T(R3[0]) + " | " + T(R3[1]) + " | " + T(mh3.group(1)[-8:]) + " 起跑、" + T(R3[3]) + " 收（负载 " + T(R3[2]) + "） | " + "、".join(T("premerge/" + f) for f in ("driver.out", "pytest.txt", "model-check.txt", "doc-guards.txt", "verify.txt", "sums.txt")) + " |")
A("")
A("三遍的 model_check 都是 pass=15 fail=0，" + T("verify-r47.sh") + " PASS，50 个目录的清单 rc=0；范围核对都是 " + T("scripts/") + "、" + T("app/") + " 一个文件没动。合并提交的树和 " + T(SH) + " 相同，第三遍和第 2 节是同一个树上的两遍。")
A("")
A("## 3. 验收清单没有重跑的依据")
A("")
A("PR #82 相对 " + T(PM) + " 的全部改动只有三类：证据目录 " + str(NEV) + " 个文件、六个文档里的五个 " + str(ND) + " 个、" + T("work/") + " 下两份（交接、阶段报告）" + str(NW) + " 个——共 " + str(len(ALLF)) + " 个，" + T("patches/mk40.py") + " 里有断言。验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些（清单第 1 步是全量 pytest，里面的文档守卫读六个文档和证据页、evidence_checksums_test 读证据目录的清单——那一步在合并提交上跑过了，就是第 2 节的全量）。这一笔（PR #83）相对 " + T(MC) + " 的改动也只有证据、六个文档里的五个和交接，同一个依据。验收清单（m15 的 " + T("scripts/accept.sh") + "）和演示脚本（" + T("scripts/demo/demo-run.sh") + "）调到的脚本在这几个目录里：" + "、".join(T(d) for d in CALLDIRS) + "；这些目录和 " + T("scripts/demo") + " 相对 " + T(PM) + " 一个文件都没改（" + T("patches/mk40.py") + " 里也有断言）。清单上一次整遍跑是 PR #77 合并之后在 " + T("4eedec91") + " 上的两遍，都是 14 步一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 " + T("accept-run.sh") + "（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。")
A("")
A("## 4. 第三个提交的确认（review47-3，在 " + T(SH) + " 上）和两条小处的处置")
A("")
A("第三个提交推上去之后请的确认：还是 review-r48a 那一位（接着前两次的上下文）。任务书 " + T("reviews/review47-3-prompt.md") + "（" + str(RPL) + " 行），结论 " + T("reviews/review47-3.md") + "（" + str(len(REV)) + " 行，sha16 " + T(RVS) + "）。结论：**通过，阻塞 0 条、不阻塞 2 条**。它的原话：上一份四条都处置了，处置写得也对；重放链原样跑是 " + T("VERIFY RESULT: PASS") + "，四个文档守卫 42 passed；这一笔没有带进新错；核对期间 " + T("/tmp/r47-run") + " 的 18 份原件没动（逐份比过都和树里相同，跑核对脚本前后合计哈希相同）。两条都不挡合并。")
A("")
A("| 条 | 它指出的 | 处置（这一笔） |")
A("|---|---|---|")
A("| 1 | m39 的 README「复现」里 " + T("/tmp/r47-run") + " 那一条写「两份审查结论」，" + T("reviews/") + " 下现在是三份结论加三份任务书 | 改成「三份审查结论（review46-5、review47-1、review47-2）的原件」，并写明第三个提交的确认 review47-3 入库在这一页的 " + T("reviews/") + " 里（" + T("patches/patch-m39.py") + "，m39 重出；记 H-317） |")
A("| 2 | m39 的 README「复现」里 " + T("/tmp/r46-run") + " 那一条写「m38 重出也要它」，" + T("m38…/patches/mk38.py") + " 的只比对不要它；" + T("m39/patches/verify-r47.sh") + " 头注释同一处 | README 去掉那半句；头注释改成「m38 重出要的目录见 m38 的「复现」一节」（" + T("patches/patch-m39.py") + "；m39 重出，README 改两行、清单跟着变） |")
A("")
A("PR #82 合并之后自己碰到的两处（记 H-316）：合并后回测第一遍没有开检出（合并之后没先把合并提交取到本地就跑驱动，rc=2）；" + T("patches/post-merge-82.sh") + " 的输出抬头照抄写着「一个提交」。都在第 2 节和 " + T("reviews/pr-comment-82.md") + " 里注明，原件不改。")
A("")
A("## 4b. 这一笔的只读审查（review48-1，在 " + T(C83F) + " 上，新请的一位）和七条不阻塞的处置")
A("")
A("第一个提交推上去之后请的只读审查。任务书 " + T("reviews/review48-1-prompt.md") + "（" + str(RPL48) + " 行），结论 " + T("reviews/review48-1.md") + "（" + str(len(REV48)) + " 行，sha16 " + T(RS48) + "）。结论：**通过，阻塞 0 条、不阻塞 7 条**。它核过：29 份入库的文件和原件逐字节相同（20 份对 " + T("/tmp/r47-run") + "，9 份对 " + T("/tmp/r48-run") + "）；merge.txt 和 git 一致；README 的每个读数都回到原件找到了；六个文档的新文字逐行读过（括号成对、行号引用指的还是那一行、幻觉日志的分类计数和主表一致）；过时说法查过一遍；四个文档守卫 42 passed；" + T("verify-r48.sh") + " 在它的检出里 PASS；敏感内容 0 命中。它没重跑全量、model_check、回测的驱动和验收清单。")
A("")
A("| 条 | 它指出的 | 处置（这一笔的第二个提交） |")
A("|---|---|---|")
A("| 1 | work/LOG.md 第 46 轮小节把 " + T("patch-m39.py") + " 写成「m39 的」（实际在 m40 的 " + T("patches/") + " 下） | 改成「m40 的」（文档脚本连脚本一起改）；记 H-318 |")
A("| 2 | 同一段里把 PR #82 的核对脚本 " + T("verify-r47.sh") + " 说成「这一笔的」（这一笔是 PR #83，它的是 " + T("verify-r48.sh") + "） | 改成「PR #82 的」；H-318 |")
A("| 3 | 2b 节前两遍的汇总行里没有提交号，README 没写明归到哪两个提交的依据 | 2b 节加一句（提交的时刻和收的时刻交错、同一个驱动先后写出、PR #82 的正文）；PR #82 的正文入库（" + T("reviews/pr-body-82.md") + "） |")
A("| 4 | H-316 的「为什么错」写「那一次合并提交恰好在本地」；reflog 里上一轮合并之后 21:50:05 取回过，这一轮是漏了这一步 | H-316 那一格改准；H-318 |")
A("| 5 | 交接第 1 节开头那一段（不在这一笔头一个提交的改动里）还用现在时写主线是 " + T("f86ad56a") + "、PR #80 开着 | 按 PR #82 合并之后改写；开头「作者的更正」那一段跟着说一句；H-318 |")
A("| 6 | 交接文件表里现状描述的数旧了（不在头一个提交的改动里）：证据页、最新一页、幻觉日志条数、LOG 行数、回测驱动 | 按现在的树重算改准（54 个目录、51 个带清单；幻觉日志 319 条；LOG 3240 行；驱动是 PR #82 的 " + T("post-merge-82.sh") + "）；H-318 |")
A("| 7 | 把 m39 的 " + T("mk39.py") + "、" + T("verify-r47.sh") + " 改过并同步 " + T("/tmp/r47-run") + " 的原件之后，在 " + T(SH) + " 上跑它自己的 " + T("verify-r47.sh") + " 会在 m39 重出那一步红；同步之前的原件只在归档包里，README 没写（它读代码推的） | 作者在 " + T(SH) + " 的干净检出上实跑确认（" + T("verify47-on-7bdfd468.out") + "：停在 m39 重出，" + T("VERIFY RESULT: FAIL") + "）；「复现」一节和入库脚本写明：要验 " + T(SH) + "，先从 " + T("~/bot-run-archive/2026-12-12-pr82/r47-run.tar.gz") + " 取回同步之前的那两份原件；H-319 |")
A("")
A("第二个提交推上去之后请同一位确认（review48-2）；它的结论不进这一页，写在 PR #83 的评论里（原件随运行目录归档）。")
A("")
A("## 5. 没做的")
A("")
A("- 入库的验收清单、演示 3 遍、20 单元没有重跑（PR #82 和这一笔都没动代码、判据脚本和清单）。")
A("- 主工作区还没有快进到 " + T(MC) + "（另一个会话的暂存区里还有文件，要用户定）。")
A("- 要用户拍板的 11 条（阶段报告第 7 节）和 M1 出口的补审还没有答复。")
A("- 这一笔（PR #83）自己的合并前整遍和合并后的回测写在 PR 正文和评论里，不再为它单开一轮文档。")
A("- 第二个提交的确认（review48-2）不进这一页，结论写在 PR #83 的评论里。")
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
SRC = [("merge.txt", None), ("pr-merge.json", Q + "pr-merge-82.json"), ("pr-merge.txt", Q + "pr-merge-82.txt"), ("driver.out", Q + "postmerge82.out"),
       ("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("verify.txt", P + "verify.txt"), ("verify/verify.out", P + "verify/verify.out"), ("sums.txt", P + "sums.txt"),
       ("patches/post-merge-82.sh", Q + "post-merge-82.sh"), ("patches/pre-merge-82.sh", Q + "pre-merge-82.sh"),
       ("premerge/driver.out", Q + "premerge82c.out"), ("premerge/first-out.txt", Q + "premerge82.out"), ("premerge/second-out.txt", Q + "premerge82b.out"),
       ("premerge/pytest.txt", P3 + "pytest.txt"), ("premerge/model-check.txt", P3 + "model-check.txt"),
       ("premerge/doc-guards.txt", P3 + "doc-guards.txt"), ("premerge/verify.txt", P3 + "verify.txt"), ("premerge/sums.txt", P3 + "sums.txt"),
       ("reviews/review47-3.md", None), ("reviews/review47-3-prompt.md", None), ("reviews/pr-comment-82.md", Q + "pr-comment-82.md"), ("reviews/pr-body-82.md", Q + "pr-body-82.md"),
       ("verify47-on-7bdfd468.out", W + "verify47-on-7bdfd468.out")]
DESC = {"merge.txt": "合并记录（mk40.py 用 git 和 pr-merge.json 生成）", "pr-merge.json": "合并之后读到的 gh pr view 82 的那一份",
        "pr-merge.txt": "合并那一下留下的退出码那一行（gh pr merge 82 --merge；gh 自己的输出没有留）",
        "driver.out": "post-merge-82.sh 的输出：范围核对的几行、回测的汇总行和裁决", "pytest.txt": "第 2 节的全量输出", "model-check.txt": "第 2 节的 model_check 输出",
        "doc-guards.txt": "第 2 节的四个文档守卫", "verify.txt": "m39 入库的核对脚本 verify-r47.sh 在合并提交上的输出和退出码", "verify/verify.out": "它自己写的那一份汇总",
        "sums.txt": "第 2 节的 50 个带清单的证据目录的 sha256sum -c", "post-merge-82.sh": "合并后回测的驱动（第 2 节；照 post-merge-81.sh 改的，核对脚本那一步用的是 m39 的 verify-r47.sh；输出抬头照抄写着「一个提交」，见第 2 节）",
        "pre-merge-82.sh": "三个提交合并之前那三遍的驱动（2b 节；照 pre-merge-81.sh 改的）",
        "premerge/driver.out": "第三个提交合并之前那一遍的汇总行和裁决（pre-merge-82.sh 的输出）", "premerge/first-out.txt": "第一个提交合并之前那一遍的汇总行和裁决（逐项输出被后一遍盖掉了）",
        "premerge/second-out.txt": "第二个提交合并之前那一遍的汇总行和裁决（逐项输出被后一遍盖掉了）",
        "premerge/pytest.txt": "2b 节第三个提交那一遍的全量输出", "premerge/model-check.txt": "2b 节的 model_check 输出", "premerge/doc-guards.txt": "2b 节的四个文档守卫",
        "premerge/verify.txt": "m39 入库的核对脚本在 7bdfd468 上的输出和退出码", "premerge/sums.txt": "2b 节的 50 个带清单的证据目录的 sha256sum -c",
        "review47-3.md": "第三个提交的确认（在 7bdfd468 上；第 4 节；原件在 /tmp/r48-run，不在时只用树里的这一份）", "review47-3-prompt.md": "确认的任务书",
        "pr-comment-82.md": "PR #82 合并之后贴在 PR 里的回测读数（作者的说明）", "pr-body-82.md": "PR #82 的正文（2b 节说前两遍归属的依据之一；合并之前 23:22 定稿的那一份）",
        "review48-1.md": "这一笔头一个提交的只读审查（在 6e0e441a 上；4b 节；原件在 /tmp/r48-run，不在时只用树里的这一份）", "review48-1-prompt.md": "只读审查的任务书",
        "verify47-on-7bdfd468.out": "作者实跑的确认：同步原件之后，在 7bdfd468 上跑它自己的 verify-r47.sh 停在 m39 重出（4b 节第 7 条）",
        "build-62.sh": "这一笔第二个提交的入库脚本（在 6e0e441a 上跑；照 build-61.sh 改的，只换了前提里要求的提交）",
        "mk40.py": "入库和写这一页（这一笔自己的脚本、说明和确认的原件：原件在 /tmp/r48-run，不在时只用树里的这一份）", "docs-r48a.py": "这一笔的文档脚本",
        "build-61.sh": "这一笔的入库脚本（在 1add7b5c 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
        "verify-r48.sh": "这一笔的核对脚本：六个文档、交接、T28b 的回执退回去，依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py、docs-r47a.py、docs-r48a.py，要和提交里的逐字节相同；m37、m38、m39、m40 重出一样；守卫；清单",
        "msg-r48a.txt": "这一笔的提交说明", "patch-m39.py": "确认 review47-3 的两条：改 m39 的 README「复现」里两处和 verify-r47.sh 的头注释（原件同步，m39 重出）", "pre-merge-83.sh": "这一笔合并之前那一遍的驱动（读数写在 PR #83 的正文和评论里，不进这一页）"}
for rel, src in SRC:
    if rel == "merge.txt":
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
    put(rel, open(src, "rb").read())
for rel in OWN:
    if rel not in dict(SRC): A("| " + T(rel) + " | " + DESC[rel.split("/")[-1]] + " |")
for rel, src in SRC:
    A("| " + T(rel) + " | " + DESC[rel if rel in DESC else rel.split("/")[-1]] + " |")
A("")
A("## 复现")
A("")
A("这一页的读数来自 PR #82 合并之后的那一遍和它三个提交合并之前的那三遍，原件都在 " + T("/tmp/r47-run") + "（合并记录、合并后那一遍的逐项原件、三遍合并前的汇总行、第三遍的逐项原件、两个驱动、PR 的评论）；这一笔自己的脚本和确认的原件在 " + T("/tmp/r48-run") + "（可省：不在就只用树里的）；驱动里游离检出的位置在 " + T("/tmp/bot-wt") + " 下（r48pm82）；第 4 节提到的 " + T("/tmp/r46-run") + " 是 m39 那一页重出要的目录，这一页的重出不读它。这些目录清掉之后：只比对会失败（回测的原件没有回退），这一页的文件照样在树里。重出这一页（只比对）：")
A("")
A(FENCE)
A("python3 work/p10-product-polish/evidence/m40-merge-82-2026-12-12/patches/mk40.py .        # 要 /tmp/r47-run 在；这一笔自己的脚本在 /tmp/r48-run，不在就只用树里的")
A("bash work/p10-product-polish/evidence/m40-merge-82-2026-12-12/patches/verify-r48.sh . /tmp/m40-verify   # 六个文档、交接、T28b 的回执退回去依次重放五个文档脚本，要和提交里的逐字节相同；m37、m38、m39、m40 重出一样；守卫、全部清单。m37 到 m39 重出要的运行目录见 m39 的「复现」一节")
A(FENCE)
A("")
A("重出这一页的清单用 m32 那一份 " + T("mksums.py") + " 的方法（原件在 " + T("/tmp/r32-run") + "）。合并后回测的驱动 " + T("patches/post-merge-82.sh") + " 写死了开发机的路径和游离检出的位置，照着改，别原样跑（用法在它的头注释里）。")
A("")
A("注意：这一笔改了 m39 的 " + T("mk39.py") + "、" + T("verify-r47.sh") + " 并把 " + T("/tmp/r47-run") + " 里的原件同步成改过的那一份。所以要在 " + T(SH) + "（PR #82 的头）上跑它自己的 " + T("verify-r47.sh") + "，得先从 " + T("~/bot-run-archive/2026-12-12-pr82/r47-run.tar.gz") + " 里取回同步之前的那两份原件——作者实跑过，不取回会停在 m39 重出那一步（" + T("verify47-on-7bdfd468.out") + "）。这一页自己的 " + T("verify-r48.sh") + " 不受影响（它重出的 m39 是提交里的这一份）。")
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
