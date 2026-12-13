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
A42 = "/tmp/r42-run/accept/"      # 第 42 轮在 f00298eb 上重跑的那一遍入库的验收清单（14 步一致）
SRC = [("accept/summary.txt", A42 + "summary.txt"), ("accept/run.out", A42 + "run.out"), ("accept/driver.out", A42 + "driver.out"), ("accept/accept-driver.out", Q + "accept-driver.out"),
       ("pytest.txt", P + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("driver.out", P + "driver.out"), ("sums.txt", P + "sums.txt"), ("verify.stdout", P + "verify.stdout"),
       ("verify-r41.out", P + "verify/verify.out"), ("pr-merge.json", P + "pr-merge.json"), ("gate-test.txt", Q + "gate-test/gate-test.txt"), ("gate-test-rerun.txt", Q + "gate-test/gate-test-rerun.txt"), ("src-check.txt", Q + "src-check/out.txt"),
       ("reviews/recheck41-2.md", R + "keep/recheck41-2.md"), ("reviews/recheck41-2-prompt.md", R + "keep/recheck41-2-prompt.md"),
       ("reviews/review-1.md", R + "keep/review42-1.md"), ("reviews/review42-1-prompt.md", R + "keep/review42-1-prompt.md"),
       ("reviews/recheck42-1b.md", R + "keep/recheck42-1b.md"), ("reviews/recheck42-1b-prompt.md", R + "keep/recheck42-1b-prompt.md"), ("reviews/recheck42-1-prompt.md", R + "keep/recheck42-1-prompt.md"), ("reviews/recheck42-2.md", R + "keep/recheck42-2.md"), ("reviews/recheck42-2-prompt.md", R + "keep/recheck42-2-prompt.md"),
       ("patches/mk32.py", Q + "mk32.py"), ("patches/docs-r42a.py", Q + "docs-r42a.py"), ("patches/build-42.sh", Q + "build-42.sh"),
       ("patches/verify-r42.sh", Q + "verify-r42.sh"), ("patches/msg-r42a.txt", Q + "msg-r42a.txt"), ("patches/msg-r42a0.txt", Q + "msg-r42a0.txt"),
       ("patches/docs-r42b.py", Q + "docs-r42b.py"), ("patches/msg-r42b0.txt", Q + "msg-r42b0.txt"), ("patches/msg-r42b.txt", Q + "msg-r42b.txt"),
       ("patches/docs-r42c.py", Q + "docs-r42c.py"), ("patches/msg-r42c.txt", Q + "msg-r42c.txt"),
       ("patches/docs-r42d.py", Q + "docs-r42d.py"), ("patches/msg-r42d.txt", Q + "msg-r42d.txt"),
       ("patches/docs-r42e.py", Q + "docs-r42e.py"), ("patches/msg-r42e.txt", Q + "msg-r42e.txt"), ("patches/docs-r42f.py", Q + "docs-r42f.py"), ("patches/msg-r42f.txt", Q + "msg-r42f.txt"), ("patches/gate-test.sh", Q + "gate-test.sh"), ("patches/src-check.sh", Q + "src-check.sh")]
# 截图的表和描述在后面（DESCR、SHOT_SHA）；SHOTS 在那里拼
LATER = [("shots/" + k, "/tmp/r39-run/keep/shots42/" + k) for k in [
    "clean-install/01-first-screen.png", "clean-install/02-first-screen-with-key.png", "clean-install/03-chief-opening.png", "demo/after-uninstall-1.png", "demo/chief-opening-1.png",
    "demo/new-bot-1.png", "demo/result-1.png", "crash/01-working.png", "crash/02-engine-stopped.png", "crash/03-paused-delegation.png", "crash/04-recovered.png",
    "fi/01-gateway-down.png", "fi/02-gateway-back-retry.png", "fi/03-wrong-key.png", "foot/01-agent-presets.png", "foot/02-plugins.png", "foot/03-bot-preset-dropdown.png",
    "idle/02-worker-page.png", "idle/03-chief-page.png", "idle/04-idle-after.png"]]
DESC = {"mk32.py": "入库和写这一页", "docs-r42a.py": "改文档的脚本", "build-42.sh": "入库脚本（只读审查结论放进去之前先查目标路径；五个文档先退回基线再重放——第二个提交时是四个，第四个提交的文档脚本开始也改幻觉日志；patches/ 和输出文件按运行目录里的现状重出、会覆盖；提交之前先在一个一次性的干净检出里跑一遍核对脚本，第五个提交起）",
        "verify-r42.sh": "核对文档脚本：从 d4dee199 按入库的顺序重放，五个文档要和提交里的逐字节相同", "msg-r42a.txt": "第二个提交的提交说明", "msg-r42a0.txt": "第一个提交（m31 的 build-41.sh 注释改正）的提交说明",
        "docs-r42b.py": "处置只读审查的文档脚本", "msg-r42b0.txt": "第三个提交（m31 的两处说法改正）的提交说明", "msg-r42b.txt": "第四个提交的提交说明",
        "docs-r42c.py": "第五个提交的文档脚本（更正入库的核对脚本）", "msg-r42c.txt": "第五个提交的提交说明",
        "docs-r42d.py": "第六个提交的文档脚本（验收清单重跑的结果、截图入库）", "msg-r42d.txt": "第六个提交的提交说明",
        "docs-r42e.py": "第七个提交的文档脚本（复查 6 条不阻塞的处置；H-242 到 H-247）", "msg-r42e.txt": "第七个提交的提交说明",
        "docs-r42f.py": "第八个提交的文档脚本（第二次复查 5 条不阻塞的处置；H-248 到 H-253）", "msg-r42f.txt": "第八个提交的提交说明",
        "gate-test.sh": "入库脚本的「提交之前先核对」那一段在六条路上的收尾，改前（2c286ca7）、改后各跑一遍（输出 gate-test.txt；默认只写自己的输出目录，带 --freeze 才拷到入库的那一份）",
        "src-check.sh": "来源清单核对的变异实跑：拿入库的 mk32.py 做一个拿掉来源清单一行的副本，干跑必须断言（输出 src-check.txt）"}
REV = {"recheck41-2.md": "第 41 轮第二次复查的结论（review-r41a，在 df62f178 上）", "recheck41-2-prompt.md": "它的任务书",
       "review-1.md": "这一页（PR #76 第二个提交，0f8bbc7d）的只读审查结论（review-r42a）", "review42-1-prompt.md": "它的任务书",
       "recheck42-1b.md": "这一页第三到第六个提交（4e16220f 到 2c286ca7）的复查结论（review-r42b；第一次派给 review-r42a，它上下文用完没留结论，重派的）", "recheck42-1b-prompt.md": "它的任务书",
       "recheck42-1-prompt.md": "第一次派给 review-r42a 的复查任务书（它上下文用完、没留结论）",
       "recheck42-2.md": "第七个提交（aaaacc1e）的复查结论（review-r42b，recheck42-2）", "recheck42-2-prompt.md": "它的任务书"}
REV_SHA = {"recheck41-2.md": "2baf011679e3f8e5", "recheck41-2-prompt.md": "d3a9b776eb577dd0", "review-1.md": "bca7df193a2d9de7", "review42-1-prompt.md": "5f13839aa347970b", "recheck42-1-prompt.md": "8232e4530642b586", "recheck42-1b.md": "f8f99fce3797de0f", "recheck42-1b-prompt.md": "15e549aef7fff144", "recheck42-2.md": "2f8a282f801b9aed", "recheck42-2-prompt.md": "a5b43548f430e014"}
GROUP = [  # 目录：(清单的哪一步、出图的脚本、文件)
    ("clean-install", "第 11 步 11-clean-install-walk（干净安装实走）", "ac1-walk.sh（m1 的 scripts/）",
     ["01-first-screen.png", "02-first-screen-with-key.png", "03-chief-opening.png"]),
    ("demo", "第 12 步 12-demo（演示 1 遍）", "scripts/demo/demo-run.sh",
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
 "foot/02-plugins.png": "设置 → Plugins（1319×859）：「5 installed」；Installed plugins 里 SuperAgent「Hivebot's record-keeping plugin for your Bot tea…」，开关开着（蓝）；上面 Browser control 一栏 Read-only Browser「In use」，Playwright 四项「Use」，Chrome DevTools MCP「External window」「Use」",
 "foot/03-bot-preset-dropdown.png": "设置 → Team → TEAM_TOOLS（Worker: file & shell）：Agent preset 下拉展开，五项 DS Bot default (Standard)（打勾）、Standard mode、PTC mode、Minimal mode（红字「DS Bot needs the Bot's own prompt, which this preset replaces.」）、Creator mode；选的是「DS Bot default (Standard)」；Working folder 的 Folder 是「Team workspace」",
 "idle/02-worker-page.png": "TEAM_TOOLS 干活时（8:26 AM 开场「Hi! I'm TEAM_TOOLS, your file & shell worker…」）：NEW 分隔线下「Message from Chief」「Message from a Bot」「Message from Chief」，下面一个头像「12s」；左栏「SuperAgent 记账」在，TEAM_TOOLS「On it…」；右下角是停止钮",
 "idle/03-chief-page.png": "Chief 的页：上一屏滚上去的「并读回验证无误 ✅」；用户问「Take your time and answer in five short bullet points…」，Chief 答五点；8:32 AM 用户说「Delegate this to your existing worker Bot named TEAM_TOOLS … do not create or rename any Bot: first run the shell command sleep 40, then create a file idle-look-1797082358.txt …」；Chief「I'll hand this to TEAM_TOOLS now.」「Delegated to TEAM_TOOLS as work #W3: it will run sleep 40 first, then create idle-look-1797082358.txt in the team workspace with the word done. I'll report back when it finishes.」；左栏 TEAM_TOOLS「On it…」，Chief 的角标是星号",
 "idle/04-idle-after.png": "活干完之后：还是 TEAM_TOOLS 的页，没有「On it…」和计时了；左栏 TEAM_TOOLS 回到「Hi! I'm TEAM_TOOLS, your file…」，Chief 的角标是绿点；「SuperAgent 记账」还在",
 "clean-install/01-first-screen.png": "装好第一次打开、还没有模型：左栏只有 Chief（Chief of Staff，角标是问号），没有「SuperAgent 记账」；顶栏 DS Bot、搜索、带 1 的云朵、+、书签；Chief 说「Hi, I'm Chief. I don't have a model yet. How do you want to set one up?」，下面两个按钮「Sign in to DeepSeek」「Open settings to set up a custom model」；输入框「Pick a model and Chief can start.」",
 "clean-install/02-first-screen-with-key.png": "带着 key 启动后的第一屏：左栏多了「SuperAgent 记账」；Chief 说「Hi, I'm Chief. Pick a model for me first. You can change it later in my details.」，下面「LiteLLM (local)」、胶囊「glm-5.3-flash」、「Manage models」；输入框还是「Pick a model and Chief can start.」，Chief 的角标还是问号",
 "clean-install/03-chief-opening.png": "选好模型之后 Chief 的开场（Today 8:40 AM）：「Hi! I'm Chief, your team's Chief of Staff — I'll run your Bot crew, delegate the work, and keep everything on track. Anything that needs a decision or a second pair of eyes, bring it to me. What would you like the team to help with first?」；Chief 的角标是星号；输入框「Message Chief」",
 "demo/chief-opening-1.png": "演示第一遍的开场，截图时还在流式输出：停在「Hi! I'm Chief, your Chief of Staff. I'll run your Bot team — creating specialists, routing work to them, and reporting back to you. Anything that needs a decision or coordination, bring it to me. What」（Chief 的角标是绿点带省略号，右下角是黑色的停止钮）",
 "demo/new-bot-1.png": "演示里新建的 Recorder-A：左栏「Recorder-A On it…」，中间是它的聊天页（最上面一行是模糊的，看不清字），右边设置窗——Working folder 的 Folder 是「Team workspace」；Privacy 的 Private 关着（「Choose a working folder of its own first.」）；Instructions「What this Bot does」写的是「记录验收结果」；Capabilities「In catalog: the Bot loads this only when it needs it.」下面 verified-work、blast-radius 都是「In catalog」「Off」；Chief 的角标是星号；输入框「Message Recorder-A」，右下角是停止钮",
 "demo/result-1.png": "演示里拿到结果（群「You, Chief, Recorder-A」）：Chief（8:42 AM）「Hi! I've set up this group with Recorder-A on the team — it's ready to go. What would you like us to work on together here?」；用户（8:43 AM）「Chief 请派 Recorder-A 在团队工作区创建 classroom-A.txt，文件只写一行 HIVEBOT-A-OK。完成后请 Recorder-A 在本群回复文件名。」；Chief「收到！我把任务派给 Recorder-A：在团队工作区创建 classroom-A.txt，只写一行 HIVEBOT-A-OK，完成后由它汇报文件名。」和派活说明（「…创建后读回文件验证内容正确，然后回复文件名（classroom-A.txt）和验证结果。」）、「任务已派给 Recorder-A，等它完成后会直接汇报文件名。」；Recorder-A（8:43 AM）「收到任务，我这就创建 classroom-A.txt 并验证内容。」「文件已创建，现在读回验证内容。」「classroom-A.txt 已创建完成，验证通过：文件只有一行内容 HIVEBOT-A-OK，与要求一致。文件名：classroom-A.txt。」带一张「1 file changed +1 classroom-A.txt」的卡片；Chief（8:44 AM）「任务完成：Recorder-A 已在团队工作区创建 classroom-A.txt，读回验证通过，内容只有一行 HIVEBOT-A-OK。」；左栏「SuperAgent 记账」在，群里那一行写「Chief：任务已完成：Recorder-…」，Recorder-A 有蓝点",
 "demo/after-uninstall-1.png": "卸载增强包之后：左栏没有「SuperAgent 记账」了（左上只有 DS Bot、搜索、云朵、+、书签）；Chief（角标是星号）、群「You, Chief, Recorder-A」（Chief：任务已完成：Recorder-…）和 Recorder-A（明白了 — 我的职责是记录验…）都还在；Chief 的页上是 8:43 AM 的开场「Hi! I'm Chief, your Chief of Staff. I'll run your Bot team — creating specialists, routing work to them, and reporting back to you. Anything that needs a decision or coordination, bring it to me. What would you like the team to help with first?」",
 "crash/01-working.png": "引擎被停之前（Chief 的页）：8:26 AM「TEAM_TOOLS 已建好，现在把任务委派给它。」「Delegated to TEAM_TOOLS」「已委派给 TEAM_TOOLS（工单 #W1），让它创建 boot-check.txt 并写内容 ok。结果回来我会立刻告诉你。」「Reply from TEAM_TOOLS」下面三张灰点的「Stopped」卡片、中间一行「Picked up its work after a restart」（这个 home 里前几遍留下的）；用户 8:27 AM 问「In one short line: who are you and what do you run for me?」、8:29 AM 说「Delegate this to your existing worker Bot named TEAM_TOOLS … first run the shell command sleep 45, then create a file crash-1797082195.txt containing the word done in the team workspace.」；Chief 8:30 AM「I'm Chief, your Chief-of-Staff Bot — I run your DS Bot team by creating worker Bots like TEAM_TOOLS and routing their tasks.」「Delegated to TEAM_TOOLS as #W2 — it will sleep 45 first, then create crash-1797082195.txt with done. I'll report back when it finishes.」；左栏「SuperAgent 记账」在，TEAM_TOOLS「On it…」",
 "crash/02-engine-stopped.png": "引擎被停之后的整屏提示：中间一张卡「The local engine stopped」「The local engine stopped unexpectedly while running. Try again; if it still fails, copy the details and report it.」，按钮 Try again、Copy details；背后是 Chief 的页，左栏「SuperAgent 记账」在，Chief 的角标是问号",
 "crash/03-paused-delegation.png": "点 Try again、引擎回来之后（Chief 的页）：上面是这一遍的「Stopped」「Picked up its work after a restart」和 8:29、8:30 的派活（#W2）；下面一张卡片「#W2 Paused delegation from Chief to TEAM_TOOLS」「Paused for your decision」「Do this in order: (1) run the shell command 'sleep 45' exactly as-is; (2) after」，按钮 Cancel、View chat、Continue（蓝）；左栏 TEAM_TOOLS 的角标是绿点，Chief 的角标是问号",
 "crash/04-recovered.png": "点 Continue 之后（8:31 AM，Chief 的页）：上面还是这一遍的派活（#W2）；「Reply from TEAM_TOOLS」「TEAM_TOOLS 完成了 #W2：sleep 45 跑完后，已在团队工作区创建 crash-1797082195.txt，内容为 done，并读回验证无误 ✅」；左栏 TEAM_TOOLS 的角标是绿点，Chief 的角标是星号",
 "fi/01-gateway-down.png": "网关停了（Chief 的页，这个 home 里用的是中文）：上面「我是 Chief，你的 Bot 团队主管——我负责组建、调度和管理团队里的各个 Bot（比如刚完成 boot-check.txt 任务的 TEAM_TOOLS），替你分派活儿、把关结果。」；用户 8:36 AM 两次「Reply with exactly the word PONG and nothing else. Do not use any tools.」，中间 Chief 答过一次「PONG」；第二次下面「Retried (5/5) after 8s」和红点「Could not reach the model service.」，按钮 Retry、Technical details；左栏「SuperAgent 记账」在",
 "fi/02-gateway-back-retry.png": "网关回来、点 Retry 之后：失败的那一轮下面写「Went on after the failed turn」，接着答了 PONG（8:37 AM）；上面 8:36 的 PONG、Retried (5/5) after 8s、红点 Could not reach the model service. 和 Technical details 都还在（不再有 Retry 钮）",
 "fi/03-wrong-key.png": "key 错：8:37 AM 再问一次，下面红点「LiteLLM (local) refused this request (400).」，灰框里是网关的原话「No connected db.」，按钮 Retry、Technical details——看不出是 key 的问题（KNOWN-ISSUES 的 K-030 记着，健康检查 scripts/model-check.sh 会点明）；左栏「SuperAgent 记账」在",
 "foot/01-agent-presets.png": "设置 → Agent presets（1319×859）：Built-in 四张卡——Standard mode（蓝框，「✓ New task default」）、PTC mode、Minimal mode、Creator mode，各带「Set as new task default」（默认那张没有）和「View configuration」；Custom 一栏是「+ Let the agent help me create a preset」；左栏 Engine 下只有 Agent presets；没有插件的预设"
}
SHOT_SHA = {"clean-install/01-first-screen.png": "66ca84d8c4d0a122", "clean-install/02-first-screen-with-key.png": "839c851762aa6435", "clean-install/03-chief-opening.png": "9e90025d0a3cc74c",
 "demo/after-uninstall-1.png": "6f51c5081fbe24fd", "demo/chief-opening-1.png": "c09f4de75c629389", "demo/new-bot-1.png": "47b33dcc49fd721c", "demo/result-1.png": "e52a5d92af640dc1",
 "crash/01-working.png": "43047e77047b283b", "crash/02-engine-stopped.png": "a635d98e4da4c605", "crash/03-paused-delegation.png": "3d06d0a7161e377a", "crash/04-recovered.png": "b6cbf73e5d4a67e6",
 "fi/01-gateway-down.png": "8dc6bf34def33b8c", "fi/02-gateway-back-retry.png": "12b69b7e9b8a1768", "fi/03-wrong-key.png": "24ebfbf6d50517be",
 "foot/01-agent-presets.png": "6b3b32194bd7e0e8", "foot/02-plugins.png": "a39d587697a33713", "foot/03-bot-preset-dropdown.png": "adb6b14cb08dd401",
 "idle/02-worker-page.png": "bb140f87fa0b6634", "idle/03-chief-page.png": "b96b698dc958e16d", "idle/04-idle-after.png": "b6320f968b44fa03"}
REV_SRC = {"recheck41-2.md": R + "keep/recheck41-2.md", "recheck41-2-prompt.md": R + "keep/recheck41-2-prompt.md", "review-1.md": R + "keep/review42-1.md", "review42-1-prompt.md": R + "keep/review42-1-prompt.md", "recheck42-1b.md": R + "keep/recheck42-1b.md", "recheck42-1b-prompt.md": R + "keep/recheck42-1b-prompt.md", "recheck42-1-prompt.md": R + "keep/recheck42-1-prompt.md", "recheck42-2.md": R + "keep/recheck42-2.md", "recheck42-2-prompt.md": R + "keep/recheck42-2-prompt.md"}
REV_MTIME = {"review-1.md": "08:36:24", "review42-1-prompt.md": "08:10:55", "recheck42-1-prompt.md": "09:00:24", "recheck42-1b.md": "09:59:54", "recheck42-1b-prompt.md": "09:33:31", "recheck42-2.md": "10:41:40", "recheck42-2-prompt.md": "10:19:36"}      # 原件（/tmp/r42-review/ 下）的修改时间，作者拷贝之前 stat 读到的；拷贝的修改时间不是这个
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
# ---- 第 42 轮重跑的那一遍验收清单
def png_size(p):
    b = open(p, "rb").read(24)
    assert b[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]) and b[12:16] == b"IHDR", p
    return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
assert sorted(DESCR) == sorted(SHOT_SHA) and len(DESCR) == 20, (len(DESCR), len(SHOT_SHA))
assert sorted("shots/" + g + "/" + n for g, _, _, ns in GROUP for n in ns) == sorted("shots/" + k for k in DESCR)
acc = rd(A42 + "summary.txt")
AL = [l.strip() for l in acc.rstrip(NL).split(NL)]      # 每一行自己带尾随空格
assert AL[0] == "repo: " + MC and AL[1] == "dirty: 0 个文件" and AL[2] == "DS-Bot: 0.4.7", AL[:3]
assert AL[3].startswith("第 11、12 步 clone 自：https://github.com/CrepuscularIRIS/Hivebot"), AL[3]
STEPS = [l for l in AL if _re.match(r"^[0-9]+[a-z]?-[a-z0-9-]+ +rc=\d", l)]      # 步骤名里也有数字（04-exit-code-4）
assert len(STEPS) == 14 and all("一致" in l for l in STEPS), [l[:40] for l in STEPS]      # 14 步各一行（02b、04b 两个安顿步各算一步里的一行）
CONS = [l for l in AL if "和期望一致的步骤" in l][0]
assert CONS == "和期望一致的步骤：14；不一致的步骤：0", CONS
ENDL = [l for l in AL if l.startswith("结束时")][0]
assert "app=0 engines=0 Xvfb :96=0（起跑时 0）" in ENDL and "监听数=0" in ENDL, ENDL
assert AL[-1] == CONS, AL[-1]                                        # summary.txt 的末行就是那一句结论
_ro = rd(A42 + "run.out")
_rl = _ro.rstrip(NL).split(NL)
assert _rl[0].startswith("accept start ") and _rl[-1].startswith("accept rc=0 "), (_rl[0], _rl[-1])
ACSTART = _rl[0].split()[-1]
ACEND = _re.search(r"accept rc=0 (\d\d:\d\d:\d\d)$", _rl[-1]).group(1)
S11 = [l for l in STEPS if l.startswith("11-clean-install-walk")][0]; S12 = [l for l in STEPS if l.startswith("12-demo")][0]
S01 = [l for l in STEPS if l.startswith("01-pytest")][0]
_ad = rd(A42 + "driver.out")
_adm = _re.search(r"起跑时 Xvfb=(\d+) 负载 ([\d.]+), ([\d.]+), ([\d.]+) (\d\d:\d\d:\d\d)", _ad)
assert _adm and _adm.group(5) == ACSTART and _adm.group(1) == "0"
_xe = _re.search(r"跑完后 Xvfb=(\d+)", _ad)
assert _xe and _xe.group(1) == "0"
for g, _, _, ns in GROUP:
    for n in ns:
        w, h = png_size("/tmp/r39-run/keep/shots42/" + g + "/" + n)
        assert (w, h) == ((1319, 859) if g == "foot" else (1320, 860)), (g, n, w, h)
_wm = _re.search(r"T\+([\d.]+)", S11)
T11 = _wm.group(1) if _wm else "?"
REVIEW = rd(Q + "m32-review.txt").strip() if os.path.exists(Q + "m32-review.txt") else "还没有请。"
OWN = rd(Q + "m32-own-review.txt").strip() if os.path.exists(Q + "m32-own-review.txt") else "还没有请。"
RECHK = rd(Q + "m32-recheck.txt").strip() if os.path.exists(Q + "m32-recheck.txt") else "还没有请。"
R1B_SRC = R + "keep/recheck42-1b.md"; R1BP_SRC = R + "keep/recheck42-1b-prompt.md"
assert sorted(REV) == sorted(REV_SHA) == sorted(REV_SRC) and all(k in REV for k in REV_MTIME), (sorted(REV), sorted(REV_SHA), sorted(REV_SRC), sorted(REV_MTIME))      # REV_MTIME 只记这一页两次审查的（第 41 轮那两份的时刻另有出处）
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
A("**合并后那一遍没有重跑的**：入库的验收清单、20 单元、演示。这一笔相对 " + T(PM) + " 只动文档和证据，" + T("scripts/") + "、" + T("app/") + " 没动。入库的验收清单在同一个提交上另跑了一遍，见下一节。")
A("")
A("## 2b. 入库的验收清单在 " + T(MC) + " 上重跑一遍（第 42 轮；" + ACSTART + " 起跑，" + ACEND + " 收）")
A("")
A("驱动：" + T("/tmp/r38-run/accept-run.sh") + "，在 " + T(MC) + " 的干净检出上；第 11、12 步 clone 的是公开仓库当时的主干（" + T("ACCEPT_CLONE_URL=https://github.com/CrepuscularIRIS/Hivebot") + "，就是 " + T(MC) + "）。"
  "结果：" + T(CONS) + "；" + T(ENDL) + "；accept rc=0。原件：" + T("accept/summary.txt") + "、" + T("accept/run.out") + "、" + T("accept/driver.out") + "，驱动的输出 " + T("accept/accept-driver.out") + "。"
  "上一次整遍跑是第 40 轮在 " + T("9cb10cef") + " 上（m30）；PR #74、#75 两次合并之后都没有重跑。")
A("")
A("| 步骤 | 结果 | 用时 |")
A("|---|---|---|")
for _l in STEPS:
    _p = _l.split()
    _u = _re.search(r"用时 (\d+) 秒", _l)
    assert _p[2].endswith("）一致"), _p[:3]
    A("| " + _p[0] + " | " + _p[1] + " " + _p[2] + " | " + (_u.group(1) if _u else "?") + " 秒 |")
A("")
A("第 1 步（全量）：" + T(S01.split("  ")[-1].strip()) + "。第 11 步（干净安装实走）：走查自计从 clone 到就绪 " + T("T+" + T11) + "；" + T(S11.split("  ")[-1].strip().replace(chr(9), " ")) + "。")
A("")
A("## 2c. 这一遍留下的 20 张界面截图")
A("")
A("都是这一遍各步截的（第 40 轮那 20 张在 m31；图里的时刻是各图自己带的，机器当地时间）。作者逐张亲眼看过，说明写在表里；尺寸：foot 三张 1319×859，其余 1320×860。")
A("")
A("| 文件 | 哪一步 | 画的是什么 |")
A("|---|---|---|")
for g, step, script, ns in GROUP:
    for n in ns:
        k = g + "/" + n
        assert "|" not in DESCR[k] and "|" not in script
        A("| " + T("shots/" + k) + " | " + step + "；" + T(script.split("（", 1)[0]) + " | " + DESCR[k] + " |")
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
A("对第三到第六个提交（" + T("4e16220f") + " 到 " + T("2c286ca7") + "）的复查（recheck42-1b，在 " + T("2c286ca7") + " 上；第一次派给 review-r42a，它上下文用完、没留结论，重派给 review-r42b）：")
A("")
A(RECHK)
A("")
A("第一次派给 review-r42a 的那份任务书也入库了（" + T("reviews/recheck42-1-prompt.md") + "，" + str(rd(R + "keep/recheck42-1-prompt.md").count(NL)) + " 行；它上下文用完、没留结论）。")
A("")
A("全文和任务书：" + T("reviews/recheck42-1b.md") + "、" + T("reviews/recheck42-1b-prompt.md") + "；结论 " + str(rd(R1B_SRC).count(NL)) + " 行，入库时的 sha256 前 16 位是 " + REV_SHA["recheck42-1b.md"] + "、" + REV_SHA["recheck42-1b-prompt.md"] + "；原件的修改时间是 " + REV_MTIME["recheck42-1b.md"] + "、" + REV_MTIME["recheck42-1b-prompt.md"] + "。")
A("")
RECHK2 = rd(Q + "m32-recheck2.txt").strip()
A("")
A("对第七个提交（" + T("aaaacc1e") + "）的复查（recheck42-2，review-r42b，在 " + T("aaaacc1e") + " 上）：")
A("")
A(RECHK2)
A("")
A("全文和任务书：" + T("reviews/recheck42-2.md") + "、" + T("reviews/recheck42-2-prompt.md") + "；结论 " + str(rd(R + "keep/recheck42-2.md").count(NL)) + " 行，入库时的 sha256 前 16 位是 " + REV_SHA["recheck42-2.md"] + "、" + REV_SHA["recheck42-2-prompt.md"] + "；原件的修改时间是 " + REV_MTIME["recheck42-2.md"] + "、" + REV_MTIME["recheck42-2-prompt.md"] + "。")
A("")
A("处置在第八个提交：(1) 那道核对换成拿 m32 的 " + T("patches/") + " 目录对来源清单，变异实跑见 " + T("src-check.txt") + "；(2) H-242 的提交号在源头改准（第六个提交）；(3) " + T("patches/gate-test.sh") + " 只写自己的输出目录、只清自己这一次建出来的临时目录，实测加了 SIGINT、SIGKILL 两条路，入库的表按六条路重出（第 6 节）；(4) PR 正文那两条补上地点，写明当时没记下在哪个检出里跑的；(5)「同 Ctrl-C」的说法改准、正文的空行去掉。")
A("## 5. 这一笔自己的三处错（第七个提交处置复查意见时记的；其余见 AI 幻觉日志 H-242 到 H-247）")
A("")
A("- 第六个提交（" + T("2c286ca7") + "）的 README 文件表漏了 " + T("patches/docs-r42b.py") + "、" + T("msg-r42b0.txt") + "、" + T("msg-r42b.txt") + " 三个文件（页里也没有）：改 mk32.py 的来源清单时把这三行替换掉了，没有对 HEAD 里已有的文件清单。第七个提交补回。")
A("- 「提交之前先核对」那道闸（第五个提交）有两条路会留下一次性的 worktree：核对脚本在建 verify.out 之前就失败、被 SIGTERM 打断。第七个提交加 trap EXIT，并改成跑暂存树里那份核对脚本。")
A("- PR 正文「核对」一节说每一项写明在哪里跑的，三个文档守卫和 sha256sum -c 各条后面没写（它们是入库脚本在施工工作区里、git add -A 之后跑的）；work/LOG.md 和 H-238 写成了已经做到（第四个提交）。第七个提交补上、写清。")
A("")
GT = [l.strip() for l in rd(Q + "gate-test/gate-test.txt").rstrip(NL).split(NL)]
GL = [l for l in GT if l.startswith(("old ", "new "))]
KEYS = ["pass", "early-exit", "missing", "sigterm", "sigint", "sigkill"]
assert [l.split("：")[0] for l in GL] == ["old " + k for k in KEYS] + ["new " + k for k in KEYS], GL
for l in GL:      # 改后只有 SIGKILL 收不了（进程被直接杀掉，trap 没有机会跑）；改前两条提前退出的路和三条信号路都留下；十二次暂存的树都不动
    if (l.startswith("old ") and not l.startswith("old pass")) or l.startswith("new sigkill"):
        assert "不过（rc=" in l and "worktree 留下（1 → 2）；留下的 verify-tmp.* 目录 1" in l, l
    else:
        assert "worktree 回到 1；留下的 verify-tmp.* 目录 0" in l, l
    assert "暂存的树前后相同" in l, l
assert "rc=143" in GL[3] and "rc=130" in GL[4] and "rc=137" in GL[5] and "rc=130" in GL[10] and "rc=137" in GL[11]
NORM = lambda l: re.sub(r"verify-tmp\.[A-Za-z0-9]+", "verify-tmp.*", l)
GR = [l.strip() for l in rd(Q + "gate-test/gate-test-rerun.txt").rstrip(NL).split(NL)]
assert GR[-1] == "和入库的那一份（gate-test/gate-test.txt）规范化后相同" and [NORM(l) for l in GR if l.startswith(("old ", "new "))] == [NORM(l) for l in GL], GR[-1]
SC = [l.strip() for l in rd(Q + "src-check/out.txt").rstrip(NL).split(NL)]
assert SC[1].startswith("没改过的干跑：rc=0；") and SC[2].startswith("改坏的干跑：rc=") and not SC[2].startswith("改坏的干跑：rc=0") and "docs-r42b.py" in SC[2] and SC[3] == "结论：拦住了", SC
A("## 6. 「提交之前先核对」在六条路上的收尾（改前、改后）")
A("")
A("复查指出那道闸有两条路会留下一次性的 worktree（H-246）。把入库脚本里那一段原样拿出来（改前的取自 " + T("2c286ca7") + "，改后的取自工作区里那一份），在临时小仓里配六种核对脚本各跑一遍（" + T("patches/gate-test.sh") + "；原件 " + T("gate-test.txt") + "）：")
A("")
A(FENCE)
for l in GT:
    A(l)
A(FENCE)
A("")
A("读法：改前在「核对脚本在建 verify.out 之前退出」「核对脚本不存在」「跑到一半被 SIGTERM、SIGINT（Ctrl-C）、SIGKILL」五条路上都留下一个 worktree 和一个目录；改后只有 SIGKILL 那条路收不了（进程被直接杀掉，trap 没有机会跑——这是 trap 的边界，写进了入库脚本的注释和 work/LOG.md），其余五条路都回到起跑前的条数，该不过的照样不过（rc=1、1、143、130），暂存的树十二次前后都相同。")
A("")
A("三种信号都是按进程组杀的。后台起的 shell 自己会忽略 SIGINT、它的子进程也跟着忽略——这个脚本的第八个提交第一版就是这样，SIGINT 那一路跑了 60 秒后「通过」，等于没测（H-253）；现在先经 python3 把 SIGINT 恢复成默认再起那一段。")
A("")
A("再跑一遍脚本不会动入库的那一份：它只写自己的输出目录，清的也只是自己这一次建出来的 " + T("verify-tmp.*") + "（第二次复查指出上一版会盖掉入库的原件、清掉别人的目录，H-250）。入库的那一份做好之后又照跑了一遍，old / new 十二行规范化后逐行相同（" + T("gate-test-rerun.txt") + "）。")
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
A("| accept/ | 第 42 轮在 " + T(MC) + " 上重跑的那一遍入库的验收清单：summary.txt（14 步的结果）、run.out（清单自己的输出）、driver.out（起跑和收尾时的 Xvfb、负载）、accept-driver.out（驱动的输出，末行是退出码）；试验目录（ac1-run、demo-run、trial、trial-fi）和这一遍 shots/ 里除 PNG 之外的日志没有入库 |")
A("| shots/ | 20 张 PNG，分六个目录；每个目录是清单的一步（第 2c 节的表）；" + T("patches/mk32.py") + " 给每张记了入库时的 sha256 前 16 位 |")
A("| " + "、".join(k for k, _ in SRC if not k.startswith(("patches/", "reviews/", "accept/", "shots/", "gate-test.txt", "gate-test-rerun.txt", "src-check.txt"))) + " | 合并后回测的输出和 gh 的输出：pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt 是 " + T("post-merge-full.sh") + "、验收脚本之外的两次核对留下的；verify-r41.out、verify.stdout 是 m31 的核对脚本在这个合并提交上的输出；pr-merge.json 是 gh pr view 75 的输出 |")
A("| merge.txt | 合并记录（mk32.py 用 git 和 pr-merge.json 生成） |")
A("| gate-test.txt | 第 6 节那张表的原件：" + T("patches/gate-test.sh") + " 的输出（入库脚本的闸在六条路上的收尾，改前、改后各一遍） |")
A("| gate-test-rerun.txt | 入库之后又照跑了一遍 " + T("patches/gate-test.sh") + " 的输出（没带 --freeze；最后一行是它自己和入库那一份的比较） |")
A("| src-check.txt | " + T("patches/src-check.sh") + " 的输出：拿入库的 mk32.py 做变异，看来源清单的核对拦不拦得住 |")
A("| reviews/ | " + "；".join(k + "（" + v + "）" for k, v in REV.items()) + " |")
pat = sorted(k for k, _ in SRC if k.startswith("patches/"))
want = set(k.split("/", 1)[1] for k in pat)
have = set(os.listdir(D + "patches")) if os.path.isdir(D + "patches") else set()
assert not (have - want), ("m32 的 patches/ 目录里有、来源清单里没有的文件（来源清单是不是被改掉了？）", sorted(have - want))      # H-242、H-248：拿目录对来源清单；第七个提交那道从来源清单自己比自己，拦不住
if not WRITE:
    assert want <= have, ("来源清单里有、m32 的 patches/ 目录里没有的文件", sorted(want - have))
assert all(os.path.isfile(src) for _, src in LATER)
A("| patches/ | " + "；".join(k.split("/")[1] + "（" + DESC[k.split("/")[1]] + "）" for k in pat) + " |")
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里（重出这一页要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在；文字里提到的 /tmp/r38-run 是当时验收驱动的目录、/tmp/r42-review 是审查原件的目录，这一页不读它们）：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的")
A("bash work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/verify-r42.sh . /tmp/m32-verify   # 这一轮的五个文档从 d4dee199 重放（要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在；输出目录可以沿用）")
A(FENCE)
A("")
text = NL.join(L) + NL
for rel, src in SRC:
    assert os.path.isfile(src), ("要入库的文件不在", rel, src)
for k in REV:
    assert T("reviews/" + k) in text, k
SHOTS = LATER
ALL = SRC + SHOTS
assert sorted(k for k, _ in ALL) == sorted(set(k for k, _ in ALL))
if WRITE:
    os.makedirs(D + "reviews", exist_ok=True)
    for rel, src in ALL:
        os.makedirs(os.path.dirname(D + rel), exist_ok=True)
        shutil.copyfile(src, D + rel)
    io.open(D + "merge.txt", "w", encoding="utf-8").write(MERGE)
for rel, src in ALL:
    if os.path.exists(D + rel):
        assert open(D + rel, "rb").read() == open(src, "rb").read(), ("入库之后被换掉了", rel)
if os.path.exists(D + "merge.txt"):
    assert rd(D + "merge.txt") == MERGE, "merge.txt 入库之后被换掉了"
for k, v in SHOT_SHA.items():
    assert sha16("/tmp/r39-run/keep/shots42/" + k) == v, ("截图原件变了", k)
    got = sha16(D + "shots/" + k)
    assert got == v, ("shots/" + k + " 入库之后被换掉了：入库时是 " + v + "，现在是 " + got, k, v, got)
for k, v in REV_SHA.items():
    assert sha16(REV_SRC[k]) == v, ("审查者原件的拷贝变了", k, sha16(REV_SRC[k]), v)
    got = sha16(D + "reviews/" + k)
    assert got == v, ("reviews/" + k + " 入库之后被换掉了：入库时是 " + v + "，现在是 " + got, k, v, got)
cur = rd(D + "README.md") if os.path.exists(D + "README.md") else None
n = sum(len(f) for _, _, f in os.walk(D))
if cur == text:
    print("这一页和重出来的一样（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")
else:
    print("这一页%s（%d 行，%d 个文件）" % ("写了" if WRITE else "和重出来的不一样", len(text.splitlines()), n))
    if not WRITE:
        sys.exit(1)      # 只比对而不一致：退出码不能是 0（第 45 轮只读审查的 B9）
    io.open(D + "README.md", "w", encoding="utf-8").write(text)
