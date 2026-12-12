#!/usr/bin/env python3
"""第 41 轮的文档（PR #75 第一笔）：PR #74 的合并记录和合并后的回测；第 40 轮第五个提交的复查结果；m30 的 docs-r40f.py 用法行改正；截图入库。
要改的行从 SA（PR #74 的合并提交 51523a64）里取；数从 m31 的文件和 git 里读；幂等。
用法：docs-r40f.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "51523a64"       # PR #74 的合并提交；要改的行从它里面取
M28 = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"
M29 = "work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/"
M30 = "work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/"
DIRS = {"m28": M28, "m29": M29, "m30": M30}
EDITS, out = [], {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
def at(rev, p): return subprocess.check_output(["git", "-C", R, "show", rev + ":" + p]).decode("utf-8")
def line_at(rev, p, key):
    ls = [l for l in at(rev, p).split(NL) if key in l]
    assert len(ls) == 1, (rev, p, key, len(ls))
    return ls[0]
def line_with(s, key):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (key, len(ls))
    return ls[0]
def note(status, what):
    EDITS.append((status, what))
    if STRICT:
        assert status != "已有", ("第一遍就已是改完的样子：这一处没有真的改到，去看原文", what)
def fwd(s, pairs, what, path):
    for rev in (SA,):
        c = [at(rev, path).count(o) for o, _ in pairs]
        k = sum(1 for x in c if x == 1)
        assert k == 1, ("锚点对不上：在 " + rev + " 的 " + path + " 里，正好出现一次的旧文本有 " + str(k) + " 个（" + what + "）", c)
    for o, n in pairs:
        if s.count(o) == 1:
            assert o not in n, ("新文本里还含着旧文本，再跑一遍会又替换一次", what)
            note("已有" if o == n else "已改", what)
            return s.replace(o, n)
    n = pairs[-1][1]
    assert s.count(n) == 1, (what, [s.count(o) for o, _ in pairs], s.count(n))
    note("已有", what)
    return s
def fix(s, pairs, what):
    for o, n in pairs:
        assert s.count(o) == 1, (what, o[:24], s.count(o))
        s = s.replace(o, n)
    return s
def swap(s, path, key, final, what):
    return fwd(s, [(line_at(SA, path, key), final)], what, path)
def add_paras(s, paras, what):
    assert s.endswith(NL)
    note("新加", what)
    flat = []
    for p in paras:
        flat += [p, ""]
    return s + NL.join([""] + flat)
def reline(s, key, final, what):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (what, key, len(ls))
    if ls[0] == final:
        note("已有", what)
        return s
    note("已改", what)
    return s.replace(ls[0], final)
def insert_after(s, key, lines, what):
    if lines[0].split(NL)[0][:16] in s:
        note("已有", what)
        for l in lines:
            assert NL + l + NL in s, ("已经有了，但和这一版不一样", l[:30])
        return s
    ls = s.split(NL)
    idx = [i for i, l in enumerate(ls) if key in l]
    assert len(idx) == 1, (key, len(idx))
    for i, l in enumerate(lines):
        ls.insert(idx[0] + 1 + i, l)
    note("新加", what)
    return NL.join(ls)
def drop_line(s, key, what):
    """只从第一节（「## 二、」之前）里去掉这一行；第三节里留着档的同名行不动（第一次写完之后再干跑时，第一节里已经没有了）。"""
    head, sep, tail = s.partition("## 二、")
    assert sep, "找不到「## 二、」"
    ls = [l for l in head.split(NL) if l.startswith(key)]
    if not ls:
        note("已有", what)
        return s
    assert len(ls) == 1, (what, len(ls))
    note("已改", what)
    return head.replace(ls[0] + NL, "", 1) + sep + tail
