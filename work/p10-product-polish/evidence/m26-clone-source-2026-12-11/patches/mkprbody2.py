#!/usr/bin/env python3
"""PR #70 的正文：从 pr-body-draft.md 和 m26c-facts.json 生成 /tmp/r38-run/pr-body.md。
留一个占位 @@DOCS2@@（文档提交号），发布前填。"""
import io, json
BT = chr(96)
T = lambda s: BT + s + BT
F = json.load(io.open("/tmp/r38-run/m26c-facts.json", encoding="utf-8"))
R4, R5 = F["r4"], F["r5"]
L8, N8 = R4["head"], R5["head"]
s = io.open("/tmp/r38-run/pr-body-draft.md", encoding="utf-8").read()
DOCS1 = ("| " + T("19465ef4") + " | 第二批的证据入库（三遍的记录都收）和文档补齐（K-079、K-080；幻觉日志 H-196 到 H-199，共 199 条） |")
L = ("| " + T(L8) + " | **只读复核之后的处置**（复核：通过，必改 1 条、不阻塞 10 条）：清单结尾的核对读得到走查的不通过那一行、读不到被测的提交时打一行注意不说一致；"
     "scp 写法的 clone 地址后面带着 ? 或 # 时也不写；测试多 5 条，pytest 行 426 → 431 |")
N = ("| " + T(N8) + " | **第四遍清单第 5 步不过之后改判据（K-081，基座行为没修）**：" + T("fresh-boot.sh") + " 停引擎之前等 worker 接的第一件委派做完；" + T("fresh_boot_evidence.py") +
     " 多 " + T("--work-status") + "；探针 " + T("newpart-idle") + " 超时带最后一次返回；测试多 11 条，pytest 行 431 → 442。产品代码、安装器没动 |")
assert s.count("| @@DOCS@@ |") == 1
s = s.replace("| @@DOCS@@ |", DOCS1 + "\n" + L + "\n" + N + "\n| @@DOCS2@@ |")
a, b, c = R5["abcd"]["a"], R5["abcd"]["b"], R5["abcd"]["c"]
n38, k38, _, s38 = R5["m38"]
NUM = """- 变异（{N} 的干净检出上；{T}mutate-r38b.py{T}）：四批共 87 项，变红 {k}、存活 0、跳过 {s}（作者的老批 27 项原样重跑：变红 {a1}、跳过 {a3}；审查者的老批 21 项：变红 {b1}、跳过 {b3}；新批 39 项全变红；对照 1 项变红）。第四遍（{L}）的数相同。
- 开场判据的变异 4 项都变红；复核指出的 9 处（{T}mutate-r38c.py{T}）9 项都变红；复核者自己写的 33 项在 {T}19465ef4{T} 上存活 6 项、在 {N} 上原样重跑是变红 31、跳过 2（锚点被改掉了那一行；照原意重做，2 项都变红）。
- 全量：{py}；model_check {mc}（{N}）。
- 入库的验收清单（第五遍，14 步，{tf}–{ta}）：14 步一致、0 步不一致；第 11、12 步克隆到的提交就是 {N}（清单自己核对的两行）；第 2 步多了一行「{a41}」；结束时应用 0、引擎 0、Xvfb 0。
- 第四遍（{L}）：变异、全量（{py4}）同上；清单 13 步一致、1 步不一致（第 5 步；K-081：第 2 步的判据停引擎太早，留下的状态在第 5 步被撞上，不是这次改动引入的）。
- 20 单元：没有在 {L}、{N} 上重跑（20 单元的脚本没动）；仍是第三遍 {T}fa85326b{T} 的 20/20，500 秒。
- 第二批跑了三遍：第一遍（{T}8bbd5bc7{T}）被测提交自己带着一条红的全量（漏清单），停在清单第 1 步；第二遍（{T}e1de334c{T}）清单第 8 步被开场判据的假 FAIL 拦下；第三遍（{T}fa85326b{T}）整套跑完：全量 426 passed；清单 14 步一致；20 单元 20/20。"""
NUM = (NUM.replace("{T}", "\x00").replace("{N}", N8).replace("{L}", L8).replace("{k}", str(k38)).replace("{s}", str(s38))
       .replace("{a1}", str(a[1])).replace("{a3}", str(a[3])).replace("{b1}", str(b[1])).replace("{b3}", str(b[3]))
       .replace("{py}", R5["pytest"]).replace("{py4}", R4["pytest"]).replace("{mc}", R5["mc"]).replace("{tf}", R5["t"]["full"]).replace("{ta}", R5["t"]["acc"])
       .replace("{a41}", [l for l in R5["step02"] if "A4.1" in l][0]).replace("\x00", BT))
