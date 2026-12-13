#!/usr/bin/env python3
"""m37（第 45 轮，PR #80 的第一笔）：PR #79 的合并记录和合并之后的回测（全量、model_check、三个文档守卫、入库的核对脚本、m1 到 m36 的清单），都在合并提交的干净检出上跑；
K-086 落成文档守卫（scripts/tests/evidence_readme_sources_test.py）的先红后绿：红的两份输出、绿、两个变异、规矩之前写的页重不重得出、五个重出的页和六个清单的核对。
PR #79 合并之后不再另开「只记上一次合并」的 PR，它的合并记录和回测并进阶段收尾这一笔（证据就是这一页）。
第二个提交记整段只读审查（review46-1）的处置：守卫的范围放宽、这一页自己漏写的三个目录、四份生成脚本的退出码（3b 节）。
读数都是脚本从输出文件和 git 里读出来的。用法：mk37.py <检出> [--write]"""
import hashlib, importlib.util, io, json, os, re, shutil, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96); FENCE = BT * 3; NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m37-stage-close-2026-12-12/"
D = ROOT + "/" + E
Q = "/tmp/r44-run/"; P = Q + "postmerge79/"; W = "/tmp/r45-run/"
PM, MC, SH, C2, C1 = "f095e31f", "f86ad56a", "c9d647ec", "038728a7", "6db1ddb7"      # 之前的主线（PR #78 的合并提交）、PR #79 的合并提交、它的头、第二个、第一个提交
EVD = "work/p10-product-polish/evidence/"
TEST = "scripts/tests/evidence_readme_sources_test.py"
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def rd(p): return io.open(p, encoding="utf-8").read()
def lines(p): return rd(p).rstrip(NL).split(NL)
def only(ls, pre):
    x = [l for l in ls if l.startswith(pre)]
    assert len(x) == 1, (pre, len(x))
    return x[0]
def dl(ls, key): return only(ls, key)[len(key):].strip()          # 驱动输出里的「键：值」
# 这一笔自己的脚本、说明和输出：原件在 /tmp/r45-run。在就以它为准（--write 的时候入库；只比对的时候要逐字节相同），不在就只用树里入库的那一份（K-086 说的回退）。
OWN = {"patches/" + n: W + n for n in ("mk37.py", "docs-r45a.py", "build-53.sh", "verify-r43.sh", "msg-r45a.txt", "patch-mk-old.py", "old-gen-probe.sh",
                                        "k086-mutate.py", "k086-regen.sh", "pre-merge-80.sh", "patch-test2.py", "patch-test2b.py", "patch-test2c.py", "patch-readmes2.py", "patch-mk-exit.py", "patch-mk-exit-b.py", "patch-mk37d.py", "patch-mk37e.py", "patch-manager.py", "docs-r45b.py", "build-54.sh", "verify-r44.sh", "msg-r45b.txt", "patch-test3.py", "patch-mk37f.py", "docs-r45c.py", "build-55.sh", "verify-r45.sh", "msg-r45c.txt")}
# 先红后绿的输出、四个文档守卫和第一遍全量的输出也是这一笔自己的东西：原件在 /tmp/r45-run，同样有回退。
OWN.update({"tdd/red-first-version.out": W + "tdd-k086-red.out", "tdd/red-on-f86ad56a.out": W + "tdd/k086-red-on-f86ad56a.out", "tdd/green.out": W + "tdd/k086-green.out",
             "tdd/mutate.out": W + "tdd/k086-mutate.out", "tdd/mut-1-no-m28-row.out": W + "tdd/mut-1-no-m28-row.out", "tdd/mut-2-m34-readme-reverted.out": W + "tdd/mut-2-m34-readme-reverted.out",
             "tdd/mut-0-restored.out": W + "tdd/mut-0-restored.out", "tdd/old-gen-probe.out": W + "old-gen-probe.out", "tdd/regen-first-run.out": W + "tdd/regen-first-run.out",
             "tdd/regen.out": W + "tdd/regen.out", "pytest-first.out": W + "pytest-a.txt",
             "tdd/scope2-red-on-ba8a23b7.out": W + "tdd/scope2-red-on-ba8a23b7.out", "tdd/scope2-green.out": W + "tdd/scope2-green.out", "tdd/m35-regen.out": W + "tdd/m35-regen.out",
             "tdd/exit-before.out": W + "tdd/exit-before.out", "tdd/exit-after.out": W + "tdd/exit-after.out",
             "tdd/scope3-red-on-0a080610.out": W + "tdd/scope3-red-on-0a080610.out", "tdd/scope3-green.out": W + "tdd/scope3-green.out",
             "reviews/review46-2.md": W + "review46-2.md", "reviews/review46-2-prompt.md": W + "review46-2-prompt.md",
             "reviews/review46-1.md": W + "review46-1.md", "reviews/review46-1-prompt.md": W + "review46-1-prompt.md", "reviews/first_version_probe.py": W + "first_version_probe.py",
             "premerge/driver.out": W + "premerge80.out", "premerge/pytest.txt": W + "premerge80/pytest.txt", "premerge/model-check.txt": W + "premerge80/model-check.txt",
             "premerge/doc-guards.txt": W + "premerge80/doc-guards.txt", "premerge/verify.txt": W + "premerge80/verify.txt", "premerge/sums.txt": W + "premerge80/sums.txt"})