def bump(hl, label, haves, want_):
    rs = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(rs) == 1, (label, len(rs))
    r = rs[0]
    for h in haves:
        if r.endswith("| %d |" % h):
            note("已改", "幻觉日志分类「%s」%d → %d" % (label, h, want_))
            return hl.replace(r, r[:-len("| %d |" % h)] + "| %d |" % want_)
    assert r.endswith("| %d |" % want_), r[-12:]
    note("已有", "幻觉日志分类「%s」%d" % (label, want_))
    return hl
def cited(para):
    """新段落里「（全文和任务书入 <目录> 的 reviews/a.md、b.md）」引的文件：返回 (目录, {文件名})。文件名和目录都要对（第 39 轮日志提交复查的不阻塞那条）。"""
    a = para.index("（全文和任务书入 ") + len("（全文和任务书入 ")
    which = para[a:para.index(" ", a)]
    a = para.index("reviews/", a) + len("reviews/")
    b = para.index("）。", a)
    return which, set(x.strip() for x in para[a:b].split("、"))
def check_cited(para, want_dir, want_names, what):
    which, names = cited(para)
    assert (which, names) == (want_dir, want_names), (what, which, names)
    for n in names:
        assert os.path.isfile(R + "/" + DIRS[which] + "reviews/" + n), ("复核文件不在", which, n)
def even_bold(text, what):
    for l in text.split(NL):
        assert l.count("**") % 2 == 0, (what, "加粗记号不成对", l[:40], l[-40:])


LP = "work/LOG.md"
HP = "docs/product/AI-HALLUCINATION-LOG.md"
PP = "work/p10-product-polish/PLAN.md"
AP = "docs/product/ACCEPTANCE.md"
RP = "docs-public/RELEASE-NOTES.md"
M31 = "work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/"
DIRS["m31"] = M31
import json
MC, SH, PM = "51523a64", "23f98d44", "c9c39f0e"      # PR #74 的合并提交、PR 的头、它之前的主线
def m31(p): return io.open(R + "/" + M31 + p, encoding="utf-8").read()
def para_after(s, key, para, what):
    """在含 key 的那一行后面空一行放一段（和 insert_after 不同：这里按整段判「已有」）。"""
    k = line_with(s, key)
    if (NL + para + NL) in s:
        note("已有", what)
        return s
    assert s.count(NL + k + NL) == 1, (what, s.count(NL + k + NL))
    note("新加", what)
    return s.replace(NL + k + NL, NL + k + NL + NL + para + NL, 1)
def line_after(s, key, new, what):
    """在含 key 的那一行后面紧跟着放一行（列表、表格里不空行）。"""
    k = line_with(s, key)
    if (NL + new + NL) in s:
        note("已有", what)
        return s
    assert s.count(NL + k + NL) == 1, (what, s.count(NL + k + NL))
    note("新加", what)
    return s.replace(NL + k + NL, NL + k + NL + new + NL, 1)
def para(s, key, final, what):
    """文件末尾一节里的某一段：没有就加在最后，有就换成 final。"""
    if NL + final + NL in s:
        note("已有", what)
        return s
    if (NL + key) in s:
        return reline(s, key, final, what)
    return add_paras(s, [final], what + "（新加）")
# ---------------- 数（都从 m31 的文件和 git 里读）
pt = m31("pytest.txt")
FULL = [l for l in pt.split(NL) if " passed" in l][-1].strip()
assert FULL.startswith("470 passed, 11 subtests passed in 218.41s (0:03:38)") and pt.rstrip(NL).endswith("pytest rc=0"), FULL
assert "pass=15 fail=0" in m31("model-check.txt") and m31("model-check.txt").rstrip(NL).endswith("model_check rc=0")
TG = m31("targeted.txt").strip()
assert TG.startswith("76 passed, 7 subtests passed in 5.49s"), TG
for f in ("verify-m30-six-step.out", "verify-m30-six-step-2.out"):
    assert m31(f).rstrip(NL).endswith("VERIFY RESULT: PASS"), f
