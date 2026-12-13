#!/usr/bin/env python3
"""m39（第 46 轮，PR #82）：PR #81（第 45 轮收尾这一笔）的合并记录和合并后的回测（全量、model_check、四个文档守卫、入库的核对脚本、全部带清单的证据目录），都在合并提交的干净检出上跑；
另有它两个提交合并之前的那两遍、第二个提交的确认（review46-5）和它五条小处的处置。
这一笔（PR #82）只动证据和文档：入库的验收清单没有重跑——相对 52ac7fd5 的改动只有证据、六个文档、阶段报告和交接，验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些——
第 1 步的全量 pytest 读六个文档和证据目录的清单，那一步在合并提交上跑过了；清单在 4eedec91 上跑过两遍（m35）。
读数都是脚本从输出文件和 git 里读出来的。用法：mk39.py <检出> [--write]"""
import glob, hashlib, io, json, os, re, shutil, subprocess, sys, time
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96); FENCE = BT * 3; NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m39-merge-81-2026-12-12/"
D = ROOT + "/" + E
Q = "/tmp/r46-run/"; P = Q + "postmerge81/"; P2 = "/tmp/r45-run/premerge81/"; W = "/tmp/r47-run/"
PM, MC, SH, C1 = "7ef6e23e", "52ac7fd5", "eca93cbc", "e1f4c624"      # 之前的主线（PR #80 的合并提交）、合并提交、PR #81 的头、它的第一个提交
C82 = "c97ee0f5"      # 这一笔（PR #82）的第一个提交：只读审查 review47-1 审的是它。别和 C1（PR #81 的第一个提交）混用——确认 review47-2 指出混过一次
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
def head(p):
    m = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载 ([\d.]+ [\d.]+ [\d.]+)", lines(p)[0])
    assert m, lines(p)[0]
    return m.group(1), m.group(2)
