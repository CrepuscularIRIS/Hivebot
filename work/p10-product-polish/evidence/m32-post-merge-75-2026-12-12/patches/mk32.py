#!/usr/bin/env python3
"""m32（第 42 轮）的入库和这一页的 README：PR #75 的合并记录、合并后回测的输出、第 41 轮第二次复查的结论和任务书。
数都从输出文件和 git 里读。reviews/ 的每个文件记 sha256 前 16 位，重出 README 时核对（H-229 之后入库脚本都这样做）。
用法：mk32.py <检出> [--write]"""
import hashlib, io, json, os, re, shutil, subprocess, sys
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96)
FENCE = BT * 3
NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/"
D = ROOT + "/" + E
R = "/tmp/r39-run/"
P = "/tmp/r41-run/postmerge75/"
Q = "/tmp/r42-run/"
MC, SH, PM = "f00298eb", "df62f178", "51523a64"      # PR #75 的合并提交、PR 的头、它之前的主线（PR #74 的合并提交）
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def sha16(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def rd(p): return io.open(p, encoding="utf-8").read()
SRC = [("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("driver.out", P + "driver.out"), ("sums.txt", P + "sums.txt"), ("verify.stdout", P + "verify.stdout"),
       ("verify-r41.out", P + "verify/verify.out"), ("pr-merge.json", P + "pr-merge.json"),
       ("reviews/recheck41-2.md", R + "keep/recheck41-2.md"), ("reviews/recheck41-2-prompt.md", R + "keep/recheck41-2-prompt.md"),
       ("reviews/review-1.md", R + "keep/review42-1.md"), ("reviews/review42-1-prompt.md", R + "keep/review42-1-prompt.md"),
       ("patches/mk32.py", Q + "mk32.py"), ("patches/docs-r42a.py", Q + "docs-r42a.py"), ("patches/build-42.sh", Q + "build-42.sh"),
       ("patches/verify-r42.sh", Q + "verify-r42.sh"), ("patches/msg-r42a.txt", Q + "msg-r42a.txt"), ("patches/msg-r42a0.txt", Q + "msg-r42a0.txt"),
       ("patches/docs-r42b.py", Q + "docs-r42b.py"), ("patches/msg-r42b0.txt", Q + "msg-r42b0.txt"), ("patches/msg-r42b.txt", Q + "msg-r42b.txt"),
       ("patches/docs-r42c.py", Q + "docs-r42c.py"), ("patches/msg-r42c.txt", Q + "msg-r42c.txt")]
DESC = {"mk32.py": "入库和写这一页", "docs-r42a.py": "改文档的脚本", "build-42.sh": "入库脚本（只读审查结论放进去之前先查目标路径；五个文档先退回基线再重放——第二个提交时是四个，第四个提交的文档脚本开始也改幻觉日志；patches/ 和输出文件按运行目录里的现状重出、会覆盖；提交之前先在一个一次性的干净检出里跑一遍核对脚本，第五个提交起）",
        "verify-r42.sh": "核对文档脚本：从 d4dee199 按入库的顺序重放，五个文档要和提交里的逐字节相同", "msg-r42a.txt": "第二个提交的提交说明", "msg-r42a0.txt": "第一个提交（m31 的 build-41.sh 注释改正）的提交说明",
        "docs-r42b.py": "处置只读审查的文档脚本", "msg-r42b0.txt": "第三个提交（m31 的两处说法改正）的提交说明", "msg-r42b.txt": "第四个提交的提交说明",
        "docs-r42c.py": "第五个提交的文档脚本（更正入库的核对脚本）", "msg-r42c.txt": "第五个提交的提交说明"}
REV = {"recheck41-2.md": "第 41 轮第二次复查的结论（review-r41a，在 df62f178 上）", "recheck41-2-prompt.md": "它的任务书",
       "review-1.md": "这一页（PR #76 第二个提交，0f8bbc7d）的只读审查结论（review-r42a）", "review42-1-prompt.md": "它的任务书"}
REV_SHA = {"recheck41-2.md": "2baf011679e3f8e5", "recheck41-2-prompt.md": "d3a9b776eb577dd0", "review-1.md": "bca7df193a2d9de7", "review42-1-prompt.md": "5f13839aa347970b"}
REV_SRC = {"recheck41-2.md": R + "keep/recheck41-2.md", "recheck41-2-prompt.md": R + "keep/recheck41-2-prompt.md", "review-1.md": R + "keep/review42-1.md", "review42-1-prompt.md": R + "keep/review42-1-prompt.md"}
REV_MTIME = {"review-1.md": "08:36:24", "review42-1-prompt.md": "08:10:55"}      # 原件（/tmp/r42-review/ 下）的修改时间，作者拷贝之前 stat 读到的；拷贝的修改时间不是这个
def _dup_keys(src):
    import ast
    dups = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Dict):
            k = [x.value for x in node.keys if isinstance(x, ast.Constant)]
            dups += sorted(set(x for x in k if k.count(x) > 1))
    return sorted(set(dups))
_ME = io.open(__file__, encoding="utf-8").read()
assert not _dup_keys(_ME), ("这个脚本的字典字面量里有重复的键（后一个会盖住前一个）", _dup_keys(_ME))
# ---------------- 数（都从文件和 git 里读）
pt = rd(P + "pytest.txt")
FULL = [l for l in pt.split(NL) if " passed" in l][-1].strip()
assert FULL == "470 passed, 11 subtests passed in 218.90s (0:03:38)" and pt.rstrip(NL).endswith("pytest rc=0"), FULL
PSTART = pt.split(NL)[0]
assert PSTART.startswith("# 合并提交 " + MC) and "git status --porcelain 为空" in PSTART, PSTART
mc = rd(P + "model-check.txt")
assert "pass=15 fail=0" in mc and mc.rstrip(NL).endswith("model_check rc=0"), mc[-80:]
g = rd(P + "doc-guards.txt")
G = [l for l in g.split(NL) if " passed" in l][-1].strip()
assert G == "37 passed in 2.28s" and g.rstrip(NL).endswith("guards rc=0"), G
drv = rd(P + "driver.out")
assert "scripts/ app/ 相对 51523a64 的改动：[]" in drv and drv.rstrip(NL).endswith("rc=0"), drv[-120:]
assert "检出是否干净：[]" in drv, drv[-300:]
V = [l for l in rd(P + "verify/verify.out").rstrip(NL).split(NL)]
assert len(V) == 11 and all("rc=0；" in l for l in V[:8]) and V[10] == "检出还原干净", V
assert V[7].startswith("docs-r41d 再干跑：rc=0；干跑 4 个文件；已改 0、新加 0、已有 10") and V[9].startswith("mk31 重出：rc=0；这一页和重出来的一样（136 行，50 个文件）"), (V[7], V[9])
assert rd(P + "verify.stdout").rstrip(NL).endswith("VERIFY RESULT: PASS")
S = rd(P + "sums.txt").rstrip(NL).split(NL)
assert len(S) == 7 and all(l.endswith(" sha256sum -c rc=0") for l in S) and S[0].startswith("m1-clean-install") and S[-1].startswith("m31-post-merge-74"), S
PRJ = json.loads(rd(P + "pr-merge.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 75 and PRJ["mergedAt"] == "2026-12-12T12:53:10Z", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
assert git("rev-parse", "--short=8", MC) == MC and git("rev-parse", "--short=8", SH) == SH
PAR = git("rev-parse", MC + "^", MC + "^2").split(NL)
assert PAR[0].startswith(PM) and PAR[1].startswith(SH), PAR
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert TREE[0] == TREE[1], TREE
import datetime
CT = int(git("show", "-s", "--format=%ct", MC))
LOC = datetime.datetime.fromtimestamp(CT).strftime("%H:%M:%S")
assert LOC == "07:53:10", LOC          # 机器当地时间；gh 的 mergedAt 2026-12-12T12:53:10Z 也是 07:53:10
assert rd(R + "keep/recheck41-2.md").count(NL) == 41 and rd(R + "keep/recheck41-2.md").rstrip(NL).endswith("结论：不阻塞通过")
import re as _re
_ms = _re.search(r"(2026-12-12 \d\d:\d\d:\d\d)", PSTART)
assert _ms and _ms.group(1)[11:] == "07:54:52", PSTART            # 全量起跑的时刻（pytest.txt 头一行）
START = _ms.group(1)[11:]
_me = _re.search(r"(\d\d:\d\d:\d\d)$", [l for l in drv.split(NL) if l.startswith("检出是否干净")][0].strip())
assert _me and _me.group(1) == "07:58:35"
END = _me.group(1)                                                   # 驱动收尾的时刻（driver.out 末尾那一行）
NCOM = int(git("rev-list", "--count", PM + ".." + SH))
FIRST = git("rev-list", "--reverse", PM + ".." + SH).split(NL)[0][:8]
assert NCOM == 5 and FIRST == "9eb7fa4d", (NCOM, FIRST)
assert rd(R + "keep/review42-1.md").count(NL) == 155 and rd(R + "keep/review42-1.md").startswith("审查 PR #76")
REVIEW = rd(Q + "m32-review.txt").strip() if os.path.exists(Q + "m32-review.txt") else "还没有请。"
OWN = rd(Q + "m32-own-review.txt").strip() if os.path.exists(Q + "m32-own-review.txt") else "还没有请。"
LOGCMD = 'git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 6'   # 和下面 git(...) 实际传的参数一致
MERGE = NL.join([
    "PR #75（第 41 轮第一笔）的合并记录。mk32.py 生成。前几行的时刻是机器当地时间（EST，UTC-5）；git log 那一行带着提交自己的时区（合并提交是 +08:00，这一个提交的作者是 -05:00），换算过来才是机器当地时间。",
    "合并提交：" + git("rev-parse", MC) + "（提交时刻 07:53:10；gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，也是 07:53:10）",
    "父提交：" + PAR[0] + "（main，PR #74 的合并提交 " + PM + "）、" + PAR[1] + "（PR #75 的头 " + SH + "）",
    "树：" + TREE[0] + "（合并提交）、" + TREE[1] + "（" + SH + "）；相同",
    FENCE,
    "$ " + LOGCMD + " " + MC,          # 写出来的命令就是下面真跑的那一条
    git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "6", MC),
    FENCE,
    "gh pr view 75 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName：",
    FENCE,
    rd(P + "pr-merge.json").strip(),
    FENCE,
]) + NL
# ---------------- README
L = []
def A(s): L.append(s)
A("# m32 · PR #75 合并后的回测；第 41 轮第二次复查的结论和任务书")
A("")
A("这一页（第 42 轮第一笔）记三样：PR #75 的合并记录（" + T("patches/mk32.py") + " 用 git 和 gh 的输出生成）；合并之后的回测（作者在合并提交 " + T(MC) + " 的干净检出上跑的）；第 41 轮第二次复查（review-r41a，在 " + T(SH) + " 上做的）的结论和任务书。"
  "回测的数、起止时刻、提交数都从输出文件和 git 里读。" + T("reviews/") + " 的每个文件记了入库时的 sha256 前 16 位，重出这一页时核对；审查者原件的修改时间记在第 3、4 节（入库的是拷贝，修改时间不是原件的）。"
  "「合并前 MERGEABLE、CLEAN」是作者合并前在屏幕上看到的，没有留下输出文件。"
  "基座 DS-Bot 0.4.7（第三方开源）、界面主体、Chief、TEAM_TOOLS 是 DS-Bot 的；判据脚本、文档守卫、安装器、SuperAgent 插件、这一页是我们的。")
A("")
A("## 1. PR #75 合并")
A("")
A("1. **合并提交 " + T(MC) + "**（提交时刻 07:53:10，gh 记的 mergedAt 也是 07:53:10；父提交 " + T(PM) + "（PR #74 的合并提交）和 " + T(SH) + "（PR #75 的头）；树和 " + T(SH) + " 的相同，" + T(TREE[0][:12]) + "）。合并前核过：头是 " + T(SH) + "，MERGEABLE、CLEAN。")
A("2. **它并进来的是第 41 轮第一笔**（" + str(NCOM) + " 个提交，" + T(FIRST) + " 到 " + T(SH) + "）：PR #74 的合并记录和合并后的回测、第 40 轮验收清单留下的 20 张界面截图（m31）、m30 的一处用法行改正，以及两次审查的处置。只动文档和证据：相对 " + T(PM) + "，" + T("scripts/") + "、" + T("app/") + " 一个字节没动（" + T("driver.out") + " 第一行）。")
A("3. git 和 gh 的原样输出在 " + T("merge.txt") + "。")
A("")
A("## 2. 合并后回测（都在 " + T(MC) + " 的干净检出上；" + START + " 起跑，" + END + " 收）")
A("")
A("| 查什么 | 结果 | 文件 |")
A("|---|---|---|")
A("| 全量（" + T("python3 -m pytest -q scripts/tests") + "） | " + T(FULL) + "；退出码 0 | " + T("pytest.txt") + " |")
A("| model_check | pass=15 fail=0；退出码 0 | " + T("model-check.txt") + " |")
A("| 三个文档守卫 | " + T(G) + "；退出码 0 | " + T("doc-guards.txt") + " |")
A("| m31 入库的核对脚本 " + T("verify-r41.sh") + "（八个步骤：a、b、c、d 各先严跑再干跑，然后比五个文档、mk31 重出、还原） | PASS：" + T("五个文档和提交里的逐字节相同") + "、" + T(V[9].split("；", 1)[1]) + "、" + T("检出还原干净") + " | " + T("verify-r41.out") + "、" + T("verify.stdout") + " |")
A("| 七个证据目录的清单（m1、m26 到 m31） | " + T("sha256sum -c") + " 都是 rc=0 | " + T("sums.txt") + " |")
A("")
A("驱动的输出在 " + T("driver.out") + "（第一行是「" + T("scripts/ app/ 相对 51523a64 的改动：[]") + "」，末行是它的退出码）。" + PSTART.replace("# ", "**起跑时**：").replace("；", "；", 1) + "。")
A("")
A("**没有重跑的**：入库的验收清单、20 单元、演示。这一笔相对 " + T(PM) + " 只动文档和证据，" + T("scripts/") + "、" + T("app/") + " 没动；那一遍合并后的回测（PR #74）在 m31。")
A("")
A("## 3. 第 41 轮第二次复查（review-r41a，在 " + T(SH) + " 上）")
A("")
A("全文和任务书：" + T("reviews/recheck41-2.md") + "、" + T("reviews/recheck41-2-prompt.md") + "；结论 41 行，入库时的 sha256 前 16 位是 " + REV_SHA["recheck41-2.md"] + "、" + REV_SHA["recheck41-2-prompt.md"] + "。结论原件的修改时间作者没有记下（拷贝时没 stat）。")
A("")
A(REVIEW)
A("")
A("## 4. 这一笔（PR #76）自己的只读审查")
A("")
A(OWN)
A("")
A("全文和任务书：" + T("reviews/review-1.md") + "、" + T("reviews/review42-1-prompt.md") + "；结论 155 行，入库时的 sha256 前 16 位是 " + REV_SHA["review-1.md"] + "、" + REV_SHA["review42-1-prompt.md"] + "；原件的修改时间是 " + REV_MTIME["review-1.md"] + "、" + REV_MTIME["review42-1-prompt.md"] + "（2026-12-12，机器当地时间；原件在 /tmp/r42-review/ 下，收尾不删）。")
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
A("| " + "、".join(k for k, _ in SRC if not k.startswith(("patches/", "reviews/"))) + " | 合并后回测的输出和 gh 的输出：pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt 是 " + T("post-merge-full.sh") + "、验收脚本之外的两次核对留下的；verify-r41.out、verify.stdout 是 m31 的核对脚本在这个合并提交上的输出；pr-merge.json 是 gh pr view 75 的输出 |")
A("| merge.txt | 合并记录（mk32.py 用 git 和 pr-merge.json 生成） |")
A("| reviews/ | " + "；".join(k + "（" + v + "）" for k, v in REV.items()) + " |")
pat = sorted(k for k, _ in SRC if k.startswith("patches/"))
A("| patches/ | " + "；".join(k.split("/")[1] + "（" + DESC[k.split("/")[1]] + "）" for k in pat) + " |")
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的")
A("bash work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/verify-r42.sh . /tmp/m32-verify   # 这一轮的四个文档从 d4dee199 重放（要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在；输出目录可以沿用）")
A(FENCE)
A("")
text = NL.join(L) + NL
for rel, src in SRC:
    assert os.path.isfile(src), ("要入库的文件不在", rel, src)
for k in REV:
    assert T("reviews/" + k) in text, k
if WRITE:
    os.makedirs(D + "reviews", exist_ok=True)
    for rel, src in SRC:
        os.makedirs(os.path.dirname(D + rel), exist_ok=True)
        shutil.copyfile(src, D + rel)
    io.open(D + "merge.txt", "w", encoding="utf-8").write(MERGE)
for rel, src in SRC:
    if os.path.exists(D + rel):
        assert open(D + rel, "rb").read() == open(src, "rb").read(), ("入库之后被换掉了", rel)
if os.path.exists(D + "merge.txt"):
    assert rd(D + "merge.txt") == MERGE, "merge.txt 入库之后被换掉了"
for k, v in REV_SHA.items():
    assert sha16(REV_SRC[k]) == v, ("审查者原件的拷贝变了", k, sha16(REV_SRC[k]), v)
    got = sha16(D + "reviews/" + k)
    assert got == v, ("reviews/" + k + " 入库之后被换掉了：入库时是 " + v + "，现在是 " + got, k, v, got)
cur = rd(D + "README.md") if os.path.exists(D + "README.md") else None
n = sum(len(f) for _, _, f in os.walk(D))
if cur == text:
    print("这一页和重出来的一样（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")
else:
    print("这一页写了（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")
    if WRITE:
        io.open(D + "README.md", "w", encoding="utf-8").write(text)