PRJ = json.loads(m31("pr-merge.json"))
assert PRJ["state"] == "MERGED" and PRJ["mergedAt"] == "2026-12-12T11:17:34Z", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
TR = subprocess.check_output(["git", "-C", R, "rev-parse", MC + "^{tree}", SH + "^{tree}"]).decode("utf-8").split()
assert TR[0] == TR[1] and TR[0].startswith("782f37c5bf93"), TR
assert m31("accept-summary-9cb10cef.txt").startswith("repo: 9cb10cef")
NSHOT = sum(len(fs) for _, _, fs in os.walk(R + "/" + M31 + "shots"))
assert NSHOT == 20, NSHOT
assert io.open(R + "/" + M31 + "reviews/recheck40-4.md", encoding="utf-8").read().count(NL) == 49
for p in (LP, HP, PP, AP, RP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
K5 = "**处置（第五个提交）。**"
RC4 = ("这个提交请了复查（review-r40a，在 23f98d44 上；结论文件的修改时间是 06:16）：通过，阻塞 0 条、记录不阻塞 1 条（全文和任务书入 m31 的 reviews/recheck40-4.md、recheck40-4-prompt.md）。"
       "上一份 1 条阻塞、1 条不阻塞都落地：reviews/recheck-2.md 和 1bcc33eb 里的逐字节相同，这一轮的第三次复查在 reviews/recheck40-2.md，各处引用重新指向那一份；两处「哪个脚本做的」改准。"
       "它核过：19 个文件都在文档和 m30；入库的 verify-r40.sh（六步）在拷贝里重放 PASS，f 已改 8、新加 2、已有 0；两道自查有效（拿 8420f345 里的 mk30.py 查重复键能查出 recheck-2.md；REV_SHA 十个值逐个对应；把 reviews/recheck-2.md 换成 8420f345 那份之后干跑 mk30.py 断言触发；入库的 guard-30.sh 在拷贝里跑，输出和 tdd/guard-30.txt 相同）；"
       "build-40e.sh 里「目标路径在 HEAD 里有了就不放」试了五种情况，该拒的三种都拒；幻觉日志 230 条、分类合计 230；m30 73 个文件、SHA256SUMS 72 行；verify-4.out、guards-4.txt 和原件逐字节相同。"
       "不阻塞的 1 条：m30 的 patches/docs-r40f.py 第 4 行的用法写成了「用法：docs-r40e.py」——第 41 轮改正（见下一节）。它没核的：23f98d44 自己的全量和清单、PR 正文、review-r39c 自己留下的原件、verify-4.out 和 guards-4.txt 是在哪个检出上出的。")
even_bold(RC4, "RC4")
log = reline(log, K5, fix(line_at(SA, LP, K5), [("这个提交请了复查，结果记在 PR #74 正文里。", RC4)], "LOG 处置（第五个提交）那一段"), "LOG 第 40 轮 处置（第五个提交）（补上复查结果）")
check_cited(line_with(log, K5), "m31", {"recheck40-4.md", "recheck40-4-prompt.md"}, "第五个提交的复查引的文件")
MERGE = ("**合并（PR #74；作者）。** 合并提交 51523a64（06:17:34；父提交 c9c39f0e 和 23f98d44；树和 23f98d44 的相同，782f37c5bf93）。"
         "合并之后在它的干净检出上回测（证据 m31）：定向（clone_source_test.py 加三个文档守卫）" + TG + "；全量 " + FULL + "（退出码 0）；model_check pass=15 fail=0；m30 入库的 verify-r40.sh（六步）PASS，m30 逐字节重出（99 行、73 个文件）；m1、m26 到 m30 六个证据目录 sha256sum -c 都是 rc=0。"
         "主工作区仍停在 1f3f874c：另一个会话的暂存区里还是那 10 个文件，ff-main.py 按规矩停着。")
even_bold(MERGE, "MERGE")
log = para_after(log, K5, MERGE, "LOG 第 40 轮 合并一段")
H41 = "## 2026-12-12 第 41 轮：PR #74 的合并记录、合并后的回测和截图入库（PR #75；证据 m31）"
L_IN = "**入库（作者）。** "
IN = (L_IN + "m31 收四样：PR #74 的合并记录（merge.txt，mk31.py 用 git 和 gh pr view 的输出生成）；合并后回测的输出（targeted.txt、pytest.txt、model-check.txt、verify-m30-six-step.out、driver.out）；"
       "第五个提交（23f98d44）的复查结论和任务书（reviews/recheck40-4.md、recheck40-4-prompt.md；放之前先查目标路径在 HEAD 和工作区里都没有）；第 40 轮验收清单在 9cb10cef 上那一遍留下的 20 张界面截图（shots/）。"
       "入库的脚本是 build-41.sh，这一页由 mk31.py 重出；reviews/ 和 shots/ 的每个文件记了入库时的 sha256 前 16 位，重出时逐个核对。")
L_SHOT = "**截图（作者逐张亲眼核对过的；"
SHOT = (L_SHOT + "m31 的 README 第 3 节有逐张的说明）。** 20 张，都是第 40 轮验收清单在 9cb10cef 上那一遍留下的。"
        "干净安装实走 3 张：没有模型的第一屏（左栏只有 Chief，还没有「SuperAgent 记账」）、带着 key 启动后的第一屏（左栏多了「SuperAgent 记账」，Chief 请选模型）、Chief 的开场。"
        "演示 4 张：开场、新建 Recorder-A 的设置窗、群里派活到拿到结果、卸载之后（左栏没有「SuperAgent 记账」了，Chief 和群还在）。"
        "崩溃恢复 4 张：引擎被停之前（TEAM_TOOLS 在干活）、被停之后的整屏提示「The local engine stopped」、回来之后没做完的派活停在「Paused delegation」卡片上等人点 Continue、点了之后 TEAM_TOOLS 回报两个任务都收工。"
        "故障注入 3 张：网关停了（「Could not reach the model service.」加 Retry）、网关回来点 Retry 回 PONG、key 错（「LiteLLM (local) refused this request (400). No connected db.」——看不出是 key 的问题，K-030 记着，健康检查会点明）。"
        "界面核对 3 张：Agent presets、Plugins 里的 SuperAgent 开关、Bot 的 preset 下拉。"
        "空闲时 3 张：TEAM_TOOLS 干活时的「On it…」、Chief 把活派给空闲的 TEAM_TOOLS、干完之后角标变回绿点。"
        "我们加在界面上的只有两处——左栏「SuperAgent 记账」和设置里 Plugins 的 SuperAgent 开关；其余都是 DS-Bot 自己的界面。尺寸：界面核对 3 张 1319×859，其余 17 张 1320×860。")
L_FIX = "**改掉的一处（第五个提交复查的不阻塞那条）。** "
FIX = (L_FIX + "m30 的 patches/docs-r40f.py 第 4 行的用法写成「用法：docs-r40e.py」：拼脚本时头一段是从 docs-r40e.py 取的，只换了说明的两行。照「第三个提交只改了它的说明」的先例就地改正一个词；"
       "m30 的 README（文件表里写明）和 SHA256SUMS 重出；核对脚本 verify-r40.sh（六步）在改正之后那一笔的干净检出上重跑 PASS（m31 的 verify-m30-six-step-2.out）。记成 H-231。")
L_OLD = "**第 39 轮留下的那条不阻塞（docs-r39f.py 的自查只核文件名、不核目录）。** "
OLD = (L_OLD + "第 40 轮已经收掉：从 docs-r40a.py 起有 cited()/check_cited()，新写的段落里「（全文和任务书入 mNN 的 reviews/a.md、b.md）」引的目录和文件名都核、文件也都要在；"
       "docs-r40f.py 里对第 39 轮那份、第三次、第四次复查引的三处各核一遍，这个提交的 docs-r41a.py 又核一处（第五个提交的复查）。第 39 轮那份旧脚本没有改。")
L_ERR = "**又出的错（第 40 轮收尾清理的时候；这一次提交之前自己查出来）。** "
ERR = (L_ERR + "收尾清理时删了 /tmp/r39-run/postmerge40b/verify2/——那是 m30 入库的 docs-r40d.py 重放时要读的原件（三步版核对脚本自己写的 verify.out）。改正 docs-r40f.py 的用法行之后，在那一笔的干净检出上重跑 m30 的核对脚本，d 这一步 FileNotFoundError，整遍报了一次假的 FAIL（文档没有被改坏）。"
       "处置：库里 m30 的 verify-2.out 是那一遍驱动标准输出的原样拷贝，和脚本自己写的 verify.out 是同一批行（每一行都是 echo 经 tee 同时写两处的），从它恢复 verify2/verify.out；恢复之后重跑，六个文档和提交里的逐字节相同。"
       "防再犯：清理之前先对一遍——m31 的 patches/cleanup-guard.sh 列出证据页的脚本引用了哪些 /tmp 路径、哪些已经不在；「不在了」的每一行都要确认没有脚本在重放时要读它。记成 H-232（工具误用）。"
       "连带的一条：这些原件只存在 /tmp 下，机器重启就都没了——入库的文档脚本到时候重放不了。从这一轮起，每轮收尾把 /tmp/r39-run、/tmp/r41-run 打包一份到家目录（~/bot-run-archive/）；要不要让它们常驻在家目录，下一轮定（PLAN 里记着）。")
L_REV = "**只读审查（review-r41a，在第一笔上）。** "
REV = L_REV + "还没有请；请了之后补在这里。"
for x in (IN, SHOT, FIX, OLD, ERR, REV):
    even_bold(x, x[:10])
if H41 not in log:
    assert log.rstrip(NL).endswith(MERGE), "LOG 的最后一段不是「合并」"
    log = add_paras(log, [H41, IN, SHOT, FIX, ERR, OLD, REV], "LOG 第 41 轮一节")
else:
    log = reline(log, H41, H41, "LOG 第 41 轮的标题")
    log = reline(log, L_IN, IN, "LOG 第 41 轮 入库")
    log = reline(log, L_SHOT, SHOT, "LOG 第 41 轮 截图")
    log = reline(log, L_FIX, FIX, "LOG 第 41 轮 改掉的一处")
    log = reline(log, L_ERR, ERR, "LOG 第 41 轮 又出的错")
    log = reline(log, L_OLD, OLD, "LOG 第 41 轮 第 39 轮留下的那条")
    log = reline(log, L_REV, REV, "LOG 第 41 轮 只读审查")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
VK = "> **版本行**"
H231 = ("| H-231 | 第 40 轮第五个提交的复查指出（review-r40a，在 23f98d44 上） | 事实记错 | m30 的 patches/docs-r40f.py 第 4 行的用法写成「用法：docs-r40e.py」——拼这个脚本时头一段是从 docs-r40e.py 取的，只换了说明的两行，用法那一行没换；README 和核对脚本调用的都是 docs-r40f.py "
        "| 拼新脚本时只改了想改的行，没有通读拼出来的那一段 | 只读审查者：对 README 和核对脚本里实际调用的文件名 "
        "| 第 41 轮：就地改正一个词，m30 的 README 和 SHA256SUMS 重出，核对脚本重跑 PASS "
        "| work/LOG.md 第 41 轮「改掉的一处」；m31 的 reviews/recheck40-4.md |")
assert H231.count("|") == 9, H231.count("|")
if "| H-231 |" not in hl:
    hl = insert_after(hl, "| H-230 |", [H231], "H-231")
else:
    hl = reline(hl, "| H-231 |", H231, "H-231")
H232 = ("| H-232 | 第 41 轮第一笔提交之前自己发现（作者） | 工具误用 | 第 40 轮收尾清理时把 /tmp/r39-run/postmerge40b/verify2/ 当成核对脚本的草稿目录删了——那是 m30 入库的 docs-r40d.py 重放时要读的原件（三步版核对脚本自己写的 verify.out）。改正 docs-r40f.py 的用法行之后在干净检出上重跑 m30 的核对脚本，d 这一步 FileNotFoundError，整遍报了一次假的 FAIL "
        "| 清理时只看了目录名像草稿（verify2/），没有对一遍入库的脚本还引用哪些路径 | 自己重跑核对脚本时（FileNotFoundError） "
        "| 从库里 m30 的 verify-2.out（同一批行的原样拷贝）恢复；恢复之后重跑，六个文档和提交里的逐字节相同。防再犯：m31 的 patches/cleanup-guard.sh，清理之前先对一遍；每轮收尾把 /tmp 下的运行目录打包到家目录 "
        "| work/LOG.md 第 41 轮「又出的错」；m31 的 verify-m30-six-step-2.out |")
assert H232.count("|") == 9, H232.count("|")
if "| H-232 |" not in hl:
    hl = insert_after(hl, "| H-231 |", [H232], "H-232")
else:
    hl = reline(hl, "| H-232 |", H232, "H-232")
hl = bump(hl, "事实记错", (39,), 40)
hl = bump(hl, "工具误用", (79,), 80)
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("第四次复查之后两条；", "第四次复查之后两条，第五个提交的复查之后一条，写第 41 轮第一笔时一条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 232, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
plan = reline(plan, "主工作区快进到 ", fix(line_at(SA, PP, "主工作区快进到 "), [
    ("主工作区快进到 " + T("c9c39f0e") + "（PR #73 合并之后；", "主工作区快进到 " + T(MC) + "（PR #74 合并之后，之前的目标是 " + T("c9c39f0e") + "；")], "PLAN 快进一行"), "PLAN 主工作区快进的目标（51523a64）")
K40 = "第 40 轮的收尾"
plan = reline(plan, K40, fix(line_at(SA, PP, K40), [
    ("第五个提交的复查结果记在 PR #74 正文里。", "第五个提交的复查通过（review-r40a，在 23f98d44 上：阻塞 0 条、不阻塞 1 条）；PR #74 合并（51523a64），合并后在它的干净检出上全量 " + FULL.split(" in ")[0] + "、model_check 15/0、入库的核对脚本 PASS（证据 m31）。")],
    "PLAN 第 40 轮的收尾一行"), "PLAN 第 40 轮的收尾一行")
PL41 = ("- [x] 第 41 轮：PR #74 的合并记录、合并后的回测（合并提交 51523a64 的干净检出上：全量 470 passed、model_check 15/0、入库的核对脚本 PASS）和第 40 轮验收清单留下的 20 张界面截图入库（证据 m31）；"
        "m30 的 docs-r40f.py 的用法行改正；只读审查：还没有请，请了之后补在这里。")
if (NL + "- [x] 第 41 轮：") in plan:
    plan = reline(plan, "- [x] 第 41 轮：", PL41, "PLAN 第 41 轮一行")
else:
    plan = line_after(plan, K40, PL41, "PLAN 第 41 轮一行")
PLA = "- [ ] 运行目录归档：入库的文档脚本重放时要读的原件只在 /tmp/r39-run、/tmp/r41-run 下，机器重启就没了。第 41 轮起每轮收尾打包一份到 ~/bot-run-archive/（第 41 轮这一份在收尾时打）；要不要让原件常驻在家目录，下一轮定。归我们。"
if (NL + "- [ ] 运行目录归档：") in plan:
    plan = reline(plan, "- [ ] 运行目录归档：", PLA, "PLAN 运行目录归档一行")
else:
    plan = line_after(plan, "- [x] 第 41 轮：", PLA, "PLAN 运行目录归档一行")
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
acc = reline(acc, "整遍跑过的", fix(line_at(SA, AP, "整遍跑过的六次是"), [
    ("470 条全过（最后一次整遍跑过的是 " + T("bf8fbe82") + "，见下；", "470 条全过（最后一次整遍跑过的是 " + T(MC) + "，见下；"),
    ("整遍跑过的六次是：" + T("bf8fbe82") + "（PR #74 的第二个提交", "整遍跑过的七次是：" + T(MC) + "（PR #74 的合并提交，在它的干净检出上；树和 " + T(SH) + " 的相同）：" + FULL + "（" + T(M31 + "pytest.txt") + "）；" + T("bf8fbe82") + "（PR #74 的第二个提交")],
    "ACCEPTANCE pytest 行"), "ACCEPTANCE pytest 行（最后一次整遍跑过的是 51523a64）")
M31ROW = ("| " + T("m31-post-merge-74-2026-12-12") + " | PR #74 合并后的回测（在合并提交 51523a64 的干净检出上；定向、全量、model_check、m30 的核对脚本）；第五个提交的复查结论入 m31；第 40 轮验收清单在 9cb10cef 上留下的 20 张界面截图"
          " | 0.4.7（repo 51523a64） |")
assert M31ROW.count("|") == 4, M31ROW.count("|")
K30R = T("m30-clone-failure-2026-12-12") + " | K-085（"
if (NL + M31ROW + NL) in acc:
    note("已有", "ACCEPTANCE §4 加 m31 行")
elif (NL + T("m31-post-merge-74-2026-12-12") + " |") in acc:
    acc = reline(acc, T("m31-post-merge-74-2026-12-12") + " |", M31ROW, "ACCEPTANCE §4 加 m31 行")
else:
    acc = line_after(acc, K30R, M31ROW, "ACCEPTANCE §4 加 m31 行")
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
KEV = "- **证据**：" + T("work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/")
NEW = ("- **合并**：PR #74 的合并提交是 " + T(MC) + "（2026-12-12 06:17）；合并之后在它的干净检出上回测：全量 " + FULL + "、model_check pass=15 fail=0、m30 入库的核对脚本（六步）PASS、定向 " + TG +
       "（" + T("work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/") + "）。")
KNEW = "- **合并**：PR #74 的合并提交是"
if (NL + NEW + NL) in rn:
    note("已有", "更新说明「合并」一条")
elif KNEW in rn:
    rn = reline(rn, KNEW, NEW, "更新说明「合并」一条")
else:
    rn = line_after(rn, KEV, NEW, "更新说明「合并」一条")
rn = reline(rn, "- **作者的更正**：写变异驱动时", fix(line_at(SA, RP, "- **作者的更正**：写变异驱动时"), [
    ("现在共 224 条。", "第 40 轮后来又记了 H-225 到 H-231，加上第 41 轮第一笔的 H-232，现在共 232 条。")], "作者的更正"), "更新说明 作者的更正（条数）")
KRV = "- **只读审查**：第一笔（" + T("9cb10cef") + "，review-r40a）"
rn = reline(rn, KRV, fix(line_at(SA, RP, KRV), [
    ("，第三个提交处置；它的复查见 PR #74 正文。", "，第三个提交处置；第三个提交（" + T("1bcc33eb") + "）、第四个提交（" + T("8420f345") + "）的复查也都不通过（各 1 条阻塞；m30 的 " + T("reviews/recheck40-2.md") + "、" + T("reviews/recheck40-3.md") +
     "），第四、第五个提交处置；第五个提交（" + T(SH) + "）的复查通过：阻塞 0 条、不阻塞 1 条（m31 的 " + T("reviews/recheck40-4.md") + "）。")], "只读审查"), "更新说明 只读审查一条（补全）")
out[RP] = rn

for p, s in out.items():
    o = rd(p)
    print("%s %+d 行；内容%s" % (p, s.count(NL) - o.count(NL), "变了" if s != o else "没变"))
    assert not re.search("@@[A-Z_0-9]+@@", s), p
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
for st, what in EDITS:
    print("  %s  %s" % (st, what))
print("%s %d 个文件；已改 %d、新加 %d、已有 %d" % ("已写" if WRITE else "干跑", len(out),
      sum(1 for s, _ in EDITS if s == "已改"), sum(1 for s, _ in EDITS if s == "新加"), sum(1 for s, _ in EDITS if s == "已有")))