def moment(p): return re.search(r"(\d\d:\d\d:\d\d)", lines(p)[0]).group(1)
def sha16(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
# 这一笔自己的脚本、说明和第二次确认的原件：原件在 /tmp/r47-run（和 m36、m37、m38 同一个规矩）。在就以它为准（--write 入库；只比对时要逐字节相同），不在就只用树里入库的那一份。
OWN = {"patches/mk39.py": W + "mk39.py", "patches/docs-r47a.py": W + "docs-r47a.py", "patches/build-58.sh": W + "build-58.sh", "patches/build-59.sh": W + "build-59.sh", "patches/msg-r47b.txt": W + "msg-r47b.txt", "patches/verify-r47.sh": W + "verify-r47.sh",
       "patches/msg-r47a.txt": W + "msg-r47a.txt", "patches/patch-m38b.py": W + "patch-m38b.py", "patches/pre-merge-82.sh": W + "pre-merge-82.sh", "patches/patch-drv81.py": W + "patch-drv81.py", "patches/build-60.sh": W + "build-60.sh", "patches/msg-r47c.txt": W + "msg-r47c.txt",
       "reviews/review46-5.md": W + "review46-5.md", "reviews/review46-5-prompt.md": W + "review46-5-prompt.md", "reviews/review47-1.md": W + "review47-1.md", "reviews/review47-1-prompt.md": W + "review47-1-prompt.md", "reviews/review47-2.md": W + "review47-2.md", "reviews/review47-2-prompt.md": W + "review47-2-prompt.md"}
def own(rel):
    tmp, p = OWN[rel], D + rel
    if not os.path.isfile(tmp):
        assert os.path.isfile(p), ("树里入库的那一份和 /tmp/r47-run 里的都不在", rel)
        return
    b = open(tmp, "rb").read()
    if os.path.isfile(p):
        if open(p, "rb").read() == b: return
        assert WRITE, ("树里入库的和 /tmp/r47-run 里的不一样", rel)
    else:
        assert WRITE, ("树里还没有这一份，要先 --write", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(tmp, p)
def own_rd(rel):
    own(rel); return rd(D + rel)
L = []
def A(s): L.append(s)
# ---------------- 事实：合并
PRJ = json.loads(rd(Q + "pr-merge-81.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 81 and PRJ["mergedAt"] == "2026-12-13T02:49:54Z" and PRJ["baseRefName"] == "main", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
assert lines(Q + "pr-merge-81.txt") == ["gh pr merge rc=0"], lines(Q + "pr-merge-81.txt")      # 合并那一下只留下退出码那一行（gh 自己的输出没有留）
FULL = git("rev-parse", MC, MC + "^", MC + "^2").split(NL)
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert FULL[1] == git("rev-parse", PM) and FULL[2] == git("rev-parse", SH) and TREE[0] == TREE[1], (FULL, TREE)
CT = git("log", "-1", "--format=%cI", MC); assert CT == "2026-12-13T10:49:54+08:00", CT      # 合并提交带着 +08:00 的时区，换算过来是 02:49:54Z，和 gh 记的同一秒
COMMITS = [l.split()[0] for l in git("log", "--format=%h %p", PM + ".." + SH).split(NL)]
assert COMMITS == [SH, C1], COMMITS      # PR #81 一共两个提交，从新到旧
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
    "PR #81（第 45 轮收尾这一笔）的合并记录。mk39.py 生成。前几行的时刻：gh 记的 mergedAt 是 UTC，后面的括号里换成机器当地时间（EST，UTC-5）；git log 那几行带着提交自己的时区。",
    "合并提交：" + FULL[0] + "（提交时刻 " + CT + "，换算过来是 02:49:54Z；gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 21:49:54）",
    "父提交：" + FULL[1] + "（main，PR #80 的合并提交 " + PM + "）、" + FULL[2] + "（PR #81 的头 " + SH + "）",
    "树：" + TREE[0] + "（合并提交）、" + TREE[1] + "（" + SH + "）；相同",
    "PR #81 的两个提交（从新到旧）：" + "、".join(COMMITS) + "；相对 " + PM + " 改了 " + str(len(ALLF)) + " 个文件：证据目录里 " + str(NEV) + " 个，六个文档里的五个 " + str(ND) + " 个（KNOWN-ISSUES 没动），work/ 下两份 " + str(NW) + " 个（交接、阶段报告）",
    "scripts/、app/ 相对 " + PM + " 的改动：[]；清单和演示脚本调到的脚本所在的目录改了的文件数：" + str(NCALL),
    FENCE,
    '$ git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 5 ' + MC,
    git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "5", MC),
    FENCE,
    "gh pr view 81 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName：",
    FENCE,
    rd(Q + "pr-merge-81.json").strip(),
    FENCE,
]) + NL
assert '"number":81' in MERGE and PRJ["mergeCommit"]["oid"] in MERGE
# ---------------- 事实：合并后的回测
DR = lines(Q + "postmerge81.out"); assert DR[-1] == "driver rc=0" and DR[-2] == "POST-MERGE RESULT: PASS" and len(DR) == 11, DR
assert DR[0] == "scripts/ app/ 相对 " + PM + " 的改动：[]" and DR[1] == "scripts/、app/ 里相对 " + PM + " 改了的文件：[]" and DR[2].endswith("里的个数：0（0 就是清单不用重跑的依据）"), DR[:3]
DRV = rd(Q + "post-merge-81.sh"); assert DRV.count("verify-r46") == 4 and "W=/tmp/bot-wt/r47pm81" in DRV and "RUN=/tmp/r46-run/postmerge81" in DRV
PY = lines(P + "pytest.txt"); PYS = [l for l in PY if re.match(r"^\d+ (passed|failed)", l)][-1]; PYT0, PYL0 = head(P + "pytest.txt")
assert PYS == "483 passed, 11 subtests passed in 220.18s (0:03:40)" and PY[-1] == "pytest rc=0" and MC + "（PR #81；一个提交，合并之后的回测" in PY[0] and PYT0[-8:] == "21:50:26", (PYS, PY[-1], PY[0][:60], PYT0)
assert dl(DR, "全量：") == PYS + " pytest rc=0"
MCk = lines(P + "model-check.txt"); MCS = [l for l in MCk if "pass=" in l][-1]; MCT = moment(P + "model-check.txt")
assert MCS.replace(" ", "") == "pass=15fail=0" and MCk[-1] == "model_check rc=0" and dl(DR, "model_check：") == MCS + " model_check rc=0", (MCS, MCk[-1])
G = lines(P + "doc-guards.txt"); GSUM = [l for l in G if " passed" in l][-1]; GT = moment(P + "doc-guards.txt")
assert GSUM == "42 passed in 2.57s" and G[-1] == "guards rc=0" and dl(DR, "文档守卫：") == GSUM + " guards rc=0", (GSUM, G[-1])
V = lines(P + "verify.txt"); VT = moment(P + "verify.txt"); assert V[-2:] == ["VERIFY RESULT: PASS", "verify-r46 rc=0"], V[-3:]
VA, VAD = only(V, "docs-r46a --strict-first："), only(V, "docs-r46a 再干跑：")
assert VA.endswith("rc=0；已写 7 个文件；已改 22、新加 4、已有 0") and VAD.endswith("rc=0；干跑 7 个文件；已改 0、新加 0、已有 26"), (VA, VAD)
assert "和提交里的逐字节相同" in NL.join(V) and re.search(r"m38 重出：rc=0；这一页和重出来的一样（108 行，\d+ 个文件）", NL.join(V)), V
assert dl(DR, "核对脚本：") == "检出还原干净 VERIFY RESULT: PASS verify-r46 rc=0", dl(DR, "核对脚本：")
SUMS = lines(P + "sums.txt"); NSUM = len(SUMS); assert NSUM == 49 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS) and dl(DR, "清单：") == "49 个目录 rc=0", SUMS[-1]
NMAN = len([p for p in glob.glob(ROOT + "/" + EVD + "*/SHA256SUMS") if not (re.match(r"m(\d+)-", p.split("/")[-2]) and int(re.match(r"m(\d+)-", p.split("/")[-2]).group(1)) > 39)]); assert NMAN - (1 if os.path.isfile(D + "SHA256SUMS") else 0) == 49, NMAN      # 带清单的证据目录：PR #81 合并之后是 49 个，这一页入库之后 50 个；只数到这一页，后面再加的页不算（不带 m 编号的目录照算）
END = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", DR[8]); assert END and END.group(2) == "21:54:21", DR[8]
assert "21:49:54" < PYT0[-8:] < END.group(2) and MCT < END.group(2) and GT < END.group(2) and VT < END.group(2), (PYT0, MCT, GT, VT, END.group(2))      # 当地时间：合并 21:49:54，全量 21:50:26 起跑
# ---------------- 事实：合并之前的两遍
def pre(out, sha, pys, gs, t0, t1, third):
    d = lines(Q + out); assert d[-1] == "driver rc=0" and d[-2] == "PRE-MERGE RESULT: PASS" and len(d) == 11, d[-3:]
    assert d[0] == "scripts/ app/ 相对 " + PM + " 的改动：[]" and d[1] == "scripts/、app/ 里相对 " + PM + " 改了的文件：[]" and d[2].endswith("里的个数：0（0 就是清单不用重跑的依据；相对 PR #80 的合并提交，scripts/、app/ 一个文件都没动）"), d[:3]
    assert dl(d, "全量：") == pys + " pytest rc=0" and dl(d, "文档守卫：") == gs + " guards rc=0" and dl(d, "核对脚本：") == "检出还原干净 VERIFY RESULT: PASS verify-r46 rc=0" and dl(d, "清单：") == "49 个目录 rc=0", d[3:8]
    e = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", d[8]); assert e and e.group(2) == t1, d[8]
    return sha, pys, gs, t0, e.group(2), e.group(1)
