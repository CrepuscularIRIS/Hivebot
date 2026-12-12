#!/usr/bin/env python3
"""m31（第 41 轮）的入库和这一页的 README：PR #74 的合并记录、合并后回测的输出、第 40 轮验收清单留下的 20 张界面截图、第五个提交的复查结论和任务书。
数都从输出文件、图片文件和 git 里读。reviews/ 和 shots/ 的每个文件记 sha256 前 16 位，重出 README 时核对（H-229 之后入库脚本都这样做）。
用法：mk31.py <检出> [--write]"""
import hashlib, io, json, os, re, shutil, subprocess, sys
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96)
FENCE = BT * 3
NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/"
D = ROOT + "/" + E
R = "/tmp/r39-run/"
P = R + "postmerge74/"
Q = "/tmp/r41-run/"
MC, SH, PM = "51523a64", "23f98d44", "c9c39f0e"      # PR #74 的合并提交、PR 的头、它之前的主线（PR #73 的合并提交）
SH2 = "301be4ee"                                       # PR #75 第一笔（第二个提交之前的那个）
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def sha16(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def png_size(p):
    b = open(p, "rb").read(24)
    assert b[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]) and b[12:16] == b"IHDR", p
    return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
def rd(p): return io.open(p, encoding="utf-8").read()
def tail(p, n=1): return "".join(rd(p).rstrip(NL).splitlines(True)[-n:]).strip()
GROUP = [  # 目录：(清单的哪一步、出图的脚本、文件)
    ("clean-install", "第 11 步 11-clean-install-walk（干净安装实走）", "ac1-walk.sh（m1 的 scripts/）",
     ["01-first-screen.png", "02-first-screen-with-key.png", "03-chief-opening.png"]),
    ("demo", "第 12 步 12-demo（演示 1 遍）", "scripts/demo/demo-run.sh（new-bot、result 两张是主路径走查 main-path-walk.sh 截的，演示脚本拷过来）",
     ["chief-opening-1.png", "new-bot-1.png", "result-1.png", "after-uninstall-1.png"]),
    ("crash", "第 5 步 05-crash-recovery（崩溃恢复）", "m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh",
     ["01-working.png", "02-engine-stopped.png", "03-paused-delegation.png", "04-recovered.png"]),
    ("fi", "第 10 步 10-fault-injection（故障注入）", "scripts/fault-injection.sh",
     ["01-gateway-down.png", "02-gateway-back-retry.png", "03-wrong-key.png"]),
    ("foot", "第 7 步 07-ui-footprint（界面核对）", "m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh",
     ["01-agent-presets.png", "02-plugins.png", "03-bot-preset-dropdown.png"]),
    ("idle", "第 6 步 06-idle-look（空闲的时候）", "m2-idle-look-2026-12-08/scripts/idle-look-check.sh",
     ["02-worker-page.png", "03-chief-page.png", "04-idle-after.png"]),
]
DESCR = {
 "clean-install/01-first-screen.png": "装好第一次打开、还没有模型：左栏只有 Chief（还没有「SuperAgent 记账」）；Chief 说「Hi, I'm Chief. I don't have a model yet. How do you want to set one up?」，下面两个按钮「Sign in to DeepSeek」「Open settings to set up a custom model」；输入框提示「Pick a model and Chief can start.」",
 "clean-install/02-first-screen-with-key.png": "带着 key 启动后的第一屏：左栏多了「SuperAgent 记账」；Chief 说「Hi, I'm Chief. Pick a model for me first. You can change it later in my details.」，下面是「LiteLLM (local)」和模型「glm-5.3-flash」，按钮「Manage models」",
 "clean-install/03-chief-opening.png": "选好模型之后 Chief 的开场（5:10 AM）：「Hi! I'm Chief, your Chief of Staff — I'll run your Bot team: routing work, creating specialists when you need them, and keeping everything on track.」",
 "demo/chief-opening-1.png": "演示第一遍的开场：Chief 说「Hey! I'm Chief, your Chief of Staff. I'll run your Bot team — building specialists, handing out work, and keeping things on track.」",
 "demo/new-bot-1.png": "演示里新建的 Recorder-A：右边设置窗——工作目录是 Team workspace，Private 关着，「What this Bot does」写的是「记录验收结果」，能力 verified-work、blast-radius 都是 In catalog、Off；左栏 Recorder-A 显示「On it…」",
 "demo/result-1.png": "演示里拿到结果（群「You, Chief, Recorder-A」，5:12–5:13 AM）：Chief 派活，Recorder-A 建 classroom-A.txt 并回报路径（「1 file changed +1」），Chief 复核后说「任务完成 ✅ classroom-A.txt 已在团队工作区创建，我复核过内容，只有一行 HIVEBOT-A-OK」",
 "demo/after-uninstall-1.png": "卸载增强包之后：左栏没有「SuperAgent 记账」了；Chief 和群「You, Chief, Recorder-A」还在，Chief 的开场和群里的结果都还在",
 "crash/01-working.png": "引擎被停之前：TEAM_TOOLS 在干活（左栏「On it…」）；Chief 已经把「先 sleep 45 再建文件」的新活派给它（工单 #W2）",
 "crash/02-engine-stopped.png": "引擎被停之后的整屏提示：「The local engine stopped」「The local engine stopped unexpectedly while running. Try again; if it still fails, copy the details and report it.」，按钮 Try again、Copy details、Save log…、Details",
 "crash/03-paused-delegation.png": "点 Try again、引擎回来之后：没做完的派活停在一张卡片上等人决定——「#W2 Paused delegation from Chief to TEAM_TOOLS」「Paused for your decision」，按钮 Cancel、View chat、Continue；收件箱角标是 1",
 "crash/04-recovered.png": "点 Continue 之后（5:02 AM）：TEAM_TOOLS 回报「TEAM_TOOLS 完成了 #W2：sleep 45 跑完（exit 0），crash-1797069637.txt 已创建并校验内容为 done ✅。两个任务都收工✅」；Chief 的角标回到星号",
 "fi/01-gateway-down.png": "网关停了：发一句话之后出现「Retried (5/5) after 9s」和红点「Could not reach the model service.」，有 Retry 按钮和 Technical details",
 "fi/02-gateway-back-retry.png": "网关回来、点 Retry 之后：失败的那一轮下面写「Went on after the failed turn」，接着回了 PONG（5:08 AM）",
 "fi/03-wrong-key.png": "key 错：「LiteLLM (local) refused this request (400).」，正文是网关的原话「No connected db.」——看不出是 key 的问题；KNOWN-ISSUES 的 K-030 记着，健康检查 scripts/model-check.sh 会点明",
 "foot/01-agent-presets.png": "设置 → Agent presets：内置的 Standard（新任务默认）、PTC、Minimal、Creator 四种，Custom 一栏空",
 "foot/02-plugins.png": "设置 → Plugins（5 installed）：Installed plugins 里有 SuperAgent（「Hivebot's record-keeping plugin for your Bot tea…」），开关开着",
 "foot/03-bot-preset-dropdown.png": "设置 → Team → TEAM_TOOLS（File & shell worker）：Agent preset 下拉展开，选的是「DS Bot default (Standard)」；工作目录 Team workspace",
 "idle/02-worker-page.png": "TEAM_TOOLS 干活时：页里「Message from Chief」之后是「On it… 11s」，左栏 TEAM_TOOLS「On it…」",
 "idle/03-chief-page.png": "Chief 把「先 sleep 40 再写文件」的活派给空闲的 TEAM_TOOLS：「TEAM_TOOLS is idle and ready. Delegating now — it will run the sleep, then write the file.」",
 "idle/04-idle-after.png": "活干完之后：没有「On it…」了，Chief 的角标从星号变回绿点，左栏 TEAM_TOOLS 回到「Hi! I'm TEAM_TOOLS, ready to…」",
}
SHOT_SHA = {  # 入库时每个截图的 sha256 前 16 位
 "clean-install/01-first-screen.png": "6e8990f59b89266b", "clean-install/02-first-screen-with-key.png": "839c851762aa6435", "clean-install/03-chief-opening.png": "8f559fe0b5af6c94",
 "demo/after-uninstall-1.png": "7da5c1f49ef0315a", "demo/chief-opening-1.png": "c143c9c8f64f92de", "demo/new-bot-1.png": "e761528a988309e8", "demo/result-1.png": "1a8ed835833c3e71",
 "crash/01-working.png": "192ecad161c33aed", "crash/02-engine-stopped.png": "2f56a528c1fda2ac", "crash/03-paused-delegation.png": "07abdf9def411737", "crash/04-recovered.png": "22a0ceaf6c35e4a6",
 "fi/01-gateway-down.png": "78765a1bef04c69f", "fi/02-gateway-back-retry.png": "ab6efb2156cc2b32", "fi/03-wrong-key.png": "168592286a2921be",
 "foot/01-agent-presets.png": "67aade6246f05727", "foot/02-plugins.png": "56ebd1325b213f04", "foot/03-bot-preset-dropdown.png": "290d44fce392ac3c",
 "idle/02-worker-page.png": "e2acd5b7780908ef", "idle/03-chief-page.png": "8214bfbdd60c2190", "idle/04-idle-after.png": "c7ab61f77752592e",
}
assert sorted(DESCR) == sorted(SHOT_SHA) and len(DESCR) == 20, (len(DESCR), len(SHOT_SHA))
assert sorted("shots/" + g + "/" + n for g, _, _, ns in GROUP for n in ns) == sorted("shots/" + k for k in DESCR)
SHOTS = [("shots/" + k, R + "keep/shots40/" + k) for k in SHOT_SHA]
SRC = [("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("driver.out", P + "driver.out"),
       ("verify-m30-six-step.out", P + "verify/verify.out"), ("targeted.txt", R + "postmerge74-targeted.txt"),
       ("pr-merge.json", P + "pr.json"), ("accept-summary-9cb10cef.txt", R + "postmerge40/accept/summary.txt"),
       ("verify-m30-six-step-2.out", Q + "verify-m30-2.out"),
       ("patches/mk31.py", Q + "mk31.py"), ("patches/docs-r41a.py", Q + "docs-r41a.py"), ("patches/build-41.sh", Q + "build-41.sh"),
       ("patches/verify-r41.sh", Q + "verify-r41.sh"), ("patches/msg-r41a.txt", Q + "msg-r41a.txt"),
       ("patches/docs-r41b.py", Q + "docs-r41b.py"), ("patches/msg-r41b.txt", Q + "msg-r41b.txt"),
        ("patches/docs-r41c.py", Q + "docs-r41c.py"), ("patches/msg-r41c.txt", Q + "msg-r41c.txt"),
        ("patches/docs-r41d.py", Q + "docs-r41d.py"), ("patches/msg-r41d.txt", Q + "msg-r41d.txt")] + SHOTS
# 这两个要等这一页的 patches/ 有了才跑得出（cleanup-guard.sh 扫的就是这一页），所以先不要求在
LATER = [("patches/cleanup-guard.sh", Q + "cleanup-guard.sh"), ("cleanup-guard.txt", Q + "cleanup-guard.txt")]
WHERE = dict(SRC + LATER)
ALL = SRC + [x for x in LATER if os.path.isfile(x[1])]
DESC = {"mk31.py": "入库和写这一页", "docs-r41a.py": "改文档的脚本", "build-41.sh": "入库脚本（往 reviews/ 放新文件之前先查目标路径）",
        "verify-r41.sh": "核对文档脚本：从 51523a64 按入库的顺序重放，五个文档要和提交里的逐字节相同（头一版干跑的顺序错，第四个提交改正；输出目录沿用上一遍时会误报，第五个提交改正）", "msg-r41a.txt": "提交说明",
        "docs-r41b.py": "第二个提交里处置只读审查的文档脚本（起跑时先查自己的用法行）", "msg-r41b.txt": "第二个提交的提交说明",
        "docs-r41c.py": "第四个提交的文档脚本（只往 work/LOG.md 加一段）", "msg-r41c.txt": "第四个提交的提交说明",
        "docs-r41d.py": "第五个提交的文档脚本（复查 4 条不阻塞的处置；H-234、H-235）", "msg-r41d.txt": "第五个提交的提交说明",
        "cleanup-guard.sh": "清理 /tmp 之前对账用：列出证据页的脚本引用了哪些 /tmp 路径、哪些已经不在（H-232 之后加的）"}
REV = {"recheck40-4.md": "第 40 轮第五个提交（23f98d44）的复查结论（review-r40a）", "recheck40-4-prompt.md": "它的任务书",
       "recheck-1.md": "这一页第三、四个提交（b76d0504、cd8975ed）的复查结论（review-r41a）", "recheck41-1-prompt.md": "它的任务书",
       "review-1.md": "这一页（PR #75 第一笔，301be4ee）的只读审查结论（review-r41a）", "review41-1-prompt.md": "它的任务书"}
REV_SHA = {"recheck40-4.md": "84ffe434bbda7aee", "recheck40-4-prompt.md": "7ee9541d96bcf520", "review-1.md": "39fc9bdfd9946157", "review41-1-prompt.md": "c66f381aecdb914e", "recheck-1.md": "de117f8d5af9cee8", "recheck41-1-prompt.md": "30a4a22878da2515"}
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
assert FULL.startswith("470 passed, 11 subtests passed in 218.41s") and pt.rstrip(NL).endswith("pytest rc=0"), FULL
mc = rd(P + "model-check.txt")
assert "pass=15 fail=0" in mc and mc.rstrip(NL).endswith("model_check rc=0"), mc[-80:]
TG = rd(R + "postmerge74-targeted.txt").strip()
assert TG.startswith("76 passed, 7 subtests passed in 5.49s"), TG
def vlines(p):   # 核对脚本的输出行：去掉驱动的头一行（# 开头）和末尾的 rc 行
    return [l for l in rd(p).rstrip(NL).split(NL) if not l.startswith("# ") and not l.startswith("verify-r40.sh rc=")]
V1 = NL.join(vlines(P + "verify/verify.out"))
V2 = NL.join(vlines(Q + "verify-m30-2.out"))
assert len(V1.split(NL)) == 11 and len(V2.split(NL)) == 11 and V1.split(NL)[1:] == V2.split(NL)[1:], (len(V1.split(NL)), len(V2.split(NL)))
for v in (V1, V2):
    assert v.rstrip(NL).endswith("VERIFY RESULT: PASS") and "docs-r40f --strict-first：rc=0；已写 3 个文件；已改 8、新加 2、已有 0" in v, v[-200:]
M30LINE = [l for l in V2.split(NL) if l.startswith("m30 重出")][0]
assert "99 行，73 个文件" in M30LINE, M30LINE
PRJ = json.loads(rd(P + "pr.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 74 and PRJ["mergedAt"] == "2026-12-12T11:17:34Z", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
assert git("rev-parse", "--short=8", MC) == MC and git("rev-parse", "--short=8", SH) == SH
PAR = git("rev-parse", MC + "^", MC + "^2").split(NL)
assert PAR[0].startswith(PM) and PAR[1].startswith(SH), PAR
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert TREE[0] == TREE[1], TREE
drv = rd(P + "driver.out")
assert "06:18:20" in drv and drv.rstrip(NL).endswith("VERIFY RESULT: PASS"), drv
acc = rd(R + "postmerge40/accept/summary.txt")
assert acc.startswith("repo: 9cb10cef") and "和期望一致的步骤：14；不一致的步骤：0" in acc, acc[:40]
for g, _, _, ns in GROUP:
    for n in ns:
        w, h = png_size(R + "keep/shots40/" + g + "/" + n)
        assert (w, h) == ((1319, 859) if g == "foot" else (1320, 860)), (g, n, w, h)
assert rd(R + "keep/recheck40-4.md").count(NL) == 49
assert rd(R + "keep/recheck41-1.md").count(NL) == 45 and rd(R + "keep/recheck41-1.md").startswith("复查 PR #75 新进的两个提交 b76d0504、cd8975ed")
assert rd(R + "keep/review41-1.md").count(NL) == 53 and rd(R + "keep/review41-1.md").startswith("被审的提交 " + BT + "301be4ee")
REVIEW = rd(Q + "m31-review.txt").strip() if os.path.exists(Q + "m31-review.txt") else "还没有请。"
RECHECK = rd(Q + "m31-recheck.txt").strip() if os.path.exists(Q + "m31-recheck.txt") else "还没有请。"
LOGCMD = 'git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 7'   # 和下面 git(...) 实际传的参数一致
def merge_text():
    L = ["PR #74（第 40 轮：K-085、K-084）的合并记录。mk31.py 生成。前几行的时刻是机器当地时间（EST，UTC-5）；git log 那几行带着提交自己的时区（合并提交是 +08:00，作者的是 -05:00），换算过来才是机器当地时间。"]
    L.append("合并提交：" + git("rev-parse", MC) + "（提交时刻 06:17:33——下面 git log 那一行是 19:17:33 +0800；gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，即 06:17:34，差 1 秒）")
    L.append("父提交：" + PAR[0] + "（main，PR #73 的合并提交 " + PM + "）、" + PAR[1] + "（PR #74 的头 " + SH + "）")
    L.append("树：" + TREE[0] + "（合并提交）、" + TREE[1] + "（" + SH + "）；相同")
    L.append(FENCE)
    L.append("$ " + LOGCMD + " " + MC)      # 写出来的命令就是下面真跑的那一条（第 42 轮只读审查：以前另写一行，日期格式差一个字符）
    L.append(git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "7", MC))
    L.append(FENCE)
    L.append("gh pr view 74 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName,title：")
    L.append(FENCE)
    L.append(rd(P + "pr.json").strip())
    L.append(FENCE)
    return NL.join(L) + NL
MERGE = merge_text()
text = []
A = text.append
A("# m31 · PR #74（K-085、K-084）的合并记录和合并后的回测；第 40 轮验收清单留下的 20 张界面截图")
A("")
A("一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：")
A("")
A("1. **PR #74 合并。** 合并提交 " + T(MC) + "（提交时刻 06:17:33，gh 记的 mergedAt 是 06:17:34；父提交 " + T(PM) + " 和 " + T(SH) + "，树和 " + T(SH) + " 的相同；" + T("merge.txt") + "）。PR 的头 " + T(SH) + " 的复查（review-r40a；结论文件的修改时间是 06:16）通过：阻塞 0 条、记录不阻塞 1 条（" + T("reviews/recheck40-4.md") + "、" + T("reviews/recheck40-4-prompt.md") + "；第 5 节）。")
A("2. **合并后回测（在 " + T(MC) + " 的干净检出上，06:18 起跑）。** 定向（" + T("clone_source_test.py") + " 加三个文档守卫）" + TG + "（" + T("targeted.txt") + "）；全量 " + FULL +
  "，退出码 0（" + T("pytest.txt") + "）；model_check pass=15 fail=0（" + T("model-check.txt") + "）；m30 入库的核对脚本 " + T("verify-r40.sh") + "（六步）PASS，m30 逐字节重出（" + T("verify-m30-six-step.out") +
  "）；m1、m26 到 m30 六个证据目录 " + T("sha256sum -c") + " 都是 rc=0（全量里的 " + T("evidence_checksums_test.py") + " 核的就是这个）。")
A("3. **截图入库 20 张（第 3 节）。** 都是第 40 轮验收清单在 " + T("9cb10cef") + " 的干净检出上跑的那一遍留下的（" + T("accept-summary-9cb10cef.txt") + "），作者逐张亲眼核对过画的是什么。")
A("4. **改掉一处。** m30 的 " + T("patches/docs-r40f.py") + " 第 4 行的用法写成了「用法：docs-r40e.py」（第五个提交复查的不阻塞那条）：就地改正一个词，m30 的 README 和 SHA256SUMS 重出，核对脚本（六步）重跑 PASS（" + T("verify-m30-six-step-2.out") + "）。")
A("5. **只读审查。** 第 40 轮第五个提交（" + T(SH) + "）的复查通过：阻塞 0 条、记录不阻塞 1 条，那一条在第 4 节。这一页自己的只读审查：" + REVIEW.split(NL)[0].split("。")[0] + "。（详见第 5 节）")
A("")
A("产品代码、安装器、教程、判据脚本、测试都没动；动的只有文档和证据（m30 的一个说明、这一页）。")
A("")
A("## 1. 合并")
A("")
A(MERGE.rstrip(NL))
A("")
A("## 2. 合并后的回测")
A("")
A("都在 " + T(MC) + " 的干净检出上跑（跑之前 " + T("git status --porcelain") + " 为空；" + T("driver.out") + "）。定向那一遍是作者在合并之后先跑的；全量和 model_check 是 " + T("r40-run/run-b.sh") + " 跑的，它跑完又跑了一遍 m30 的核对脚本。")
A("")
A(FENCE)
A("$ tail -n 2 pytest.txt")
A(tail(P + "pytest.txt", 2))
A("$ tail -n 2 model-check.txt")
A(tail(P + "model-check.txt", 2))
A("$ cat targeted.txt")
A(TG)
A("$ tail -n 4 verify-m30-six-step.out")
A(tail(P + "verify/verify.out", 4))
A(FENCE)
A("")
A("## 3. 截图")
A("")
A("20 张，都是第 40 轮验收清单在 " + T("9cb10cef") + " 上那一遍留下的（" + T("accept-summary-9cb10cef.txt") + "；每一步的用时在那里）。" + T("clean-install") + "、"+ T("demo") + " 两组是从那一步的运行目录里留出来的，其余四组是清单自己的 " + T("accept/shots/") + " 里的。作者逐张亲眼看过，下表「画的是什么」是照图写的；尺寸是 " + T("foot") + " 三张 1319×859，其余 17 张 1320×860。")
A("")
A("我们加在界面上的只有两处：左栏「SuperAgent 记账」和设置 → Plugins 里的 SuperAgent 开关（第 2、3 张和 " + T("foot/02-plugins.png") + " 里看得到；卸载之后第一处没有了，" + T("demo/after-uninstall-1.png") + "）。其余都是 DS-Bot 自己的界面。")
A("")
A("| 文件 | 尺寸 | 哪一步、哪个脚本出的 | 画的是什么 |")
A("|---|---|---|---|")
for g, step, script, ns in GROUP:
    for n in ns:
        k = g + "/" + n
        w, h = png_size(R + "keep/shots40/" + k)
        assert "|" not in DESCR[k] and "|" not in script
        sc = (T(script.split("（", 1)[0]) + "（" + script.split("（", 1)[1]) if "（" in script else T(script)      # 只有脚本名进代码段，括号里的说明在外面
        A("| " + T("shots/" + k) + " | " + str(w) + "×" + str(h) + " | " + step + "；" + sc + " | " + DESCR[k] + " |")
A("")
A("## 4. 改掉的一处；又出的一次错")
A("")
A("**改掉的一处（第五个提交复查的不阻塞那条）。** m30 的 " + T("patches/docs-r40f.py") + " 第 4 行的用法写成「用法：docs-r40e.py」：拼这个脚本时头一段是从 docs-r40e.py 取的，只换了说明的两行。照「第三个提交只改了它的说明」的先例就地改正一个词；m30 的 README（文件表里写明）和 SHA256SUMS 重出；核对脚本 " + T("verify-r40.sh") + "（六步）在改正之后那一笔的干净检出上重跑 PASS（" + T("verify-m30-six-step-2.out") + "；" + M30LINE + "）。记成 H-231。这一页自己的 " + T("patches/docs-r41a.py") + " 第 4 行犯了同一种错（写成了 docs-r40f.py），第二个提交改正；拼脚本的做法也改了：用法那一行按输出文件名生成（拼脚本 build-docs.py 放在 /tmp/r41-run，不入库），新脚本起跑时先查自己的用法行（头上已经有这句自查就不再加）。记成 H-233。")
A("")
A("**又出的一次错（第 40 轮收尾清理的时候；第一个提交之后、第二个提交之前自己查出来）。** 收尾清理时删了 /tmp/r39-run/postmerge40b/verify2/——那是 m30 入库的 " + T("patches/docs-r40d.py") + " 重放时要读的原件（三步版核对脚本自己写的 verify.out）。改正 docs-r40f.py 的用法行、提交了第一个提交（9eb7fa4d）之后，在它的干净检出上重跑 m30 的核对脚本，d 这一步 FileNotFoundError，整遍报了一次假的 FAIL。处置：库里 m30 的 " + T("verify-2.out") + " 是那一遍驱动标准输出的原样拷贝（9 行，带结论），从它恢复 verify2/verify.out。被删的原件多半比它少最后一句结论——那一版脚本不把结论写进 verify.out（同一遍驱动第一遍留下的 verify.out 是 8 行、没有结论），那一版脚本没有留底，不能逐字节证明；重放不受影响（" + T("patches/docs-r40d.py") + " 只查其中两句话），恢复之后重跑，六个文档和提交里的逐字节相同。防再犯：清理之前先对一遍——" + T("patches/cleanup-guard.sh") + " 列出证据页的脚本引用了哪些 /tmp 路径、哪些已经不在（作者这一次对 m30、m31 跑的输出在 " + T("cleanup-guard.txt") + "）；「不在了」的每一行都要确认没有脚本在重放时要读它。记成 H-232。")
A("")
A("**入库的核对脚本改正一次（第四个提交）。** 第三个提交入库的 verify-r41.sh 头一版把 docs-r41a 的干跑排在 docs-r41b 写入之后——docs-r41a 只认 51523a64 里和它自己写的行，这一跑必然 AssertionError、整遍 FAIL（在那个提交的干净检出上跑出来的）。改成 a 严跑、a 干跑、b 严跑、b 干跑、c 严跑、c 干跑，再比五个文档；每一步的期望写在脚本里（step 函数）。")
A("")
A("**入库的核对脚本又改正一次（第五个提交）。** 第四个提交入库的 verify-r41.sh 不清输出目录里上一遍的 verify.out，mk31 那一步只在整个文件里找「rc=0」那一行——同一个输出目录用第二次时，mk31 失败也会报 PASS（复查的人用只拦 mk31.py 的垫片造出来的；作者的两遍都用了新目录，记下的结果不受影响）。改成一开始清空 verify.out，每一步只看当遍的退出码和当遍那一行。记成 H-235。")
A("")
A("## 5. 只读审查")
A("")
A("收进这一页的那份是第 40 轮第五个提交（" + T(SH) + "）的复查（review-r40a；结论文件的修改时间是 06:16；只核上一份 1 条阻塞、1 条不阻塞的落地和那一笔自己新写的行）：通过，阻塞 0 条、记录不阻塞 1 条（" + T("reviews/recheck40-4.md") + "、" + T("reviews/recheck40-4-prompt.md") + "）。"
  "上一份两条都落地：m30 的 " + T("reviews/recheck-2.md") + " 和 1bcc33eb 里的逐字节相同，这一轮的第三次复查在 " + T("reviews/recheck40-2.md") + "；两处「哪个脚本做的」改准。"
  "它核过：入库的 " + T("verify-r40.sh") + "（六步）在拷贝里重放 PASS；m30 的两道自查有效；入库的 " + T("build-40e.sh") + " 里「目标路径在 HEAD 里有了就不放」试了五种情况，该拒的三种都拒；幻觉日志 230 条、分类合计 230。"
  "不阻塞的 1 条：m30 的 " + T("patches/docs-r40f.py") + " 第 4 行的用法写成了「用法：docs-r40e.py」（第 4 节）。它没核的：那一笔自己的全量和清单、PR 正文、review-r39c 自己留下的原件、m30 的 verify-4.out 和 guards-4.txt 是在哪个检出上出的。")
A("")
A("这一页（PR #75 第一笔）自己的只读审查（在 " + T(SH2) + " 上）：")
A("")
A(REVIEW)
A("")
A("对第三、四个提交（" + T("b76d0504") + "、" + T("cd8975ed") + "）的复查（recheck41-1，在 " + T("cd8975ed") + " 上）：")
A("")
A(RECHECK)
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
A("| " + "、".join(k for k, _ in ALL if not k.startswith(("patches/", "shots/"))) + " | pytest.txt、model-check.txt、driver.out、verify-m30-six-step.out 是在 " + MC + " 的干净检出上出的（06:18–06:22）；targeted.txt 是同一时刻的定向回测；pr-merge.json 是 gh pr view 74 的输出；accept-summary-9cb10cef.txt 是第 40 轮验收清单在 9cb10cef 上那一遍的汇总（m30 的 accept/summary.txt 的原件）；cleanup-guard.txt 是 cleanup-guard.sh 对 m30、m31 跑的输出（恢复之后跑的；「不在了」的只有 README「复现」里的示例路径、构建时的工作树和入库脚本的来源文件，重放时要读的都在）；verify-m30-six-step-2.out 是改正 docs-r40f.py 的用法行的那一笔（第 41 轮第一笔的前一半）的干净检出上重跑核对脚本的输出；merge.txt 是 mk31.py 用 git 和 pr-merge.json 生成的 |")
pat = sorted(k for k in WHERE if k.startswith("patches/") and os.path.isfile(WHERE[k]))
A("| patches/ | " + "；".join(k.split("/")[1] + "（" + DESC[k.split("/")[1]] + "）" for k in pat) + " |")
A("| reviews/ | " + "；".join(k + "（" + v + "）" for k, v in REV.items()) + " |")
A("| shots/ | 20 张 PNG，分六个目录；每个目录是清单的一步（第 3 节的表） |")
A("| " + T("build-docs.py") + " | 拼文档脚本用的：头的来源、说明、SA，用法行按输出文件名生成（H-233 之后加的；放在 /tmp/r41-run，本身不入库，" + T("patches/docs-r41b.py") + " 的头里带着它加的那句自查） |")
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的")
A("# m30 的六个文档从 c9c39f0e 重放：只在 9eb7fa4d（第 40 轮结束时的文档）的干净检出里跑才 PASS——它拿六个文档和 HEAD 比，在这个提交里五份又被第 41 轮改过")
A("bash work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/verify-r40.sh <9eb7fa4d 的干净检出> /tmp/m30-verify")
A("bash work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/patches/verify-r41.sh . /tmp/m31-verify   # 这一轮的五个文档从 51523a64 按入库的顺序重放（要 /tmp/r39-run、/tmp/r41-run 在；输出目录可以沿用，脚本一开始会清空 verify.out）")
A(FENCE)
A("")
A("截图是 PNG，内容只能亲眼看：按第 3 节的表逐张打开对。")
text = NL.join(text) + NL
for k in REV:
    assert T("reviews/" + k) in text or T("reviews/recheck40-4.md") in text, k
for rel, src in SRC:
    assert os.path.isfile(src), ("要入库的文件不在", rel, src)
if WRITE:
    os.makedirs(D + "reviews", exist_ok=True)
    for rel, src in ALL:
        os.makedirs(os.path.dirname(D + rel), exist_ok=True)
        shutil.copyfile(src, D + rel)
    io.open(D + "merge.txt", "w", encoding="utf-8").write(MERGE)
for rel, src in ALL:
    if os.path.exists(D + rel):
        assert open(D + rel, "rb").read() == open(src, "rb").read(), ("入库之后被换掉了", rel)
for k, v in REV_SHA.items():
    got = sha16(D + "reviews/" + k)
    assert got == v, ("reviews/" + k + " 入库之后被换掉了：入库时是 " + v + "，现在是 " + got, k, v, got)
for k, v in SHOT_SHA.items():
    got = sha16(D + "shots/" + k)
    assert got == v, ("shots/" + k + " 入库之后被换掉了：入库时是 " + v + "，现在是 " + got, k, v, got)
assert sorted(os.listdir(D + "reviews")) == sorted(REV), os.listdir(D + "reviews")
cur = rd(D + "README.md") if os.path.exists(D + "README.md") else None
n = sum(len(f) for _, _, f in os.walk(D))
if cur == text:
    print("这一页和重出来的一样（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")
else:
    print("这一页写了（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")
    if WRITE:
        io.open(D + "README.md", "w", encoding="utf-8").write(text)
