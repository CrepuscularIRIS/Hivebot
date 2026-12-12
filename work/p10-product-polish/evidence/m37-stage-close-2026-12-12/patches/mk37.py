#!/usr/bin/env python3
"""m37（第 45 轮，PR #80 的第一笔）：PR #79 的合并记录和合并之后的回测（全量、model_check、三个文档守卫、入库的核对脚本、m1 到 m36 的清单），都在合并提交的干净检出上跑；
K-086 落成文档守卫（scripts/tests/evidence_readme_sources_test.py）的先红后绿：红的两份输出、绿、两个变异、规矩之前写的页重不重得出、五个重出的页和六个清单的核对。
PR #79 合并之后不再另开「只记上一次合并」的 PR，它的合并记录和回测并进阶段收尾这一笔（证据就是这一页）。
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
                                        "k086-mutate.py", "k086-regen.sh")}
# 先红后绿的输出、四个文档守卫和第一遍全量的输出也是这一笔自己的东西：原件在 /tmp/r45-run，同样有回退。
OWN.update({"tdd/red-first-version.out": W + "tdd-k086-red.out", "tdd/red-on-f86ad56a.out": W + "tdd/k086-red-on-f86ad56a.out", "tdd/green.out": W + "tdd/k086-green.out",
             "tdd/mutate.out": W + "tdd/k086-mutate.out", "tdd/mut-1-no-m28-row.out": W + "tdd/mut-1-no-m28-row.out", "tdd/mut-2-m34-readme-reverted.out": W + "tdd/mut-2-m34-readme-reverted.out",
             "tdd/mut-0-restored.out": W + "tdd/mut-0-restored.out", "tdd/old-gen-probe.out": W + "old-gen-probe.out", "tdd/regen-first-run.out": W + "tdd/regen-first-run.out",
             "tdd/regen.out": W + "tdd/regen.out", "pytest-first.out": W + "pytest-a.txt"})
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
N0 = len(set(re.findall(r"'(m\d\d)-[a-z0-9-]+-2026-12-\d\d':", [l for l in R0 if l.startswith("E  ")][0])))      # 第一版报出的页数（误报的 4 页也在内）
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
assert NKD == 47, NKD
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
assert (NALL, NDALL, NFIX, NFIXD, NKD) == (12, 58, 6, 11, 47), (NALL, NDALL, NFIX, NFIXD, NKD)
assert sorted(k[:3] for k in FIXED) == FIX, (FIXED, FIX)
RR = own_rd("tdd/regen.out").rstrip(NL).split(NL); assert RR[-1] == "REGEN RESULT: PASS" and sum(1 for l in RR if "只比对：这一页和重出来的一样" in l) == 5 and sum(1 for l in RR if "清单校验：rc=0" in l) == 6, RR[-1]
PA = own_rd("pytest-first.out").rstrip(NL).split(NL); PAS = [l for l in PA if re.match(r"^\d+ (failed|passed)", l)][-1]
assert PAS == "1 failed, 482 passed, 11 subtests passed in 217.75s (0:03:37)" and "test_the_pytest_line_in_acceptance_matches_what_is_collected" in NL.join(PA), PAS
NTEST = 482 + 1
SRC = [("merge.txt", None), ("pr-merge.json", Q + "pr-merge-79.json"), ("pr-merge.txt", Q + "pr-merge-79.txt"), ("driver.out", Q + "postmerge79.out"),
       ("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"), ("verify.txt", P + "verify.txt"),
       ("verify/verify.out", P + "verify/verify.out"), ("sums.txt", P + "sums.txt"), ("patches/post-merge-79.sh", Q + "post-merge-79.sh"),
       ("tdd/red-first-version.out", W + "tdd-k086-red.out"), ("tdd/red-on-f86ad56a.out", W + "tdd/k086-red-on-f86ad56a.out"), ("tdd/green.out", W + "tdd/k086-green.out"),
       ("tdd/mutate.out", W + "tdd/k086-mutate.out"), ("tdd/mut-1-no-m28-row.out", W + "tdd/mut-1-no-m28-row.out"), ("tdd/mut-2-m34-readme-reverted.out", W + "tdd/mut-2-m34-readme-reverted.out"),
       ("tdd/mut-0-restored.out", W + "tdd/mut-0-restored.out"), ("tdd/old-gen-probe.out", W + "old-gen-probe.out"), ("tdd/regen-first-run.out", W + "tdd/regen-first-run.out"),
       ("tdd/regen.out", W + "tdd/regen.out"), ("pytest-first.out", W + "pytest-a.txt")] + [(k, None) for k in sorted(OWN) if k.startswith("patches/")]
SRC = [(rel, None if (src is not None and src.startswith(W)) else src) for rel, src in SRC]      # /tmp/r45-run 下来的都走 own() 的回退
for rel in OWN: own(rel)

# ---------------- README
A("# m37 · 第 45 轮：PR #79 的合并记录和合并后的回测；K-086 落成文档守卫（PR #80 的第一笔）")
A("")
A("基座 DS-Bot 0.4.7（这一笔没动产品代码、安装器、教程和插件，回测测的是主线合并之后的样子）。这一页记两样。一是 PR #79（第 44 轮第一笔，证据 m36）的合并和合并之后的回测——PR #79 合并之后没有再另开「只记上一次合并」的 PR（那样一轮套一轮），并进阶段收尾这一笔记。二是 K-086 落成文档守卫：" + T(TEST) + " 的先红后绿，连同补齐的六个旧页。读数都是 " + T("patches/mk37.py") + " 从输出文件和 git 里读的。阶段收尾的其余部分（只读审查整段分支、阶段报告、work/HANDOFF.md）在 PR #80 后面的提交里，这一页到时重出。")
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
A("| m1 到 m36 的清单 | " + str(len(SUMS)) + " 个目录 " + T("sha256sum -c") + " 都是 rc=0 | " + T("sums.txt") + " |")
A("| 改动范围 | " + T("scripts/") + "、" + T("app/") + " 相对 " + T(PM) + " 的改动 " + T("[]") + "；不在证据目录和六个文档里的改动数 0 | " + T("driver.out") + " |")
A("")
A("入库的验收清单没有重跑，理由同 m36 第 3 节：相对 " + T(PM) + " 的全部改动只有 m35、m36 和六个文档，清单的第 2 到 12 步、它调的脚本和演示脚本都不读它们；第 1 步的全量 pytest 读文档和清单，那一步就是上面跑过的全量。整份驱动输出（10 行）在 " + T("driver.out") + "，末两行 " + T("POST-MERGE RESULT: PASS") + "、" + T("driver rc=0") + "。")
A("")
A("## 3. K-086 落成文档守卫（先红后绿）")
A("")
A("**规矩。** 每个证据页 " + T("patches/") + " 里名字是 " + T("mk*.py") + "、" + T("ext-test*.py") + "、" + T("verify-*.sh") + "、" + T("bwrap-verify*.sh") + " 的脚本写到的每一个 /tmp 顶层目录，README 的「复现」一节都要写到（没有「复现」一节的页查整个 README）；mktemp 的模板不算。别的脚本（" + T("build-*.sh") + "、" + T("accept-run.sh") + "）不在内，README 不叫人重跑它们。")
A("")
A("**红。** 写成之后第一遍跑在 " + T(MC) + " 的树上：1 failed、4 passed，报出 " + str(N0) + " 页（" + T("tdd/red-first-version.out") + "）。其中 4 页是误报：第一版把代码块里以井号开头的注释行当成标题，「复现」一节在第一条注释处就断了（H-286）；改准之后把最终的测试原样放到 " + T(MC) + " 的干净检出里跑（" + T("tdd/red-on-f86ad56a.out") + "）：还是 1 failed、4 passed，报出表里没有的 " + str(len(FIX)) + " 页——" + "、".join(T(x) for x in FIX) + "；连同补不了的 " + str(NKG) + " 页，一共 " + str(NALL) + " 页、" + str(NDALL) + " 处（这个数是脚本用同一个查法去查 " + T(MC) + " 里的页数出来的）。")
A("")
A("**补。** 能补的 " + str(NFIX) + " 页、" + str(NFIXD) + " 处当场补齐：" + "、".join(T(x) for x in FIX[1:]) + " 五页的 README 是各自的 mk 脚本生成的，改原件（" + T("patches/patch-mk-old.py") + "，改之前先断言原件和树里入库的那一份逐字节相同）再带 --write 重出，每页只动 README、mk 脚本和 SHA256SUMS 三个文件；" + T("m20") + " 的 README 不是脚本生成的，手补一句。五页重出之后只比对还是「这一页和重出来的一样」，六个清单 " + T("sha256sum -c") + " 都是 rc=0，清单重出的方法先在没动过的 m31 上验过（" + T("patches/k086-regen.sh") + "，" + T("tdd/regen.out") + "；它自己的第一遍 FAIL——目录名抄错、把「检出是干净的」当成了前提——记 H-288，" + T("tdd/regen-first-run.out") + "）。")
A("")
A("**补不了的六页**记在测试的 " + T("KNOWN_GAPS") + " 里（" + str(NKG) + " 页、" + str(NKD) + " 处；表和树里实际缺的逐项一样才过，修好一页就删一行，新页不在这张表里）。它们是规矩之前写的，README 是 mk 脚本生成的，而重出要读的原件已经清掉——" + T("patches/old-gen-probe.sh") + " 在干净检出里逐个只比对跑过（" + T("tdd/old-gen-probe.out") + "），10 个生成脚本都是 rc=1：")
A("")
A("| 脚本 | 停在 |")
A("|---|---|")
for l in RP[:10]:
    A("| " + T(l.split(" rc=")[0]) + " | " + l.split("| ", 1)[1].replace("|", "\\|") + " |")
A("")
A("**绿。** " + T("5 passed") + "（" + T("tdd/green.out") + "）。两个变异（" + T("patches/k086-mutate.py") + "；" + T("tdd/mutate.out") + "）：删掉表里 m28 那一行 → 红，报的是 m28；把 m34 的 README 换回改之前的 → 红，报的是 m34；还原之后绿。")
A("")
A("**全量。** 带着这条守卫的第一遍全量（施工的检出里，六个文档还没跟上）：" + T(PAS) + "，挂的是核对 ACCEPTANCE 里 pytest 那一行的守卫——收集到的条数从 478 变成 " + str(NTEST) + "。四个文档守卫的读数不在这一页里，在提交说明里（入库脚本跑的）。")
A("")
A("## 4. 没做的")
A("")
A("- 没有把 m23 到 m28 六页的 README 补齐（原件清掉了，见上）；它们的文件和清单不受影响。")
A("- 这一条守卫只查「写没写到」，不查脚本是不是真的有回退——回退是 m35、m36 两页各自的 " + T("ext-test.py") + " 核的。")
A("- 全量 pytest 的整遍通过读数在提交之后才有（提交之前先核对那一段、合并后的回测），这一页里只有第一遍的那一份。")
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
        "k086-regen.sh": "五个重出的页只比对、六个清单校验、m31 的清单方法核对"}
A("| 文件 | 是什么 |")
A("|---|---|")
for rel, src in SRC:
    A("| " + T(rel) + " | " + DESC[rel if rel in DESC else rel.split("/")[-1]] + " |")
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里（要 /tmp/r44-run 在——PR #79 回测的原件和驱动都在它下面，没有回退；这一笔自己的脚本、说明和先红后绿的输出的原件在 /tmp/r45-run 里：在就和树里入库的那一份逐字节比，不在就只用树里的。" + T("patches/k086-regen.sh") + " 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在——五个重出的页的原件在那下面）：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_readme_sources_test.py      # K-086 的守卫：5 passed")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r43.sh . /tmp/m37-verify   # 六个文档退回 f86ad56a，重放 docs-r45a.py（先严跑再干跑），要和提交里的逐字节相同；m37 重出一样；守卫和 k086-regen.sh")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/k086-regen.sh .   # 五个重出的页只比对、六个清单、m31 的方法（几秒钟到一分钟）")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/old-gen-probe.sh .   # 规矩之前写的页的生成脚本逐个只比对跑（都是 rc=1；约半分钟）")
A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/post-merge-79.sh f86ad56a   # 第 2 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r45pm79、写 /tmp/r44-run/postmerge79/——会把这一遍的原件盖掉，要留就先拷走）")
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