R1 = pre("premerge81.out", C1, "483 passed, 11 subtests passed in 219.64s (0:03:39)", "42 passed in 2.67s", "21:14:51", "21:18:46", True)
R2 = pre("premerge81b.out", SH, "483 passed, 11 subtests passed in 220.77s (0:03:40)", "42 passed in 2.83s", "21:43:18", "21:47:14", False)
PY2 = lines(P2 + "pytest.txt"); PY2T0, PY2L0 = head(P2 + "pytest.txt"); assert SH in PY2[0] and PY2T0[-8:] == "21:43:18" and PY2[-1] == "pytest rc=0"
assert [l for l in PY2 if re.match(r"^\d+ (passed|failed)", l)][-1] == R2[1]
V2 = lines(P2 + "verify.txt"); assert V2[-2:] == ["VERIFY RESULT: PASS", "verify-r46 rc=0"]
SUMS2 = lines(P2 + "sums.txt"); assert len(SUMS2) == 49 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS2)
assert R1[4] < R2[3] < R2[4] < "21:49:54", (R1[4], R2[3], R2[4])      # 第一个提交的整遍 → 第二个提交的整遍 → 合并
PMD = rd(Q + "pre-merge-81.sh"); assert PMD.count("verify-r46") == 4 and "B=7ef6e23e" in PMD
# ---------------- 事实：第二个提交的确认（review46-5，在 eca93cbc 上）
for rel in OWN: own(rel)
REV5 = own_rd("reviews/review46-5.md").rstrip(NL).split(NL); RVS5 = sha16(D + "reviews/review46-5.md")
assert REV5[0] == "通过；阻塞 0 条、不阻塞 5 条。" and len(REV5) == 48 and RVS5 == "af7bfa5ce2a4d508" and SH in NL.join(REV5), (REV5[0], len(REV5), RVS5)
RPD5 = own_rd("reviews/review46-5-prompt.md"); RPL5 = len(RPD5.rstrip(NL).split(NL)); assert SH in RPD5
# ---------------- 事实：第一个提交的只读审查（review47-1，在 c97ee0f5 上）和 PR #81 的正文（第一个提交那一遍的起跑时刻记在它里面，没有单独的输出文件）
REV47 = own_rd("reviews/review47-1.md").rstrip(NL).split(NL); RVS47 = sha16(D + "reviews/review47-1.md")
assert REV47[0] == "通过；阻塞 0 条、不阻塞 8 条" and len(REV47) == 229 and RVS47 == "e3c81c8081b2bc02" and C82 in NL.join(REV47), (REV47[0], len(REV47), RVS47)
RPD47 = own_rd("reviews/review47-1-prompt.md"); RPL47 = len(RPD47.rstrip(NL).split(NL)); assert C82 in RPD47
REV48 = own_rd("reviews/review47-2.md").rstrip(NL).split(NL); RVS48 = sha16(D + "reviews/review47-2.md")
assert REV48[0] == "通过；阻塞 0 条、不阻塞 4 条" and len(REV48) == 154 and RVS48 == "011f5b0849142b42" and C82 in NL.join(REV48) and "dd32784e" in NL.join(REV48), (REV48[0], len(REV48), RVS48)
RPD48 = own_rd("reviews/review47-2-prompt.md"); RPL48 = len(RPD48.rstrip(NL).split(NL)); assert C82 in RPD48 and "dd32784e" in RPD48
PRB = rd(Q + "pr-body-81.md"); PRBL = [i for i, l in enumerate(PRB.split(NL), 1) if ("第一个提交（" + BT + C1 + BT + "）合并之前的整遍") in l]; assert PRBL == [17], PRBL      # PR #81 的正文第 17 行
T01 = re.search(r"（干净检出；(21:\d\d:\d\d) 起跑、" + R1[4] + " 收", PRB.split(NL)[PRBL[0] - 1]); assert T01 and T01.group(1) == "21:14:51", "PR #81 的正文里找不到第一个提交那一遍的起跑时刻"
T01 = T01.group(1)
# ---------------- README
A("# m39 · PR #81（第 45 轮收尾）的合并记录和合并后的回测")
A("")
A("一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：")
A("")
A("1. **PR #81 合并。** 合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 21:49:54；父提交 " + T(PM) + "（主线，PR #80 的合并提交）和 " + T(SH) + "（PR #81 的头）；树和 " + T(SH) + " 的相同；" + T("merge.txt") + "）。合并那一下只留下退出码那一行（" + T("pr-merge.txt") + "；gh 自己的输出没有留）。PR 一共两个提交（" + "、".join(T(c) for c in COMMITS) + "），相对 " + T(PM) + " 改了 " + str(len(ALLF)) + " 个文件：证据目录里 " + str(NEV) + " 个，六个文档里的五个 " + str(ND) + " 个，" + T("work/") + " 下两份 " + str(NW) + " 个（交接、阶段报告）。")
A("2. **合并后回测（在 " + T(MC) + " 的干净检出上，" + T(PYT0[-8:]) + " 起跑、" + T(END.group(2)) + " 收）。** 全量 " + T(PYS) + "，rc=0（" + T("pytest.txt") + "）；model_check " + T(MCS) + "（" + T("model-check.txt") + "）；四个文档守卫 " + T(GSUM) + "（" + T("doc-guards.txt") + "）；m38 入库的核对脚本 " + T("verify-r46.sh") + " PASS（" + T("verify.txt") + "）；49 个带清单的证据目录 " + T("sha256sum -c") + " 都是 rc=0（" + T("sums.txt") + "）；" + T("scripts/") + "、" + T("app/") + " 一个文件都没动；" + T("POST-MERGE RESULT: PASS") + "（" + T("driver.out") + "）。合并提交的树和 " + T(SH) + " 的相同，所以这些数也就是 " + T(SH) + " 的数。")
A("3. **入库的验收清单没有重跑。** 相对 " + T(PM) + " 的改动只有上面那三类（第 3 节），验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些；清单在 " + T("4eedec91") + " 上跑过两遍，都是 14 步一致（m35）。")
A("4. **第一个提交请了只读审查（review47-1，新请的一位）：通过，阻塞 0 条、不阻塞 8 条**，处置都在第二个提交里；第二个提交请同一位确认（review47-2）：通过，阻塞 0 条、不阻塞 4 条，处置在第三个提交里（4b 节；结论 " + T("reviews/review47-1.md") + "，" + str(len(REV47)) + " 行，sha16 " + T(RVS47) + "；" + T("reviews/review47-2.md") + "，" + str(len(REV48)) + " 行，sha16 " + T(RVS48) + "）。")
A("")
A("这一页是第 46 轮那一笔（PR #82）的证据。按约定，PR #81 合并之后没有为它单开一轮文档——它的读数先写进了 PR 正文和给用户的状态，这一笔补记。PR #81 自己的内容（证据页 m38、第四次核对 review46-4 的处置）见 " + T(EVD + "m38-stage-merge-2026-12-12/README.md") + "；第二个提交的确认（review46-5）和它五条小处的处置在第 4 节。读数都是脚本（" + T("patches/mk39.py") + "）从输出文件和 git 里读出来的（一个例外：第一个提交那一遍的起跑时刻记在 PR #81 的正文里，" + T("pr-body-81.md") + " 第 17 行，见 2b 节）。")
A("")
A("## 1. 合并")
A("")
A("合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 21:49:54）；父提交是 " + T(PM) + "（主线，PR #80 的合并提交）和 " + T(SH) + "（PR #81 的头）；合并提交的树和 " + T(SH) + " 的相同——主线在 PR #80 合并之后没有别的改动。合并记录全文在 " + T("merge.txt") + "。合并之前：两个提交各有一遍整遍通过（2b 节），第二个提交请了确认（第 4 节）。")
A("")
A("## 2. 合并后回测（都在合并提交的干净检出上）")
A("")
A("游离检出在 " + T(MC) + " 上，跑之前 " + T("git status --porcelain") + " 为空；驱动是 " + T("patches/post-merge-81.sh") + "（作者的输出在 " + T("driver.out") + "）。原件的抬头把 PR #81 写成「一个提交」——驱动的抬头是从上一份照抄的，实际是两个提交；原件不改。入库的这份驱动的头注释还有三句从 post-merge-80.sh 照抄来的旧话（基准写成 f86ad56a、动过的文件、用法里的旧名），已经改准（" + T("patches/patch-drv81.py") + "，原件同步）；脚本里用的基准一直是 " + T(PM) + "。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。")
A("")
A("| 项 | 结果 | 起跑时刻，负载（1、5、15 分钟） | 原件 |")
A("|---|---|---|---|")
A("| 全量 pytest（" + T("scripts/tests") + "） | " + T(PYS) + "，rc=0 | " + T(PYT0[-8:]) + "，" + T(PYL0) + " | " + T("pytest.txt") + " |")
A("| model_check | " + T(MCS) + "，rc=0 | " + T(MCT) + " | " + T("model-check.txt") + " |")
A("| 四个文档守卫 | " + T(GSUM) + "，rc=0 | " + T(GT) + " | " + T("doc-guards.txt") + " |")
A("| 入库的核对脚本 " + T("m38/patches/verify-r46.sh") + " | PASS：docs-r46a.py「" + VA.split("；", 2)[2] + "」、再干跑「" + VAD.split("；", 1)[1] + "」；六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同；m37、m38 重出一样 | " + T(VT) + " | " + T("verify.txt") + "、" + T("verify/verify.out") + " |")
A("| 带清单的证据目录 | " + str(NSUM) + " 个 " + T("sha256sum -c") + " 都是 rc=0（PR #81 合并之后一共 " + str(NSUM) + " 个；这一页入库之后 " + str(NSUM + 1) + " 个） | — | " + T("sums.txt") + " |")
A("")
A("收尾时检出干净，负载 " + T(END.group(1)) + "，" + T(END.group(2)) + "（" + T("driver.out") + "）。驱动开头自己算的三行：" + T(DR[0]) + "；" + T(DR[1]) + "；" + T(DR[2]) + "。")
A("")
A("### 2b. 两个提交合并之前的两遍（都在各自提交的干净检出上）")
A("")
A("驱动是 " + T("patches/pre-merge-81.sh") + "（这一份只读，不在这一页重跑）。")
A("")
A("| 提交 | 全量 | 文档守卫 | 起跑、收 | 原件 |")
A("|---|---|---|---|---|")
A("| " + T(C1) + "（第一个提交） | " + T(R1[1]) + " | " + T(R1[2]) + " | " + T(T01) + " 起跑（这个起跑时刻是作者当时记在 PR #81 正文里的，" + T("pr-body-81.md") + " 第 " + str(PRBL[0]) + " 行；没有单独的输出文件）、" + T(R1[4]) + " 收（负载 " + T(R1[5]) + "） | 只留了汇总行：" + T("premerge/first-out.txt") + "（它的逐项输出被第二遍盖掉了） |")
A("| " + T(SH) + "（第二个提交，合并的对象） | " + T(R2[1]) + " | " + T(R2[2]) + " | " + T(R2[3]) + " 起跑、" + T(R2[4]) + " 收（负载 " + T(R2[5]) + "） | " + "、".join(T("premerge/" + f) for f in ("driver.out", "pytest.txt", "model-check.txt", "doc-guards.txt", "verify.txt", "sums.txt")) + " |")
A("")
A("两遍的 model_check 都是 pass=15 fail=0，" + T("verify-r46.sh") + " PASS，49 个目录的清单 rc=0；范围核对都是 " + T("scripts/") + "、" + T("app/") + " 一个文件没动。合并提交的树和 " + T(SH) + " 相同，第二遍和第 2 节是同一个树上的两遍。两遍的驱动输出（premerge81.out、premerge81b.out）在 " + T("/tmp/r46-run") + "；第二个提交那一遍的逐项原件在 " + T("/tmp/r45-run") + "。入库的 " + T("patches/pre-merge-81.sh") + " 是后来把提示句（第二次确认的第 4 条）和用法行（只读审查的第 5 条）改准的那一份：跑那两遍的时候第 3 行印出来的还是改之前的话（见两份输出的第 3 行），读数不受影响。")
A("")
A("## 3. 验收清单没有重跑的依据")
A("")
A("PR #81 相对 " + T(PM) + " 的全部改动只有三类：证据目录 " + str(NEV) + " 个文件、六个文档里的五个 " + str(ND) + " 个、" + T("work/") + " 下两份（交接、阶段报告）" + str(NW) + " 个——共 " + str(len(ALLF)) + " 个，" + T("patches/mk39.py") + " 里有断言。验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些（清单第 1 步是全量 pytest，里面的文档守卫读六个文档和证据页、evidence_checksums_test 读证据目录的清单——那一步在合并提交上跑过了，就是第 2 节的全量）。这一笔（PR #82）相对 " + T(MC) + " 的改动也只有证据、六个文档、阶段报告和交接，同一个依据。验收清单（m15 的 " + T("scripts/accept.sh") + "）和演示脚本（" + T("scripts/demo/demo-run.sh") + "）调到的脚本在这几个目录里：" + "、".join(T(d) for d in CALLDIRS) + "；这些目录和 " + T("scripts/demo") + " 相对 " + T(PM) + " 一个文件都没改（" + T("patches/mk39.py") + " 里也有断言）。清单上一次整遍跑是 PR #77 合并之后在 " + T("4eedec91") + " 上的两遍，都是 14 步一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 " + T("accept-run.sh") + "（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。")
A("")
A("## 4. 第二个提交的确认（review46-5，在 " + T(SH) + " 上）和五条小处的处置")
A("")
A("第二个提交推上去之后请的确认：还是 review-r47a 那一位（接着上一次的上下文）。任务书 " + T("reviews/review46-5-prompt.md") + "（" + str(RPL5) + " 行），结论 " + T("reviews/review46-5.md") + "（" + str(len(REV5)) + " 行，sha16 " + T(RVS5) + "）。结论：**通过，阻塞 0 条、不阻塞 5 条**。它核过：上一次十条的处置逐条属实，新加的 LOG「第四次核对」一段、m38 的 4b 节、幻觉日志 H-303 到 H-305 和入库的结论一致；它自己重放，r45b、r45c 之后九个文件和 " + T("8ddf36e5") + " 相同，r46a 之后和 " + T(SH) + " 相同；" + T("verify-r46.sh") + " 在干净克隆里 PASS；49 个目录 0 个不过；" + T("scripts/") + "、" + T("app/") + " 相对 " + T(PM) + " 没动；凭证扫描 0 命中。")
A("")
A("| 条 | 它指出的 | 处置（这一笔） |")
A("|---|---|---|")
A("| 1 | " + T("m38…/patches/mk38.py") + " 的说明里还写「清单在 f095e31f 上跑过两遍」，README 里已经改对、说明没改 | 说明改成 4eedec91（" + T("patches/patch-m38b.py") + "，m38 重出；README 不变，清单跟着变） |")
A("| 2 | 幻觉日志 H-303 的「在哪」一格写「m38 的 README 第 1、3 节」；第一处其实是开头「一句话结论」的第 3 点 | 改成「开头第 3 点和第 3 节」；记 H-306 |")
A("| 3 | 阶段报告 §2.1、§3.2 里清单没重跑的次数改成三次了，引的还是 PR #79 及以前的 LOG 行号，PR #80 那一段没引 | 两处补引 work/LOG.md 里 PR #80「合并后的回测」那一段；阶段报告开头加一句「这是 2026-12-12 的阶段快照，之后的合并和回测见 work/LOG.md」，以后不再跟着改 |")
A("| 4 | " + T("m38…/patches/pre-merge-81.sh") + " 的提示句没提 grep 实际放行的测试文件、" + T("LEARNINGS.md") + "、" + T("T28b.md") + "（那一笔没动它们，数不受影响） | 提示句改成照 grep 的名单说（" + T("patches/patch-m38b.py") + "；原件同步） |")
A("| 5 | 脚本里的旧话：" + T("m38…/patches/build-57.sh") + " 的一行注释还写「HEAD 是 PR #80 的合并提交」；" + T("m38…/patches/docs-r46a.py") + " 的一行备注写「交接 §6」，待办顺序在交接第 4 节（两处不进文档） | 都改准（" + T("patches/patch-m38b.py") + "；m38 重出，README 不变） |")
A("")
A("另外（不是确认指出的，是这一笔入库时自己碰到的）：m38 的生成脚本 " + T("m38…/patches/mk38.py") + " 数带清单的证据目录时数的是全树，加了这一页就多一个、重出失败（build-58 第一遍停在这一步）。m37 的生成脚本第 45 轮为同一个错改成只数到那一页，m38 的没有一起改；现在改成只数到 m38（" + T("patches/patch-m38b.py") + "）。m38 的 README 不受影响，重出还是「这一页和重出来的一样」。")
A("")
A("### 4b. 这一笔自己的两次审查：第一个提交的只读审查（review47-1，在 " + T(C82) + " 上，新请的一位）和第二个提交的确认（review47-2）")
A("")
A("任务书 " + T("reviews/review47-1-prompt.md") + "（" + str(RPL47) + " 行），结论 " + T("reviews/review47-1.md") + "（" + str(len(REV47)) + " 行，sha16 " + T(RVS47) + "）：**通过，阻塞 0 条、不阻塞 8 条**。它核过：18 份入库的输出和原件逐字节相同；merge.txt 和 git 一致；README 的数逐个对上原件；七个文档的新增逐行核过（括号成对，行号引用指的还是那一行）；换回提交当时的九份原件之后 " + T("verify-r47.sh") + " PASS；m38 的文档脚本 docs-r46a.py 改前、改后各重放一遍，九个文件逐字节相同（mk38.py 只跑了只比对；另外两份是驱动，没有重放）；范围和敏感内容扫描 0 命中；四个文档守卫 42 passed。它没重跑全量、model_check、验收清单和演示。")
A("")
A("| 条 | 它指出的 | 处置（第二个提交） |")
A("|---|---|---|")
A("| 1 | 审查在跑的时候，作者在同一个运行目录里备第二个提交，改了三份原件；原样跑 " + T("verify-r47.sh") + " 会停在 m39 重出那一步（它换回提交当时的九份才跑过） | 第二个提交把树里和原件同步；以后审查期间不动原件目录，或者告诉审查者用快照（H-310） |")
A("| 2 | " + T("patches/mk39.py") + " 自己数带清单的证据目录时也数了全树——H-307 说的同一种读数，下一页入库时 m39 重出会红 | 改成只数到 m39（不带 m 编号的目录照算） |")
A("| 3 | 「21:14:51 起跑」没有原件，是脚本里写死的字面量；README 说「读数都是脚本读出来的」对这一个数说过头 | PR #81 的正文入库（" + T("pr-body-81.md") + "），起跑时刻从它第 " + str(PRBL[0]) + " 行读；2b 节那一格和 LOG 里注明（H-311） |")
A("| 4 | 「复现」一节三处和脚本真正读的不一致：两遍的驱动输出在 " + T("/tmp/r46-run") + "，不在 " + T("/tmp/r45-run") + "；" + T("/tmp/r32-run") + " 不是核对脚本要的目录；「m32 入库的 mksums.py」树里没有这个文件。" + T("verify-r47.sh") + " 的头注释把可省的 " + T("/tmp/r47-run") + " 写成少不了 | 都照脚本实际读的改准（H-311） |")
A("| 5 | 入库的 " + T("patches/pre-merge-81.sh") + " 是提示句改过之后的那一份，第 3 行和存着的输出对不上，README 没点出；它的用法行写输出在 " + T("/tmp/r46-run/premerge81/") + "，实际在 " + T("/tmp/r45-run/premerge81/") + "；" + T("patches/post-merge-81.sh") + " 的头注释有三句从 post-merge-80.sh 照抄的旧话 | 2b 节和第 2 节各加一句；三处旧话改准（" + T("patches/patch-drv81.py") + "，m38、m39 里的两份和 " + T("/tmp/r46-run") + " 的原件同步，m38、m39 重出；H-312） |")
A("| 6 | 更新说明里「m23 到 m28 六页的 README 仍缺」说得不准（六页都有 README，缺的是「复现」要读的原件） | 三处都改成「复现」补不了（原件清掉了）——这一条是作者等审查的时候自己先查出的（H-308） |")
A("| 7 | H-307 的「在哪」一格把自己这一行也列进去 | 去掉；H-308 的同一格也去掉（H-313） |")
A("| 8 | 幻觉日志版本行还写「覆盖到 2026-12-12 下午」 | 改成「晚上」（H-313） |")
A("")
A("第二个提交的入库脚本是 " + T("patches/build-59.sh") + "（在 " + T(C82) + " 上跑——那是这一笔的第一个提交；照 build-58.sh 改的，只换了前提里要求的提交，多一步 patch-drv81.py）；六个文档照旧重放。")
A("")
A("第二个提交推上去之后请同一位确认（review47-2，在 dd32784e 上）。任务书 " + T("reviews/review47-2-prompt.md") + "（" + str(RPL48) + " 行），结论 " + T("reviews/review47-2.md") + "（" + str(len(REV48)) + " 行，sha16 " + T(RVS48) + "）：**通过，阻塞 0 条、不阻塞 4 条**。它核过：上一次八条都处置了；重放链原样跑 PASS（这次不用换原件）；十四份「自己的」文件和原件逐字节相同；mk39.py 只数到 m39（它临时加了 m40、m41 也不红）；两份驱动去掉注释行以后和上一个提交相同；幻觉日志 313 行、分类数对得上；范围和敏感内容扫描 0 命中；守卫 42 passed。四条（处置在第三个提交）：")
A("")
A("| 条 | 它指出的 | 处置（第三个提交） |")
A("|---|---|---|")
A("| 1 | 新错：work/LOG.md 和这一页的 README 把 review47-1 写成「在 e1f4c624 上」——那是 PR #81 的第一个提交（审它的是 review46-4）；review47-1 审的是 " + T(C82) + "。两份脚本拿 C1 当这一笔的第一个提交用，断言又恰好能过 | 两份脚本里换成 " + T(C82) + "（常量 C82），断言改成它出现在任务书和结论里；README 重出、六个文档重放（H-314） |")
A("| 2 | 新错：更新说明 PR #80 那一节多了一个重复的括号——旧句末尾已经带「（原件清掉了）」，整句替换后又带一个 | 先替换带括号的那一句，再替换剩下的（H-315） |")
A("| 3 | 「复现」一节的目录清单漏了 " + T("/tmp/r44-run") + "（m37 重出要它：mk37.py 读的 PR #79 回测的原件和驱动，没有回退）；" + T("/tmp/r45-run") + " 那一条只写了 m37，实测 m38、m39 也要；" + T("verify-r47.sh") + " 的头注释同样漏了 | 清单加一条、" + T("/tmp/r45-run") + " 那一条写全；头注释改准（H-315） |")
A("| 4 | 两处说法说宽：「m38 的四个脚本改前、改后重放，九个文件逐字节相同」——它只重放了 docs-r46a.py；文件表里 build-59.sh「只换了前提里要求的提交」，其实还多一步 patch-drv81.py | 都改准（H-315） |")
A("")
A("第三个提交的入库脚本是 " + T("patches/build-60.sh") + "（在 dd32784e 上跑；照 build-59.sh 改的，只换了前提里要求的提交）；六个文档照旧重放。")
A("")
A("## 5. 没做的")
A("")
A("- 入库的验收清单、演示 3 遍、20 单元没有重跑（PR #81 和这一笔都没动代码、判据脚本和清单）。")
A("- 主工作区还没有快进到 " + T(MC) + "（另一个会话的暂存区里还有文件，要用户定）。")
A("- 要用户拍板的 11 条和 M1 出口的补审还没有答复。")
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
SRC = [("merge.txt", None), ("pr-merge.json", Q + "pr-merge-81.json"), ("pr-merge.txt", Q + "pr-merge-81.txt"), ("driver.out", Q + "postmerge81.out"),
       ("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("verify.txt", P + "verify.txt"), ("verify/verify.out", P + "verify/verify.out"), ("sums.txt", P + "sums.txt"),
       ("patches/post-merge-81.sh", Q + "post-merge-81.sh"), ("patches/pre-merge-81.sh", Q + "pre-merge-81.sh"),
       ("premerge/driver.out", Q + "premerge81b.out"), ("premerge/first-out.txt", Q + "premerge81.out"),
       ("premerge/pytest.txt", P2 + "pytest.txt"), ("premerge/model-check.txt", P2 + "model-check.txt"),
       ("premerge/doc-guards.txt", P2 + "doc-guards.txt"), ("premerge/verify.txt", P2 + "verify.txt"), ("premerge/sums.txt", P2 + "sums.txt"),
       ("pr-body-81.md", Q + "pr-body-81.md"), ("reviews/review46-5.md", None), ("reviews/review46-5-prompt.md", None), ("reviews/review47-1.md", None), ("reviews/review47-1-prompt.md", None), ("reviews/review47-2.md", None), ("reviews/review47-2-prompt.md", None),
       ("patches/mk39.py", None), ("patches/docs-r47a.py", None), ("patches/build-58.sh", None), ("patches/verify-r47.sh", None), ("patches/msg-r47a.txt", None), ("patches/build-59.sh", None), ("patches/msg-r47b.txt", None),
       ("patches/patch-m38b.py", None), ("patches/pre-merge-82.sh", None), ("patches/patch-drv81.py", None), ("patches/build-60.sh", None), ("patches/msg-r47c.txt", None)]
DESC = {"merge.txt": "合并记录（mk39.py 用 git 和 pr-merge.json 生成）", "pr-merge.json": "合并之后读到的 gh pr view 81 的那一份",
        "pr-merge.txt": "合并那一下留下的退出码那一行（gh pr merge 81 --merge；gh 自己的输出没有留）",
        "driver.out": "post-merge-81.sh 的输出：范围核对的几行、回测的汇总行和裁决", "pytest.txt": "第 2 节的全量输出", "model-check.txt": "第 2 节的 model_check 输出",
        "doc-guards.txt": "第 2 节的四个文档守卫", "verify.txt": "m38 入库的核对脚本 verify-r46.sh 在合并提交上的输出和退出码", "verify/verify.out": "它自己写的那一份汇总",
        "sums.txt": "第 2 节的 49 个带清单的证据目录的 sha256sum -c", "post-merge-81.sh": "合并后回测的驱动（第 2 节；照 post-merge-80.sh 改的，核对脚本那一步用的是 m38 的 verify-r46.sh）",
        "pre-merge-81.sh": "两个提交合并之前那两遍的驱动（2b 节；照 pre-merge-80c.sh 改的；入库的这一份的提示句和用法行是后来改准的，见 2b 节）", "pr-body-81.md": "PR #81 的正文（合并之后留下的那一份；2b 节第一个提交那一遍的起跑时刻记在它第 17 行——没有单独的输出文件）",
        "premerge/driver.out": "第二个提交合并之前那一遍的汇总行和裁决（pre-merge-81.sh 的输出）", "premerge/first-out.txt": "第一个提交合并之前那一遍的汇总行和裁决（逐项输出被第二遍盖掉了）",
        "premerge/pytest.txt": "2b 节第二个提交那一遍的全量输出", "premerge/model-check.txt": "2b 节的 model_check 输出", "premerge/doc-guards.txt": "2b 节的四个文档守卫",
        "premerge/verify.txt": "m38 入库的核对脚本在 eca93cbc 上的输出和退出码", "premerge/sums.txt": "2b 节的 49 个带清单的证据目录的 sha256sum -c",
        "review46-5.md": "第二个提交的确认（在 eca93cbc 上；第 4 节；原件在 /tmp/r47-run，不在时只用树里的这一份）", "review46-5-prompt.md": "确认的任务书", "review47-1.md": "这一笔第一个提交的只读审查（在 c97ee0f5 上；4b 节）", "review47-1-prompt.md": "只读审查的任务书", "review47-2.md": "第二个提交的确认（在 dd32784e 上；4b 节）", "review47-2-prompt.md": "确认的任务书",
        "mk39.py": "入库和写这一页（这一笔自己的脚本、说明和确认的原件：原件在 /tmp/r47-run，不在时只用树里的这一份）", "docs-r47a.py": "这一笔的文档脚本",
        "build-58.sh": "第一个提交的入库脚本（在 52ac7fd5 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
        "verify-r47.sh": "这一笔的核对脚本：六个文档、阶段报告、交接、T28b 的回执退回去，依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py、docs-r47a.py，要和提交里的逐字节相同；m37、m38、m39 重出一样；守卫；清单",
        "msg-r47a.txt": "第一个提交的说明", "build-59.sh": "第二个提交的入库脚本（在 c97ee0f5 上跑；照 build-58.sh 改的，只换了前提里要求的提交，多一步 patch-drv81.py）", "msg-r47b.txt": "第二个提交的说明", "build-60.sh": "第三个提交的入库脚本（在 dd32784e 上跑；照 build-59.sh 改的，只换了前提里要求的提交）", "msg-r47c.txt": "第三个提交的说明", "patch-m38b.py": "review46-5 第 1、4、5 条：改 m38 里四个脚本的说明和提示句；另外把 mk38.py 数带清单目录的读数改成只数到 m38（原件同步，m38 重出）", "patch-drv81.py": "只读审查第 5 条：改 m38、m39 里 pre-merge-81.sh 的用法行和 m39 里 post-merge-81.sh 的头注释（/tmp/r46-run 的原件同步，m38、m39 重出）", "pre-merge-82.sh": "这一笔合并之前那一遍的驱动（读数写在 PR #82 的正文里，不进这一页）"}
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
    p = D + rel; b = open(src, "rb").read()
    if os.path.isfile(p):
        if open(p, "rb").read() == b: continue
        assert WRITE, ("树里入库的和原件不一样", rel)
    else:
        assert WRITE, ("树里还没有这一份，要先 --write", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(src, p)
for rel, src in SRC:
    A("| " + T(rel) + " | " + DESC[rel if rel in DESC else rel.split("/")[-1]] + " |")
A("")
A("## 复现")
A("")
A("这一页的读数来自 PR #81 合并之后的那一遍和它两个提交合并之前的那两遍。脚本真正读的目录（" + T("patches/mk39.py") + "、" + T("patches/verify-r47.sh") + " 里的）：")
A("")
A("- " + T("/tmp/r46-run") + "：合并记录（pr-merge.json、pr-merge.txt）、合并后那一遍的原件（postmerge81/ 和 postmerge81.out）、两遍合并前整遍的驱动输出（premerge81.out、premerge81b.out）、两个驱动、PR #81 的正文（pr-body-81.md）。")
A("- " + T("/tmp/r44-run") + "：m37 重出要它（mk37.py 读的 PR #79 回测的原件和驱动，没有回退）——核对脚本第一步就是 m37 重出。")
A("- " + T("/tmp/r45-run") + "：第二个提交合并之前那一遍的逐项原件（premerge81/；第一个提交那一遍的逐项输出被它盖掉了）；m37、m38、m39 重出都要它。")
A("- " + T("/tmp/r47-run") + "：这一笔自己的脚本、说明和三份审查结论（review46-5、review47-1、review47-2）的原件（可省：不在就只用树里的；第三个提交的确认 review47-3 入库在 m40 的 reviews/ 里）。")
A("- " + T("/tmp/bot-wt") + "：驱动里游离检出的位置（r47pm81、r48pm82）。")
A("- 核对脚本还会调 m37 的 k086-regen.sh，它要 " + T("/tmp/r38-run") + "、" + T("/tmp/r39-run") + "、" + T("/tmp/r39-review3") + "、" + T("/tmp/r41-run") + "、" + T("/tmp/r42-run") + "、" + T("/tmp/r43-run") + " 在（见 m37 的「复现」一节）。")
A("")
A("这些目录清掉之后：只比对会失败（回测的原件没有回退），这一页的文件照样在树里。重出这一页（只比对）：")
A("")
A(FENCE)
A("python3 work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py .        # 要 /tmp/r45-run、/tmp/r46-run 在（合并记录、回测的原件、两个驱动）；这一笔自己的脚本在 /tmp/r47-run，不在就只用树里的")
A("bash work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh . /tmp/m39-verify   # 六个文档、阶段报告、交接、T28b 的回执退回去依次重放四个文档脚本，要和提交里的逐字节相同；m37、m38、m39 重出一样；守卫、全部清单")
A(FENCE)
A("")
A("重出这一页的清单用 " + T("/tmp/r32-run/mksums.py") + "（原件；m32 那一页没有把它入库，树里没有这个文件——只有入库脚本用，核对脚本不用）。合并后回测的驱动 " + T("patches/post-merge-81.sh") + " 写死了开发机的路径和游离检出的位置，照着改，别原样跑（用法在它的头注释里）。")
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