def own(rel):
    tmp, p = OWN[rel], D + rel
    if not os.path.isfile(tmp):
        assert os.path.isfile(p), ("树里入库的那一份和 /tmp/r45-run 里的都不在", rel)
        return
    b = open(tmp, "rb").read()
    if os.path.isfile(p):
        if open(p, "rb").read() == b: return
        assert WRITE, ("树里入库的和 /tmp/r45-run 里的不一样", rel)
    else:
        assert WRITE, ("树里还没有这一份，要先 --write", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(tmp, p)
def own_rd(rel):
    own(rel); return rd(D + rel)
L = []
def A(s): L.append(s)

# ---------------- 事实：合并
PRJ = json.loads(rd(Q + "pr-merge-79.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 79 and PRJ["mergedAt"] == "2026-12-12T23:00:31Z" and PRJ["baseRefName"] == "main", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
assert lines(Q + "pr-merge-79.txt") == ["gh pr merge rc=0"], lines(Q + "pr-merge-79.txt")
FULL = git("rev-parse", MC, MC + "^", MC + "^2").split(NL)
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert FULL[1] == git("rev-parse", PM) and FULL[2] == git("rev-parse", SH) and TREE[0] == TREE[1], (FULL, TREE)
CT = git("log", "-1", "--format=%cI", MC); assert CT == "2026-12-13T07:00:30+08:00", CT
SUBJ = git("log", "-1", "--format=%s", MC); assert SUBJ.startswith("Merge pull request #79 "), SUBJ
COMMITS = [l.split()[0] for l in git("log", "--format=%h %p", PM + ".." + SH).split(NL)]
assert COMMITS == [SH, C2, C1], COMMITS
DOCS6 = ["work/LOG.md", "work/p10-product-polish/PLAN.md", "docs/product/ACCEPTANCE.md", "docs-public/RELEASE-NOTES.md", "docs/product/AI-HALLUCINATION-LOG.md", "docs/product/KNOWN-ISSUES.md"]
ALLF = [f for f in git("diff", "--name-only", PM, MC).split(NL) if f]
assert all(f.startswith(EVD + "m35-post-merge-77-2026-12-12/") or f.startswith(EVD + "m36-post-merge-78-2026-12-12/") or f in DOCS6 for f in ALLF), [f for f in ALLF if not f.startswith(EVD)]
NM36 = sum(1 for f in ALLF if f.startswith(EVD + "m36-post-merge-78-2026-12-12/")); NM35 = sum(1 for f in ALLF if f.startswith(EVD + "m35-post-merge-77-2026-12-12/")); NDOC = len(ALLF) - NM36 - NM35
CHANGED = [c for c in git("diff", "--name-only", PM, MC, "--", "scripts", "app").split(NL) if c]
assert CHANGED == [], CHANGED
LOGARGS = ["log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "4", MC]
MERGE = NL.join([
    "合并提交 " + MC + "（PR #79；gh pr merge 79 --merge，输出只留下退出码那一行：gh pr merge rc=0）",
    "mergedAt " + PRJ["mergedAt"] + "（当地 18:00:31）；headRefOid " + PRJ["headRefOid"] + "；baseRefName " + PRJ["baseRefName"] + "；state " + PRJ["state"],
    "$ git log -1 --format='%h %p %cI %s' " + MC,
    git("log", "-1", "--format=%h %p %cI %s", MC),
    "树：" + MC + "^{tree} 和 " + SH + "^{tree} " + ("相同" if TREE[0] == TREE[1] else "不同") + "（" + TREE[0][:12] + "）",
    "$ git log --format=\"%h %p %ad %s\" --date=\"format:%m-%d %H:%M:%S\" -n 4 " + MC,
] + git(*LOGARGS).split(NL) + [
    "PR #79 的三个提交（从新到旧）：" + "、".join(COMMITS) + "；相对 " + PM + " 改了 " + str(len(ALLF)) + " 个文件 = m36 " + str(NM36) + " + m35 " + str(NM35) + " + 六个文档 " + str(NDOC),
    "scripts/、app/ 相对 " + PM + " 的改动：" + repr(CHANGED),
])
assert '"number":79' not in MERGE and PRJ["mergeCommit"]["oid"][:8] == MC

# ---------------- 事实：回测
DR = lines(Q + "postmerge79.out"); assert DR[-1] == "driver rc=0" and DR[-2] == "POST-MERGE RESULT: PASS" and len(DR) == 10, DR
assert DR[0] == "scripts/ app/ 相对 " + PM + " 的改动：[]" and DR[1].startswith("相对 " + PM + " 改了的文件里，不在证据目录和六个文档里的个数：0"), DR[:2]
DRV = rd(Q + "post-merge-79.sh"); assert DRV.count("verify-r42") == 4 and "verify-r40" not in DRV and "W=/tmp/bot-wt/r45pm79" in DRV and "RUN=/tmp/r44-run/postmerge79" in DRV, None
PY = lines(P + "pytest.txt"); PYS = [l for l in PY if re.match(r"^\d+ (passed|failed)", l)][-1]
assert PYS == "478 passed, 11 subtests passed in 218.16s (0:03:38)" and PY[-1] == "pytest rc=0", (PYS, PY[-1])
PYT = re.search(r"(2026-12-12 \d\d:\d\d:\d\d)", PY[0]).group(1); assert MC + "（PR #79；游离检出 /tmp/bot-wt/r45pm79" in PY[0], PY[0][:80]
assert dl(DR, "全量：") == PYS + " pytest rc=0", dl(DR, "全量：")
MCk = lines(P + "model-check.txt"); MCS = [l for l in MCk if "pass=" in l and "fail=" in l][-1].strip()
assert MCS.replace(" ", "") == "pass=15fail=0" and MCk[-1] == "model_check rc=0" and dl(DR, "model_check：") == MCS + " model_check rc=0", (MCS, MCk[-1])
G = lines(P + "doc-guards.txt"); GSUM = [l for l in G if " passed" in l][-1]
assert GSUM == "37 passed in 2.30s" and G[-1] == "guards rc=0" and dl(DR, "文档守卫：") == GSUM + " guards rc=0", (GSUM, G[-1])
V = lines(P + "verify.txt"); assert V[-2:] == ["VERIFY RESULT: PASS", "verify-r42 rc=0"] and dl(DR, "核对脚本：") == "m35 的树外原件的核对：rc=0；EXT TEST: PASS VERIFY RESULT: PASS verify-r42 rc=0", dl(DR, "核对脚本：")
VE = lines(P + "verify/verify.out"); assert only(VE, "m36 重出：").endswith("rc=0；这一页和重出来的一样（129 行，32 个文件）"), only(VE, "m36 重出：")
DIRS13 = ["m1-clean-install-2026-12-09", "m2-ui-footprint-2026-12-08", "m26-clone-source-2026-12-11", "m27-post-merge-regression-2026-12-11", "m28-post-merge-71-2026-12-12", "m29-post-merge-72-2026-12-12",
          "m30-clone-failure-2026-12-12", "m31-post-merge-74-2026-12-12", "m32-post-merge-75-2026-12-12", "m33-post-merge-76-2026-12-12", "m34-k083-2026-12-12", "m35-post-merge-77-2026-12-12", "m36-post-merge-78-2026-12-12"]
SUMS = lines(P + "sums.txt"); assert len(SUMS) == 13 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS) and [l.split()[0] for l in SUMS] == DIRS13, SUMS
assert dl(DR, "清单：") == "13 个目录 rc=0", dl(DR, "清单：")
END = re.match(r"检出是否干净：\[\] 负载 ([\d.]+ [\d.]+ [\d.]+) (\d\d:\d\d:\d\d)$", DR[7]); assert END, DR[7]
ENDT = END.group(2)
GT = re.search(r"(\d\d:\d\d:\d\d)", G[0]).group(1); assert PYT[-8:] < ENDT and GT < ENDT, (PYT, GT, ENDT)

# ---------------- 事实：K-086 先红后绿
def pages_in(name):
    ls = [l for l in own_rd("tdd/" + name).rstrip(NL).split(NL) if l.startswith("E  ") and "AssertionError" in l]
    assert ls, name
    return sorted(set(re.findall(r"'(m\d\d)-[a-z0-9-]+-2026-12-\d\d':", ls[0])))
R0 = own_rd("tdd/red-first-version.out").rstrip(NL).split(NL); assert "1 failed, 4 passed" in R0[-1] and "..F.." in R0[0] and R0[0].strip().endswith("[100%]"), R0[:1]
N0 = len(set(re.findall(r"'(m\d\d)-[a-z0-9-]+-2026-12-\d\d':", [l for l in R0 if l.startswith("E  ")][0])))      # 第一版报出的页数（多报的 15 处也在内）
R1 = own_rd("tdd/red-on-f86ad56a.out").rstrip(NL).split(NL); FIX = pages_in("red-on-f86ad56a.out")
assert "1 failed, 4 passed" in R1[-1] and FIX == ["m20", "m29", "m30", "m32", "m33", "m34"], (R1[-1], FIX)
RG = own_rd("tdd/green.out").rstrip(NL).split(NL); assert RG[-1] == "5 passed in 0.10s", RG[-1]
RM = own_rd("tdd/mutate.out").rstrip(NL).split(NL); assert RM[-1] == "MUTATION RESULT: PASS" and len(RM) == 4, RM
RP = own_rd("tdd/old-gen-probe.out").rstrip(NL).split(NL); assert len(RP) == 11 and all(" rc=1 | " in l for l in RP[:10]) and RP[10] == "检出有没有被改动：[]", (len(RP), RP[10])
OLD = [l.split(" rc=")[0] for l in RP[:10]]
spec = importlib.util.spec_from_file_location("k086", ROOT + "/" + TEST); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
KG = mod.KNOWN_GAPS; NKG = len(KG); NKD = sum(len(v["dirs"]) for v in KG.values())
assert NKG == 6 and sorted(k[:3] for k in KG) == ["m23", "m24", "m25", "m26", "m27", "m28"], (NKG, NKD)
assert mod.undisclosed(mod.EVIDENCE / "m36-post-merge-78-2026-12-12") == {}
assert NKD == 53, NKD      # 第二版（范围放宽之后）：表里六页 53 处
import pathlib, tempfile
def gaps_at(rev):      # 用同一个查法去查某个提交里的页：把那一页的脚本和 README 从 git 里取到临时目录里再查（不碰检出）
    names = [x for x in git("ls-tree", "-r", "--name-only", rev, "--", EVD).split(NL) if x]
    pages = sorted(set(x[len(EVD):].split("/patches/")[0] for x in names if "/patches/" in x and mod.SCRIPT.match(x.rsplit("/", 1)[1])))
    tot = {}
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        for pg in pages:
            d = os.path.join(td, pg); os.makedirs(d + "/patches")
            for x in names:
                if x[len(EVD):].startswith(pg + "/patches/") and mod.SCRIPT.match(x.rsplit("/", 1)[1]):
                    open(os.path.join(d, x[len(EVD) + len(pg) + 1:]), "wb").write(subprocess.check_output(["git", "-C", ROOT, "show", rev + ":" + x]))
            if EVD + pg + "/README.md" in names:
                open(d + "/README.md", "wb").write(subprocess.check_output(["git", "-C", ROOT, "show", rev + ":" + EVD + pg + "/README.md"]))
            tot[pg] = mod.undisclosed(pathlib.Path(d))
    return {k: v for k, v in tot.items() if v}
THEN = gaps_at(MC); NALL = len(THEN); NDALL = sum(len(v) for v in THEN.values())
FIXED = sorted(k for k in THEN if k not in KG); NFIX = len(FIXED); NFIXD = sum(len(THEN[k]) for k in FIXED)
NKD1 = sum(len(THEN[k]) for k in THEN if k in KG); assert NKD1 == 47, NKD1      # 第一版（只认四类名字）的时候表里六页的处数
assert (NALL, NDALL, NFIX, NFIXD, NKD1) == (12, 58, 6, 11, 47), (NALL, NDALL, NFIX, NFIXD, NKD1)
assert sorted(k[:3] for k in FIXED) == FIX, (FIXED, FIX)
RR = own_rd("tdd/regen.out").rstrip(NL).split(NL); assert RR[-1] == "REGEN RESULT: PASS" and sum(1 for l in RR if "只比对：这一页和重出来的一样" in l) == 5 and sum(1 for l in RR if "清单校验：rc=0" in l) == 6, RR[-1]
PA = own_rd("pytest-first.out").rstrip(NL).split(NL); PAS = [l for l in PA if re.match(r"^\d+ (failed|passed)", l)][-1]
assert PAS == "1 failed, 482 passed, 11 subtests passed in 217.75s (0:03:37)" and "test_the_pytest_line_in_acceptance_matches_what_is_collected" in NL.join(PA), PAS
NTEST = 482 + 1
C1 = "ba8a23b7"      # 这一笔的第一个提交
DR2 = own_rd("premerge/driver.out").rstrip(NL).split(NL)
assert len(DR2) == 11 and DR2[-2:] == ["PRE-MERGE RESULT: PASS", "driver rc=0"], DR2
assert DR2[0] == "scripts/ app/ 相对 " + MC + " 的改动：[ 1 file changed, 196 insertions(+)]" and DR2[1] == "scripts/、app/ 里相对 " + MC + " 改了的文件：[" + TEST + " ]", DR2[:2]
assert DR2[2].startswith("相对 " + MC + " 改了的文件里，不在证据目录、六个文档和新加的那一条测试里的个数：0"), DR2[2]
PY2 = own_rd("premerge/pytest.txt").rstrip(NL).split(NL); PYS2 = [l for l in PY2 if re.match(r"^\d+ (passed|failed)", l)][-1]
assert PYS2 == "483 passed, 11 subtests passed in 217.19s (0:03:37)" and PY2[-1] == "pytest rc=0" and C1 + "（PR #80 的第一个提交" in PY2[0], (PYS2, PY2[0][:60])
PYT2 = re.search(r"(2026-12-12 \d\d:\d\d:\d\d)", PY2[0]).group(1); assert dl(DR2, "全量：") == PYS2 + " pytest rc=0"
MC2 = own_rd("premerge/model-check.txt").rstrip(NL).split(NL); MCS2 = [l for l in MC2 if "pass=" in l][-1].strip(); assert MCS2 == "pass=15 fail=0" and dl(DR2, "model_check：") == MCS2 + " model_check rc=0", MCS2
G2 = own_rd("premerge/doc-guards.txt").rstrip(NL).split(NL); GS2 = [l for l in G2 if " passed" in l][-1]; assert GS2 == "42 passed in 2.42s" and dl(DR2, "文档守卫：") == GS2 + " guards rc=0", GS2
SUM2 = own_rd("premerge/sums.txt").rstrip(NL).split(NL); assert len(SUM2) == 15 and all(l.endswith(" rc=0") for l in SUM2) and dl(DR2, "清单：") == "15 个目录 rc=0", len(SUM2)
assert "VERIFY RESULT: PASS verify-r43 rc=0" in dl(DR2, "核对脚本："), dl(DR2, "核对脚本：")
END2 = re.search(r"(\d\d:\d\d:\d\d)$", [l for l in DR2 if l.startswith("检出是否干净")][0]).group(1); assert PYT2[-8:] < END2
assert git("rev-parse", "--short=8", C1) == C1 and git("rev-parse", C1 + "^").startswith(MC), "第一个提交要是在 " + MC + " 之上"
NALL2 = len([f for f in git("diff", "--name-only", MC, C1).split(NL) if f])
# ---------------- 事实：第二个提交（只读审查 review46-1 的处置）
def wide_at(rev):      # 第二版的口径连「复现」点到的脚本一起查，所以把每页的 patches/、scripts/ 和 README 整个从 git 里取到临时目录（不碰检出）
    names = [x for x in git("ls-tree", "-r", "--name-only", rev, "--", EVD).split(NL) if x]
    pages = sorted(set(x[len(EVD):].split("/")[0] for x in names if "/patches/" in x or "/scripts/" in x or x.endswith("/README.md")))
    tot = {}
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        for pg in pages:
            for x in names:
                rel = x[len(EVD):]
                if rel.startswith(pg + "/") and ("/patches/" in rel or "/scripts/" in rel or rel == pg + "/README.md"):
                    dst = os.path.join(td, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
                    open(dst, "wb").write(subprocess.check_output(["git", "-C", ROOT, "show", rev + ":" + x]))
            tot[pg] = mod.undisclosed(pathlib.Path(td) / pg)
    return {k: v for k, v in tot.items() if v}
W0 = wide_at(MC); W1 = wide_at(C1)
assert (len(W0), sum(len(v) for v in W0.values())) == (16, 69), (len(W0), sum(len(v) for v in W0.values()))
assert (len(W1), sum(len(v) for v in W1.values())) == (10, 58), (len(W1), sum(len(v) for v in W1.values()))
WNEW = sorted(k for k in W1 if k not in KG); assert [k[:3] for k in WNEW] == ["m22", "m35", "m7-", "m8-"], WNEW
NADD = {k[:3]: len(W1[k]) for k in KG}; assert NADD == {"m23": 3, "m24": 9, "m25": 5, "m26": 24, "m27": 3, "m28": 9}, NADD
NDW1 = sum(len(v) for v in W1.values())
NOW = mod.gaps(); assert sorted(NOW) == sorted(KG) and sum(len(v) for v in NOW.values()) == 53, NOW
NPAGES = len([p for p in mod.pages_with_scripts(mod.EVIDENCE) if int(p.name[1:p.name.index("-")]) <= 37]); assert NPAGES == 34, NPAGES      # 34：第三个提交补上只写文件名点到的脚本；只数到这一页，后面再加页不改变这里的数（收尾那一笔改的）
NPAGES1 = sorted(p.name[:3] for p in mod.EVIDENCE.iterdir() if p.is_dir() and (p / "patches").is_dir() and int(p.name[1:p.name.index("-")]) <= 37 and any(mod.SCRIPT.match(q.name) for q in (p / "patches").iterdir() if q.is_file()))
assert NPAGES1 == ["m20", "m23", "m24", "m25", "m26", "m27", "m28", "m29", "m30", "m31", "m32", "m33", "m34", "m35", "m36", "m37"], NPAGES1      # 只认四类名字的时候要查的页
S2R = own_rd("tdd/scope2-red-on-ba8a23b7.out").rstrip(NL).split(NL); S2RT = NL.join(S2R)
assert "2 failed, 3 passed" in S2R[-1] and all("'" + k in S2RT for k in WNEW), S2R[-1]
S2G = own_rd("tdd/scope2-green.out").rstrip(NL).split(NL); assert S2G[-1].startswith("5 passed in "), S2G[-1]; GS2N = S2G[-1]
M35 = own_rd("tdd/m35-regen.out").rstrip(NL).split(NL); assert M35 == ["这一页和重出来的一样（199 行，54 个文件）"], M35
XB = own_rd("tdd/exit-before.out").rstrip(NL).split(NL); XA = own_rd("tdd/exit-after.out").rstrip(NL).split(NL)
assert [l[3:6] for l in XA if l.startswith("== ")] == ["m30", "m32", "m33", "m34"] and [l for l in XB if l.startswith("== ")] == [l for l in XA if l.startswith("== ")]
assert sum(1 for l in XB if "README 多了一行之后：rc=0；这一页写了" in l) == 4 and sum(1 for l in XA if "README 多了一行之后：rc=1；这一页和重出来的不一样" in l) == 4, (len(XB), len(XA))
assert sum(1 for l in XA if "rc=0；这一页和重出来的一样" in l) == 8, XA
EX = ["m30", "m32", "m33", "m34"]
for k in EX:      # 改过的四份脚本：树里的和提交 ba8a23b7 里的不一样，收尾那一句在
    pg = [x for x in git("ls-tree", "-d", "--name-only", C1 + ":" + EVD).split(NL) if x.startswith(k + "-")]
    assert len(pg) == 1, (k, pg)
    assert 'sys.exit(1)      # 只比对而不一致' not in git("show", C1 + ":" + EVD + pg[0] + "/patches/mk" + k[1:] + ".py"), k
    assert 'sys.exit(1)      # 只比对而不一致：退出码不能是 0' in rd(ROOT + "/" + EVD + pg[0] + "/patches/mk" + k[1:] + ".py"), k
RV2 = own_rd("reviews/review46-2.md").rstrip(NL).split(NL); assert RV2[0] == "通过；阻塞 0 条、不阻塞 10 条。" and len(RV2) == 86 and "## 二、不阻塞（10 条）" in NL.join(RV2) and all(("C%d" % i) in NL.join(RV2) for i in range(1, 11)), (RV2[0], len(RV2))
RS2 = __import__("hashlib").sha256(open(W + "review46-2.md", "rb").read()).hexdigest()[:16]; assert RS2 == "929c7e07449a7199", RS2
S3RT = own_rd("tdd/scope3-red-on-0a080610.out"); S3R = S3RT.rstrip(NL).split(NL)[-1]; assert S3R == "1 failed, 4 passed in 0.29s" and "'m37-stage-close-2026-12-12': {'bot-demo-047'" in S3RT, S3R
S3G = own_rd("tdd/scope3-green.out").rstrip(NL).split(NL)[-1]; assert S3G.startswith("5 passed in "), S3G
assert (len(ALLF), NM36, NM35, NDOC) == (40, 32, 2, 6), (len(ALLF), NM36, NM35, NDOC)      # 第 1 节的算式（复查 C2）
RV = own_rd("reviews/review46-1.md").rstrip(NL).split(NL); assert RV[0] == "通过；阻塞 0 条、不阻塞 9 条。" and len(RV) == 134 and sum(1 for l in RV if l.startswith("## B")) == 9, (RV[0], len(RV))
def sha16f(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
RS = sha16f(W + "review46-1.md"); assert RS == "878d619f20531ce5", RS
assert sha16f(W + "first_version_probe.py") == "614a9a2132183d2c" and sha16f(W + "review46-1-prompt.md") == "525a84cb6e7f95af"
SRC = [("merge.txt", None), ("pr-merge.json", Q + "pr-merge-79.json"), ("pr-merge.txt", Q + "pr-merge-79.txt"), ("driver.out", Q + "postmerge79.out"),
       ("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"), ("verify.txt", P + "verify.txt"),
       ("verify/verify.out", P + "verify/verify.out"), ("sums.txt", P + "sums.txt"), ("patches/post-merge-79.sh", Q + "post-merge-79.sh"),
       ("tdd/red-first-version.out", W + "tdd-k086-red.out"), ("tdd/red-on-f86ad56a.out", W + "tdd/k086-red-on-f86ad56a.out"), ("tdd/green.out", W + "tdd/k086-green.out"),
       ("tdd/mutate.out", W + "tdd/k086-mutate.out"), ("tdd/mut-1-no-m28-row.out", W + "tdd/mut-1-no-m28-row.out"), ("tdd/mut-2-m34-readme-reverted.out", W + "tdd/mut-2-m34-readme-reverted.out"),
       ("tdd/mut-0-restored.out", W + "tdd/mut-0-restored.out"), ("tdd/old-gen-probe.out", W + "old-gen-probe.out"), ("tdd/regen-first-run.out", W + "tdd/regen-first-run.out"),
       ("tdd/regen.out", W + "tdd/regen.out"), ("pytest-first.out", W + "pytest-a.txt")]
SRC += [(k, None) for k in sorted(OWN) if k not in {rel for rel, _ in SRC}]      # 这一笔自己的东西（patches/、tdd/、premerge/、reviews/）都走 own() 的回退
SRC = [(rel, None if (src is not None and src.startswith(W)) else src) for rel, src in SRC]      # /tmp/r45-run 下来的都走 own() 的回退
for rel in OWN: own(rel)

# ---------------- README
A("# m37 · 第 45 轮：PR #79 的合并记录和合并后的回测；K-086 落成文档守卫；整段只读审查的处置（PR #80）")
A("")
A("基座 DS-Bot 0.4.7（这一笔没动产品代码、安装器、教程和插件，回测测的是主线合并之后的样子）。这一页记两样。一是 PR #79（第 44 轮第一笔，证据 m36）的合并和合并之后的回测——PR #79 合并之后没有再另开「只记上一次合并」的 PR（那样一轮套一轮），并进阶段收尾这一笔记。二是 K-086 落成文档守卫：" + T(TEST) + " 的先红后绿，连同补齐的六个旧页。读数都是 " + T("patches/mk37.py") + " 从输出文件和 git 里读的。整段只读审查（review46-1）的结论在 reviews/ 里，处置在 3b 节；阶段报告和交接（work/p10-product-polish/STAGE-REPORT-2026-12-12.md、work/HANDOFF.md）和这一页在同一个提交里。")
A("")
A("## 1. 合并（PR #79）")
A("")
A("- 命令：" + T("gh pr merge 79 --merge") + "；gh 自己的输出没有留，只有外面记的退出码那一行（" + T("pr-merge.txt") + "）。")
A("- gh 记的（" + T("pr-merge.json") + "）：" + T("mergedAt " + PRJ["mergedAt"]) + "，当地 18:00:31；头 " + T(SH) + "；合进 " + T(PRJ["baseRefName"]) + "；状态 " + T(PRJ["state"]) + "。")
A("- 合并提交 " + T(MC) + "：父提交 " + T(PM) + "（PR #78 的合并提交）和 " + T(SH) + "；树和 " + T(SH) + " 的相同；提交时刻 " + T(CT) + "（" + T("merge.txt") + " 是脚本用 git 和 gh 的记录生成的）。")
A("- PR #79 一共三个提交，从新到旧 " + "、".join(T(c) for c in COMMITS) + "；相对 " + T(PM) + " 改了 " + str(len(ALLF)) + " 个文件 = m36 " + str(NM36) + " + m35 " + str(NM35) + " + 六个文档 " + str(NDOC) + "；" + T("scripts/") + "、" + T("app/") + " 一个文件都没动。")
A("")
A("## 2. 合并后的回测（都在 " + T(MC) + " 的干净检出上）")
A("")
A("驱动是作者写的 " + T("patches/post-merge-79.sh") + "（游离检出 /tmp/bot-wt/r45pm79，跑之前 " + T("git status --porcelain") + " 为空；输出写 /tmp/r44-run/postmerge79/）。全量 pytest 起跑 " + PYT + "，收 " + ENDT + "（驱动输出末行）。")
A("")
A("| 步骤 | 读数 | 原件 |")
A("|---|---|---|")
A("| 全量 " + T("python3 -m pytest -q -p no:cacheprovider scripts/tests") + " | " + T(PYS) + "；退出码 0 | " + T("pytest.txt") + " |")
A("| model_check | " + T(MCS) + "；退出码 0 | " + T("model-check.txt") + " |")
A("| 三个文档守卫 | " + T(GSUM) + "；退出码 0 | " + T("doc-guards.txt") + " |")
A("| m36 入库的 " + T("verify-r42.sh") + " | PASS：三个文档脚本严跑、最后一个再干跑，六个文档和提交里的逐字节相同，m36 重出一样（129 行，32 个文件），两页的 " + T("ext-test.py") + " PASS | " + T("verify.txt") + "、" + T("verify/verify.out") + " |")
A("| m1 到 m36 的清单 | " + str(len(SUMS)) + " 个目录 " + T("sha256sum -c") + " 都是 rc=0；名单沿用上一页，带清单的证据目录一共 48 个，其余的由 " + T("scripts/tests/evidence_checksums_test.py") + " 的 " + T("test_every_manifest_verifies_inside_its_own_directory") + " 管 | " + T("sums.txt") + " |")
A("| 改动范围 | " + T("scripts/") + "、" + T("app/") + " 相对 " + T(PM) + " 的改动 " + T("[]") + "；不在证据目录和六个文档里的改动数 0 | " + T("driver.out") + " |")
A("")
A("入库的验收清单没有重跑，理由同 m36 第 3 节：相对 " + T(PM) + " 的全部改动只有 m35、m36 和六个文档，清单的第 2 到 12 步、它调的脚本和演示脚本都不读它们；第 1 步的全量 pytest 读文档和清单，那一步就是上面跑过的全量。整份驱动输出（10 行）在 " + T("driver.out") + "，末两行 " + T("POST-MERGE RESULT: PASS") + "、" + T("driver rc=0") + "。")
A("")
A("## 2b. 这一笔第一个提交合并之前的整遍（" + T(C1) + " 的干净检出上）")
A("")
A("驱动是作者写的 " + T("patches/pre-merge-80.sh") + "（游离检出 /tmp/bot-wt/r46pm80，跑之前 " + T("git status --porcelain") + " 为空；输出写 /tmp/r45-run/premerge80/）。全量 pytest 起跑 " + PYT2 + "，收 " + END2 + "。第一个提交相对 " + T(MC) + " 改了 " + str(NALL2) + " 个文件；" + T("scripts/") + "、" + T("app/") + " 里只多了一条测试（" + T(TEST) + "）；不在证据目录、六个文档和这一条测试里的改动数 0——入库的验收清单不用重跑的依据（清单上一次整遍跑是 PR #77 合并之后，见 m35）。")
A("")
A("| 步骤 | 读数 | 原件 |")
A("|---|---|---|")
A("| 全量 | " + T(PYS2) + "；退出码 0——带着 K-086 那条守卫的 " + str(NTEST) + " 条第一次整遍全过 | " + T("premerge/pytest.txt") + " |")
A("| model_check | " + T(MCS2) + "；退出码 0 | " + T("premerge/model-check.txt") + " |")
A("| 四个文档守卫 | " + T(GS2) + "；退出码 0 | " + T("premerge/doc-guards.txt") + " |")
A("| m37 入库的 " + T("verify-r43.sh") + " | PASS（六个文档重放后和提交里的逐字节相同、m37 重出一样、守卫 5 passed、" + T("k086-regen.sh") + " PASS） | " + T("premerge/verify.txt") + " |")
A("| 清单 | " + str(len(SUM2)) + " 个目录 " + T("sha256sum -c") + " 都是 rc=0 | " + T("premerge/sums.txt") + " |")
A("| 汇总 | 11 行，末两行 " + T("PRE-MERGE RESULT: PASS") + "、" + T("driver rc=0") + " | " + T("premerge/driver.out") + " |")
A("")
A("## 3. K-086 落成文档守卫（先红后绿）")
A("")
A("**规矩。** 每个证据页 " + T("patches/") + " 里名字是 " + T("mk*.py") + "、" + T("ext-test*.py") + "、" + T("verify-*.sh") + "、" + T("bwrap-verify*.sh") + " 的脚本写到的每一个 /tmp 顶层目录，README 的「复现」一节都要写到（没有「复现」一节的页查整个 README）；mktemp 的模板不算。别的脚本（" + T("build-*.sh") + "、" + T("accept-run.sh") + "）第一版不查——只读审查指出「复现」一节其实叫人重跑这类脚本（review46-1 的 B1），第二个提交把范围放宽，见 3b 节。")
A("")
A("**红。** 写成之后第一遍跑在 " + T(MC) + " 的树上：1 failed、4 passed，报出 " + str(N0) + " 页（" + T("tdd/red-first-version.out") + "）。其中整页误报的只有 m31，m26、m27、m28、m29、m30 另多报了 11 处（共 15 处；只读审查 review46-1 的 B3 更正，记 H-289）：第一版把代码块里以井号开头的注释行当成标题，「复现」一节在第一条注释处就断了（H-286）；改准之后把最终的测试原样放到 " + T(MC) + " 的干净检出里跑（" + T("tdd/red-on-f86ad56a.out") + "）：还是 1 failed、4 passed，报出表里没有的 " + str(len(FIX)) + " 页——" + "、".join(T(x) for x in FIX) + "；连同补不了的 " + str(NKG) + " 页，一共 " + str(NALL) + " 页、" + str(NDALL) + " 处（这个数是脚本用同一个查法去查 " + T(MC) + " 里的页数出来的）。")
A("")
A("**补。** 能补的 " + str(NFIX) + " 页、" + str(NFIXD) + " 处当场补齐：" + "、".join(T(x) for x in FIX[1:]) + " 五页的 README 是各自的 mk 脚本生成的，改原件（" + T("patches/patch-mk-old.py") + "，改之前先断言原件和树里入库的那一份逐字节相同）再带 --write 重出，每页只动 README、mk 脚本和 SHA256SUMS 三个文件；" + T("m20") + " 的 README 不是脚本生成的，手补一句。五页重出之后只比对还是「这一页和重出来的一样」，六个清单 " + T("sha256sum -c") + " 都是 rc=0，清单重出的方法先在没动过的 m31 上验过（" + T("patches/k086-regen.sh") + "，" + T("tdd/regen.out") + "；它自己的第一遍 FAIL——目录名抄错、把「检出是干净的」当成了前提——记 H-288，" + T("tdd/regen-first-run.out") + "）。")
A("")
A("**补不了的六页**记在测试的 " + T("KNOWN_GAPS") + " 里（" + str(NKG) + " 页、" + str(NKD1) + " 处——第一版的口径，第二版是 " + str(NKD) + " 处，见 3b 节；表和树里实际缺的逐项一样才过，修好一页就删一行，新页不在这张表里）。它们是规矩之前写的，README 是 mk 脚本生成的，而重出要读的原件已经清掉——" + T("patches/old-gen-probe.sh") + " 在干净检出里逐个只比对跑过（" + T("tdd/old-gen-probe.out") + "），10 个生成脚本都是 rc=1：")
A("")
PG = ["m23", "m24", "m24", "m25", "m25", "m26", "m26", "m27", "m27", "m28"]      # old-gen-probe.sh 的循环顺序：表里的脚本名带上页目录（两份 mk25.py）
A("| 脚本 | 停在 |")
A("|---|---|")
for i, l in enumerate(RP[:10]):
    A("| " + T(PG[i] + "/" + l.split(" rc=")[0]) + " | " + l.split("| ", 1)[1].replace("|", "\\|") + " |")
A("")
A("**绿。** " + T("5 passed") + "（" + T("tdd/green.out") + "）。两个变异（" + T("patches/k086-mutate.py") + "；" + T("tdd/mutate.out") + "）：删掉表里 m28 那一行 → 红，报的是 m28；把 m34 的 README 换回改之前的 → 红，报的是 m34；还原之后绿。")
A("")
A("**全量。** 带着这条守卫的第一遍全量（施工的检出里，六个文档还没跟上）：" + T(PAS) + "，挂的是核对 ACCEPTANCE 里 pytest 那一行的守卫——收集到的条数从 478 变成 " + str(NTEST) + "。四个文档守卫的读数不在这一页里，在提交说明里（入库脚本跑的）。")
A("")
A("## 3b. 只读审查之后的加固（review46-1 的 B1、B2、B3、B9；第二个提交）")
A("")
A("整段只读审查的结论在 " + T("reviews/review46-1.md") + "（134 行，sha256 前 16 位 " + T(RS) + "；任务书 " + T("reviews/review46-1-prompt.md") + "）：通过，阻塞 0 条、不阻塞 9 条。和这一页有关的四条，处置如下；其余几条改在六个文档里（work/LOG.md 第 45 轮「处置」一段）。")
A("")
A("**B1 范围放宽。** 第一版只认四类名字，" + T("accept-run.sh") + "、" + T("rerun-*.sh") + " 这些 README 的「复现」其实叫人重跑的脚本没人管，更新说明里「不会再卡在没写的目录上」说满了。第二个提交把范围放宽成：「复现」一节的命令行点到的脚本（放在这一页的 " + T("patches/") + " 或 " + T("scripts/") + " 下）也查；写没写到按名字的前后界算；注释行里提到的、通配的、mktemp 模板不算读（" + T("patches/patch-test2.py") + "、" + T("patches/patch-test2b.py") + "、" + T("patches/patch-test2c.py") + "）。只认四类名字的时候要查 " + str(len(NPAGES1)) + " 页（m20、m23 到 m37），现在 " + str(NPAGES) + " 页（第二个提交放宽之后是 33 页，复查补上只写文件名点到的脚本之后 34 页）。把第二版的测试原样放到第一个提交的树上跑（" + T("tdd/scope2-red-on-ba8a23b7.out") + "）：2 failed、3 passed（红在「最新的两页」和「表外的页」那两条；表和树一致那一条是绿的，因为表里已经加上了新缺的目录），" + str(len(W1)) + " 页、" + str(NDW1) + " 处——表里的六页各多出新缺的目录（" + "、".join(T(k) + " " + str(NADD[k]) + " 处" for k in ["m23", "m24", "m25", "m26", "m27", "m28"]) + "），另有四页是表里没有的：" + "、".join(T(x[:3]) + " " + str(len(W1[x])) + " 处" for x in WNEW) + "。")
A("")
A("四页当场补齐：" + T("m7-verdict") + "、" + T("m8") + "、" + T("m22") + " 的 README 是手写的，各补一句（" + T("patches/patch-readmes2.py") + "；" + T("m8") + " 的 " + T("scripts/eval-049.sh") + " 读 /tmp 下的 bot-demo-049、dsbot-trial-049 两个目录，还借 bot-demo-047 的运行时；" + T("m22") + " 的 " + T("patches/rerun2.sh") + " 写死 bot-demo-047；" + T("m7-verdict") + " 的 " + T("scripts/negmatrix.sh") + " 自己建 negmatrix-nope 这个目录（/tmp 下）、每次先 rm -rf 它）；" + T("m35") + " 的 README 是 " + T("mk35.py") + " 生成的，脚本补一句、重出（" + T("tdd/m35-regen.out") + "：" + T(M35[0]) + "）。表里六页每一行加上新缺的目录（现在 " + str(NKG) + " 页、" + str(NKD) + " 处）。补完 " + T(GS2N) + "（" + T("tdd/scope2-green.out") + "）。")
A("")
A("**B2 这一页自己漏写的三个目录。** " + T("patches/k086-regen.sh") + " 带着 m29、m30、m32 的生成脚本重出，那三份还要读 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run，「复现」一节原来没写（审查者用 bwrap 把目录挡成空的实测，三个各停在一处）。已补在「复现」一节和两份脚本的头注释里。守卫拦不住这一种（脚本调到的别的脚本读什么不追），所以写在「没做的」里。")
A("")
A("**B3 更正。** 第 3 节「红」那一段原来写「其中 4 页是误报」，不对：整页误报的只有 m31，另五页是多报了几处，m33 没有多报（审查者用 " + T("reviews/first_version_probe.py") + " 把第一版的查法复原、逐页数出来的：13 页 73 处 = 58 + 15）。已改，记 H-289。")
A("")
A("**B9 第 3 条 四份生成脚本的退出码。** " + "、".join(T(x + "/patches/mk" + x[1:] + ".py") for x in EX) + " 只比对而不一致的时候原来打印「这一页写了」、退出码 0——单独照 README 跑、只看退出码的人会被骗（入库的核对脚本认的是「这一页和重出来的一样」那一句，拦得住）。改成和 " + T("mk29.py") + " 一样：不带 --write 而不一致就打印「和重出来的不一样」、" + T("sys.exit(1)") + "（" + T("patches/patch-mk-exit.py") + "、" + T("patches/patch-mk-exit-b.py") + "；/tmp 下重出用的原件一起改）。实证：给每页的 README 临时加一行再只比对——改之前四份都是 rc=0（" + T("tdd/exit-before.out") + "），改之后四份都是 rc=1，还原之后都是 rc=0（" + T("tdd/exit-after.out") + "）。四页的 README 没变，只换了脚本和清单；" + T("patches/k086-regen.sh") + " 还是 PASS。")
A("")
A("## 3c. 复查（review46-2）的处置（第三个提交）")
A("")
A("第二个提交请同一位审查者复查，结论在 " + T("reviews/review46-2.md") + "（86 行，sha256 前 16 位 " + T(RS2) + "；任务书 " + T("reviews/review46-2-prompt.md") + "）：通过；阻塞 0 条、不阻塞 10 条。九条的处置属实八条，B1、B8、B9 第 2 条部分属实。十条都在第三个提交处置；和这一页有关的是：")
A("")
A("- **C2 这一页第 1 节的算式。** 原来是「40 = m36 32 + m35 0 + 6」，加起来不对：" + T("patches/mk37.py") + " 里留了一行死代码把算好的 m35 改动数盖成 0（H-296）。删掉，重出；文档脚本里加了一条断言。")
A("- **C7 守卫只认带目录前缀的写法。** 只写文件名点到的脚本不在范围。第三个提交补上（" + T("BARE") + " 正则，文件要在这一页的 " + T("patches/") + " 或 " + T("scripts/") + " 下）：要查的页 " + str(NPAGES) + " 页，表没变。第三版的测试放到第二个提交的树上跑是 " + T(S3R) + "——红在这一页自己的 " + T("docs-r45b.py") + "，它生成的幻觉日志那一行写着那个目录的全名；改掉那一行文字之后 " + T(S3G) + "（" + T("tdd/scope3-red-on-0a080610.out") + "、" + T("tdd/scope3-green.out") + "）。" + T("docs-r45b.py") + " 因此改了四处文字——为守卫改的这一处，跟着 34 页和更新说明的说法改的三处（第三次复查 review46-3 的 N4）——六个文档重放了一遍。")
A("- **C3、C8、C9 测试的说明和这一页里的三处。** 测试的说明里留着占位没填；3b 节「四份生成脚本的退出码」那一句把文件名拼错；3b 节开头写「三条」，实为四条。都改了（H-297）。")
A("- **C1、C4、C5、C6、C10 改在六个文档、阶段报告和交接里**（" + T("work/LOG.md") + " 第 45 轮「复查」一段）。")
A("- **顺带看到的**：" + T("work/tickets/receipts/T28b.md") + " 里一段没合并干净的冲突块（第 27 到 43 行：HEAD 一侧 14 行、feat/T28b 一侧是空的；2026-11 的回执）——保留 HEAD 一侧，删三行标记（复查只看到末尾的两行，其实上面还有一行）。")
A("")
A("## 4. 没做的")
A("")
A("- 没有把 m23 到 m28 六页的 README 补齐（原件清掉了，见上；第一版口径 47 处，第二版 53 处）；它们的文件和清单不受影响。")
A("- 守卫不追传递依赖（脚本调到的别的脚本读什么），也看不见拼出来的路径：" + T("post-merge-*.sh") + " 调的 " + T("accept-run.sh") + " 写死的 bot-demo-047、这一页 " + T("patches/k086-regen.sh") + " 带的那三份生成脚本读的三个目录，靠各页 README 自己写一句。")
A("- 这一条守卫只查「写没写到」，不查脚本是不是真的有回退——回退是 m35、m36 两页各自的 " + T("ext-test.py") + " 核的。")
A("- 第二个提交合并之前的整遍读数不进这一页（它在这个提交之后才跑；并进合并之后的那一次文档更新）；这一页里只有第一个提交的那一份（第 2b 节）。")
A("")
A("## 5. 文件表（" + str(len(SRC)) + " 个文件，另有本页和 SHA256SUMS）")
A("")
DESC = {"merge.txt": "合并记录（脚本用 git 和 gh 的记录生成）", "pr-merge.json": "gh pr view 的记录", "pr-merge.txt": "gh pr merge 的退出码那一行",
        "driver.out": "回测驱动的输出（10 行）", "pytest.txt": "全量 pytest 的输出", "model-check.txt": "model_check 的输出", "doc-guards.txt": "三个文档守卫的输出",
        "verify.txt": "m36 的核对脚本那一步的输出", "verify/verify.out": "m36 的核对脚本自己的输出", "sums.txt": "13 个目录的清单校验",
        "patches/post-merge-79.sh": "回测的驱动", "tdd/red-first-version.out": "守卫第一版的第一遍（带误报）", "tdd/red-on-f86ad56a.out": "最终的守卫在没改的 f86ad56a 树上的红",
        "tdd/green.out": "绿", "tdd/mutate.out": "两个变异和还原", "tdd/mut-1-no-m28-row.out": "变异一的 pytest 输出", "tdd/mut-2-m34-readme-reverted.out": "变异二的 pytest 输出",
        "tdd/mut-0-restored.out": "还原之后的 pytest 输出", "tdd/old-gen-probe.out": "规矩之前写的页的生成脚本只比对跑的结果", "tdd/regen-first-run.out": "k086-regen.sh 第一遍（FAIL，脚本自己的两处错）",
        "tdd/regen.out": "五个重出的页、六个清单、m31 的方法核对", "pytest-first.out": "带着这条守卫的第一遍全量（1 failed：ACCEPTANCE 的 pytest 行还没跟上）",
        "mk37.py": "入库和写这一页", "docs-r45a.py": "这一笔的文档脚本", "build-53.sh": "这一笔的入库脚本", "verify-r43.sh": "这一笔的核对脚本", "msg-r45a.txt": "这一笔的提交说明",
        "patch-mk-old.py": "给 m29、m30、m32、m33、m34 五页的生成脚本的原件打补丁", "old-gen-probe.sh": "规矩之前写的页的生成脚本逐个只比对跑", "k086-mutate.py": "守卫的两个变异",
        "k086-regen.sh": "五个重出的页只比对、六个清单校验、m31 的清单方法核对", "pre-merge-80.sh": "合并之前整遍的驱动",
        "premerge/driver.out": "合并之前整遍的驱动输出（11 行）", "premerge/pytest.txt": "全量 pytest 的输出（483 条）", "premerge/model-check.txt": "model_check 的输出",
        "premerge/doc-guards.txt": "四个文档守卫的输出", "premerge/verify.txt": "m37 的核对脚本那一步的输出", "premerge/sums.txt": "15 个目录的清单校验",
         "patch-test2.py": "守卫放宽范围（第一份补丁）", "patch-test2b.py": "造假页那几步改对", "patch-test2c.py": "注释行、通配不算读；表里六页补上新缺的目录",
         "patch-readmes2.py": "m7-verdict、m8、m22 的 README 和 m35 的 mk35.py 各补一句", "patch-mk-exit.py": "mk30、mk32 的收尾改成不一致就退出码 1", "patch-mk-exit-b.py": "mk33、mk34 的收尾（同上）",
         "tdd/scope2-red-on-ba8a23b7.out": "第二版的守卫在第一个提交的树上跑（红）", "tdd/scope2-green.out": "第二版补完之后的绿", "tdd/m35-regen.out": "m35 重出之后只比对",
         "tdd/exit-before.out": "四份生成脚本改之前：README 多一行，退出码还是 0", "tdd/exit-after.out": "四份生成脚本改之后：退出码 1，还原之后 0",
         "reviews/review46-1.md": "整段只读审查的结论（审查者写的；原件在 /tmp/r45-review，这里留一份）", "reviews/review46-1-prompt.md": "审查任务书", "reviews/first_version_probe.py": "审查者复原第一版查法的脚本（B3 的证据）",
         "patch-mk37d.py": "给 mk37.py 加 3b 节和第二个提交的事实", "patch-mk37e.py": "给 mk37.py 加第二个提交的脚本和「复现」", "patch-manager.py": "经理的两份文件改准之后放进树",
         "docs-r45b.py": "第二个提交的文档脚本（第三个提交改了一处文字）", "build-54.sh": "第二个提交的入库脚本", "verify-r44.sh": "第二个提交的核对脚本（六个文档退回 ba8a23b7 重放）", "msg-r45b.txt": "第二个提交的提交说明",
         "patch-test3.py": "守卫第三次改（占位填上、裸名字点到的脚本也算）", "patch-mk37f.py": "给 mk37.py 删死代码、加 3c 节", "docs-r45c.py": "第三个提交的文档脚本",
         "build-55.sh": "第三个提交的入库脚本", "verify-r45.sh": "第三个提交的核对脚本（依次重放 r45b、r45c）", "msg-r45c.txt": "第三个提交的提交说明",
         "tdd/scope3-red-on-0a080610.out": "第三版的守卫在第二个提交的树上跑（红在 m37）", "tdd/scope3-green.out": "第三版补完之后的绿",
         "reviews/review46-2.md": "复查的结论（审查者写的；原件在 /tmp/r45-review，这里留一份）", "reviews/review46-2-prompt.md": "复查任务书"}
A("| 文件 | 是什么 |")
A("|---|---|")
for rel, src in SRC:
    A("| " + T(rel) + " | " + DESC[rel if rel in DESC else rel.split("/")[-1]] + " |")
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里（要 /tmp/r44-run 在——PR #79 回测的原件和驱动都在它下面，没有回退；这一笔自己的脚本、说明和先红后绿的输出的原件在 /tmp/r45-run 里：在就和树里入库的那一份逐字节比，不在就只用树里的。" + T("patches/k086-regen.sh") + " 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在——五个重出的页的原件在那下面；它们带着自己那一页的生成脚本，还要读 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run（只读审查 review46-1 的 B2）；审查结论的原件在 /tmp/r45-review）：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_readme_sources_test.py      # K-086 的守卫：5 passed")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r43.sh . /tmp/m37-verify   # 六个文档退回 f86ad56a，重放 docs-r45a.py（先严跑再干跑），要和提交里的逐字节相同；m37 重出一样；守卫和 k086-regen.sh")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/k086-regen.sh .   # 五个重出的页只比对、六个清单、m31 的方法（几秒钟到一分钟）")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/old-gen-probe.sh .   # 规矩之前写的页的生成脚本逐个只比对跑（都是 rc=1；约半分钟）")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/post-merge-79.sh f86ad56a   # 第 2 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r45pm79、写 /tmp/r44-run/postmerge79/——会把这一遍的原件盖掉，要留就先拷走）")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/pre-merge-80.sh ba8a23b7   # 第 2b 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r46pm80、写 /tmp/r45-run/premerge80/——会把这一遍的原件盖掉，要留就先拷走）")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r44.sh . /tmp/m37-verify   # 第二个提交的核对：六个文档退回 ba8a23b7，重放 docs-r45b.py（先严跑再干跑），要和提交里的逐字节相同；m37 重出一样；守卫 5 passed、k086-regen.sh、全部清单、阶段报告和交接在")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r45.sh . /tmp/m37-verify   # 第三个提交的核对：六个文档退回 ba8a23b7，依次重放 docs-r45b.py、docs-r45c.py，要和提交里的逐字节相同；m37 重出一样；守卫、k086-regen.sh、全部清单、阶段报告、交接、T28b 的回执")
A(FENCE)
A("")
A("m37 里的文件重出：" + T("python3 work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/mk37.py .") + "（不带 --write 只比对）。")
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
NF = sum(len(f) for _, _, f in os.walk(D))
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
    print("m37 的 README 还没有"); sys.exit(1)