CH = """- **只读复核之后（返修之后另请的一位审查者：通过，必改 1 条、不阻塞 10 条，都处置了）**：验收清单结尾的核对读得到走查的不通过那一行（{T}RESULT: FAIL (3) on DS-Bot …{T}），读不到被测的提交时打一行注意、不说一致；scp 写法的 clone 地址后面带着 ? 或 # 时也不写；测试把复核说「没钉住」的几处钉住。
- **第四遍清单第 5 步不过（K-081，基座行为，没修）**：worker 在问候那一轮用 {T}ask_user{T} 提了问、没人回答，第 2 步的判据又在标记文件一出现就停引擎，它接的第一件委派一直停在 waiting；Chief 名下这件没做完的委派有一个打开的必需等待，DS-Bot 把它当作「还有活动」，手动 New part 一直被拒（提示语是「等当前这一轮结束」）。现在第 2 步停引擎之前等第一件委派做完（A4.1，最多 120 秒，等不到只打注意）；探针超时带最后一次 new-part 的返回。诊断材料在 m26 的 {T}k081-diag/{T}。""".replace("{T}", BT)
REV = """合并前请过一次只读审查，那位审查者写到一半那一段会话就结束了，**没有写结论**（它的笔记和变异记录在 {BT}m26-clone-source-2026-12-11/reviews/{BT}，作者对它的说明在 reviews/README.md）。作者照它的笔记返修。

**返修之后的复核（返修之后另请的一位只读审查者，在 {BT}19465ef4{BT} 上）：通过；必改 1 条（六处占位没填，已补）、不阻塞 10 条（都处置了，提交 {BT}{L}{BT}；逐条的处置表见 m26 的 README「只读审查」）。** 它自己重跑了作者的 87 项变异（逐行一致），写了 33 项自己的变异（存活 6 项，都是「测试没钉住」的那几处；补测试之后在 {BT}{N}{BT} 上都变红）。""".replace("{BT}", BT).replace("{L}", L8).replace("{N}", N8)
TODO = """- clone 成功时 git 的输出原样收，远程地址 clone 成功时会不会回显地址没有实测（K-079）。
- K-081 是基座行为，没有修（也不该在插件里修）：worker 的提问没人回答、应用又在它干活中途被关掉时，Chief 的 New part 会被那句「等当前这一轮结束」一直拒着。记进了已知缺陷清单第二节。
- 开场判据（K-080）改了之后，为证的只有出问题那一遍会话文件的重判和整遍清单；没有收集到「人先说话、开场迟到」的真会话文件。复核第 9 条（角上的顺序比原来松）是有意的，拿一条测试钉住。
- 20 单元没有在 {BT}{L}{BT}、{BT}{N}{BT} 上重跑（脚本没动）。
- 清单里别的全机器口径的读数没动；patches/、reviews/、k081-diag/ 里有个人路径（用户名），不是凭证（K-055 同类）。
- 合并后的回测另记（m27）；合并后还要用公开仓库的地址把入库的验收清单另跑一遍（PLAN 里的未勾项）。""".replace("{BT}", BT).replace("{L}", L8).replace("{N}", N8)
s = s.replace("## 数（脚本和测试的最后一个提交是 {BT}fa85326b{BT}；第二批的数都是它的干净检出上的，作者做的）".replace("{BT}", BT),
              "## 数（脚本和测试的最后一个提交是 {BT}{N}{BT}；第五遍的数都是它的干净检出上的，作者做的）".replace("{BT}", BT).replace("{N}", N8))
for k, v in (("@@NUMBERS@@", NUM), ("@@REVIEW_BLOCK@@", REV), ("@@TODO@@", TODO)):
    assert s.count(k) == 1, (k, s.count(k))
    s = s.replace(k, v)
# 「改了什么」加两条（接在 K-080 那一条后面）
k080 = [l for l in s.splitlines() if l.startswith("- **重跑清单时又修的一处**")]
assert len(k080) == 1
s = s.replace(k080[0], k080[0] + "\n" + CH)
left = [l for l in s.splitlines() if "@@" in l]
assert left == ["| @@DOCS2@@ |"], left
io.open("/tmp/r38-run/pr-body.md", "w", encoding="utf-8").write(s)
print("ok", len(s.splitlines()))
