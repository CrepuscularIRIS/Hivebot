#!/usr/bin/env python3
"""m34（第 43 轮，K-083）的入库和这一页的 README：验收清单第 7 步的 goto_team 在成员 Bot 正好叫「Team」时点错页——同一个 home 上改前、改后各实走一遍，
界面上真跑第 7 步的改前、改后输出，改法的可重放核对，变异实跑，全量 pytest。数都从输出文件和 git 里读。用法：mk34.py <检出> [--write]"""
import hashlib, io, json, os, re, shutil, subprocess, sys, tempfile
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96); FENCE = BT * 3; NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m34-k083-2026-12-12/"
D = ROOT + "/" + E
Q = "/tmp/r43-run/"; K = Q + "k083/"; O = K + "out/"; R39 = "/tmp/r39-run/keep/"
M2 = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/"
FP = M2 + "scripts/gui-footprint-check.sh"
FS = M2 + "SHA256SUMS"
BASE, MC1, TESTC, FIX, FOUR, SIX = "80aeb909", "e010848e", "faa6dbdf", "ae0bedae", "a695af73", "a8f2b8ca"      # 改之前的主线、第一个提交（实走时被测的脚本）、第二个提交、第三个提交（改法）、第四个提交（这一页的第一版）
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def blob(rev, p): return subprocess.check_output(["git", "-C", ROOT, "show", rev + ":" + p])
def sha(b): return hashlib.sha256(b).hexdigest()
def sha16(p): return sha(open(p, "rb").read())[:16]
def rd(p): return io.open(p, encoding="utf-8").read()
def lines(p): return rd(p).rstrip(NL).split(NL)
def only(ls, pre):
    x = [l for l in ls if l.startswith(pre)]
    assert len(x) == 1, (pre, len(x))
    return x[0]
SRC = [("home-fresh-boot.txt", O + "fresh-boot.txt"),
       ("case3/before-run.out", O + "case3-before/run.out"), ("case3/before-c1.png", O + "case3-before/c1.png"), ("case3/before-c2.png", O + "case3-before/c2.png"), ("case3/before-c3.png", O + "case3-before/c3.png"),
       ("case3/after-run.out", O + "case3-after/run.out"), ("case3/after-c1.png", O + "case3-after/c1.png"), ("case3/after-c2.png", O + "case3-after/c2.png"), ("case3/after-c3.png", O + "case3-after/c3.png"),
       ("footprint/before-run.out", O + "footprint-before/run.out"), ("footprint/after-run.out", O + "footprint-after/run.out"), ("footprint/after-03-bot-preset-dropdown.png", O + "footprint-after/shots/03-bot-preset-dropdown.png"),
       ("mut/mut-0.txt", O + "mut/mut-0.txt"), ("mut/mut-1.txt", O + "mut/mut-1.txt"), ("mut/mut-2.txt", O + "mut/mut-2.txt"), ("mut/mut-3.txt", O + "mut/mut-3.txt"), ("mut/mut-4.txt", O + "mut/mut-4.txt"), ("mut/mut-5.txt", O + "mut/mut-5.txt"), ("mut/mut-6.txt", O + "mut/mut-6.txt"),
       ("mut/mut-4-first.txt", O + "mut/mut-4-first.txt"), ("mut/red.txt", O + "mut/red.txt"), ("mut/mut-run.txt", O + "mut/mut-run.txt"), ("mut/mut-5-first.txt", O + "mut/mut-5-first.txt"),
       ("early/mut-0.txt", O + "early/mut-0.txt"), ("early/mut-1.txt", O + "early/mut-1.txt"), ("early/mut-2.txt", O + "early/mut-2.txt"), ("early/mut-3.txt", O + "early/mut-3.txt"), ("early/probe-leftover.out", O + "early/probe-leftover.out"),
       ("early/mut.sh", O + "early/mut.sh"), ("early/mut1.sh", O + "early/mut1.sh"), ("early/mut1.py", O + "early/mut1.py"), ("early/probe-leftover.sh", O + "early/probe-leftover.sh"),
       ("pytest-full.txt", O + "pytest-full.txt"),
       ("reviews/review43-1.md", R39 + "review43-1.md"), ("reviews/review43-1-prompt.md", Q + "review43-1-prompt.md"),
       ("reviews/review43-2.md", R39 + "review43-2.md"), ("reviews/review43-2-prompt.md", Q + "review43-2-prompt.md"),
       ("scripts/k083-case3.sh", K + "k083-case3.sh"), ("scripts/mut-k083c.py", K + "mut-k083c.py"), ("scripts/mut4-first.py", K + "mut4-first.py"), ("scripts/red-again.py", K + "red-again.py"), ("scripts/mut5-first.py", K + "mut5-first.py"),
       ("patches/mk34.py", Q + "mk34.py"), ("patches/build-44.sh", Q + "build-44.sh"), ("patches/verify-r34.sh", Q + "verify-r34.sh"),
       ("patches/docs-r43b.py", Q + "docs-r43b.py"), ("patches/msg-r43b.txt", Q + "msg-r43b.txt"), ("patches/patch-k083.py", K + "patch-k083.py"),
       ("patches/build-45.sh", Q + "build-45.sh"), ("patches/verify-r35.sh", Q + "verify-r35.sh"), ("patches/docs-r43c.py", Q + "docs-r43c.py"), ("patches/msg-r43c.txt", Q + "msg-r43c.txt"),
       ("patches/patch-r43a.py", K + "patch-r43a.py"),
       ("patches/build-46.sh", Q + "build-46.sh"), ("patches/verify-r36.sh", Q + "verify-r36.sh"), ("patches/docs-r43d.py", Q + "docs-r43d.py"), ("patches/msg-r43d.txt", Q + "msg-r43d.txt")]
REV = {"review43-1.md": "只读审查的结论（review-r43a，在 a695af73 上）", "review43-1-prompt.md": "它的任务书",
       "review43-2.md": "复查的结论（同一位审查者，在 a8f2b8ca 上，只核第五个提交）", "review43-2-prompt.md": "复查的任务书"}
REV_SHA = {"review43-1.md": "2d8be5839fa431f8", "review43-1-prompt.md": "1b615f974d6c5772", "review43-2.md": "8b98537bf36bbecf", "review43-2-prompt.md": "989c81a8569f5c67"}
REV_SRC = {"review43-1.md": R39 + "review43-1.md", "review43-1-prompt.md": Q + "review43-1-prompt.md", "review43-2.md": R39 + "review43-2.md", "review43-2-prompt.md": Q + "review43-2-prompt.md"}
REV_MTIME = {"review43-1.md": "13:19:58", "review43-1-prompt.md": "12:52:20", "review43-2.md": "14:08:13", "review43-2-prompt.md": "13:51:17"}
RL2 = rd(R39 + "review43-2.md").count(NL)
assert RL2 == 79 and rd(R39 + "review43-2.md").startswith("通过；阻塞 0 条、不阻塞 6 条。"), RL2      # 复查结论原件的行数和第一行
DESC = {"mk34.py": "入库和写这一页", "build-44.sh": "第四个提交的入库脚本（m34 重出、改法可重放的核对、六个文档从 ae0bedae 重放、暂存、守卫、清单；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
        "verify-r34.sh": "核对第四个提交的文档脚本：从 ae0bedae 按入库的顺序重放，六个文档要和提交里的逐字节相同（只适用于 a695af73 那个提交；之后的提交用 verify-r35.sh）", "docs-r43b.py": "第四个提交的文档脚本", "msg-r43b.txt": "第四个提交的提交说明",
        "build-45.sh": "第五个提交的入库脚本（和 build-44.sh 同一个顺序，在 a695af73 上跑；提交之前先核对那一段同样取自 m33 入库的 build-43.sh）", "verify-r35.sh": "核对第五个提交的文档脚本：六个文档先从 ae0bedae 重放 docs-r43b.py、再重放 docs-r43c.py，要和提交里的逐字节相同（只适用于 a8f2b8ca 那个提交）", "docs-r43c.py": "第五个提交的文档脚本", "msg-r43c.txt": "第五个提交的提交说明",
        "patch-r43a.py": "第五个提交里判据脚本的注释和测试的改法记录（每处旧文本要求正好出现一次；第六个提交把「已有」改成认新文本——第一版每重跑一遍就多一个分支和三条重复定义的测试，复查指出。入库脚本里在 a695af73 的四个文件上跑两遍核对：第一遍 8 处已改、第二遍 8 处已有，四个文件和提交里的逐字节相同）",
        "build-46.sh": "第六个提交的入库脚本（在 a8f2b8ca 上跑；docs-r43b.py 对着 a695af73 的 m34、docs-r43c.py 对着 a8f2b8ca 的 m34，再重出 m34、跑 docs-r43d.py；提交之前先核对那一段同样取自 m33 入库的 build-43.sh）",
        "verify-r36.sh": "核对第六个提交的文档脚本：六个文档退回 ae0bedae，按入库的顺序重放三个文档脚本（m34 分别对着 a695af73、a8f2b8ca 和提交里的那一份），要和提交里的逐字节相同",
        "docs-r43d.py": "第六个提交的文档脚本", "msg-r43d.txt": "第六个提交的提交说明",
        "patch-k083.py": "判据脚本三处改法的记录（每处旧文本要求正好出现一次，再跑一次都是「已有」；在 80aeb909 的那一份上跑一遍，得到的就是现在这一份）"}
# ---------------- git 里的事实
assert sorted(git("diff", "--name-only", BASE, FIX, "--", "scripts", "app").split(NL)) == ["scripts/tests/page_wait_test.py", "scripts/tests/ui_footprint_goto_team_test.py"], "scripts/ 里动的不是只有这两个测试文件，或者 app/ 动了"
assert sorted(git("diff", "--name-only", BASE, FIX, "--", M2.rstrip("/")).split(NL)) == sorted([FS, FP]), "m2 里动的应该只有清单和那一份脚本"
assert git("rev-parse", "--short", FIX + "~1") == TESTC and git("rev-parse", "--short", TESTC + "~1") == MC1 and git("rev-parse", "--short", MC1 + "~1") == BASE
OLD, NEW = blob(BASE, FP), blob(FIX, FP)
assert blob(MC1, FP) == OLD and blob(TESTC, FP) == OLD, "改之前的三份里脚本应该相同"
SUMROW = only(blob(FIX, FS).decode("utf-8").split(NL), "./scripts/gui-footprint-check.sh") if False else [l for l in blob(FIX, FS).decode("utf-8").split(NL) if l.endswith("  ./scripts/gui-footprint-check.sh")][0]
assert SUMROW.split("  ")[0] == sha(NEW) and SUMROW.split("  ")[0] != sha(OLD), "m2 的 SHA256SUMS 里那一行没有跟着改"
SOLD, SNEW = sha(OLD)[:16], sha(NEW)[:16]
CUR = open(ROOT + "/" + FP, "rb").read(); SCUR = sha(CUR)[:16]      # 现在这一份（第五个提交只改了注释）
WSUM = [l for l in rd(ROOT + "/" + FS).split(NL) if l.endswith("  ./scripts/gui-footprint-check.sh")][0]
assert WSUM.split("  ")[0] == sha(CUR) and WSUM != SUMROW, "m2 的 SHA256SUMS（这一份检出里的）要和现在这一份脚本对得上，也和第三个提交里那一行不同"
def seg(b): return re.search(rb"goto_team\(\) \{.*?\n\}\n", b, re.S).group(0)
assert seg(OLD) != seg(NEW)
GOLD, GNEW = sha(seg(OLD))[:16], sha(seg(NEW))[:16]
# 改法可重放：在 80aeb909 的那一份上跑 patch-k083.py，得到的就是现在这一份（第六个提交之前这句注释写的是「ae0bedae 的那一份」，复查 review43-2 指出没跟上）
with tempfile.TemporaryDirectory(prefix="m34-replay-") as d:
    t = d + "/gui-footprint-check.sh"
    io.open(t, "wb").write(OLD)
    rp = subprocess.run(["python3", K + "patch-k083.py", t], capture_output=True, text=True)
    REPLAY = rp.returncode == 0 and open(t, "rb").read() == CUR
assert REPLAY, (rp.returncode, rp.stdout, rp.stderr)
# 第五个提交的改法记录可重放、可重跑（复查 review43-2 的不阻塞 2 之后）：在 a695af73 的四个文件上跑 patch-r43a.py 两遍——
#   第一遍 7 处「已改」，四个文件和现在这一份逐字节相同；第二遍 7 处「已有」，文件不再变
TPATH = "scripts/tests/ui_footprint_goto_team_test.py"
FOURA = (FP, FS, TPATH)
with tempfile.TemporaryDirectory(prefix="m34-replay-a-") as d:
    for rel in FOURA + (E + "patches/patch-k083.py",):
        os.makedirs(os.path.dirname(d + "/" + rel), exist_ok=True)
        io.open(d + "/" + rel, "wb").write(blob(FOUR, rel))
    same_now = lambda: all(open(d + "/" + rel, "rb").read() == open(ROOT + "/" + rel, "rb").read() for rel in FOURA) and open(d + "/" + E + "patches/patch-k083.py", "rb").read() == open(K + "patch-k083.py", "rb").read()
    r1 = subprocess.run(["python3", K + "patch-r43a.py", d, d + "/" + E + "patches/patch-k083.py"], capture_output=True, text=True)
    same1 = same_now()
    r2 = subprocess.run(["python3", K + "patch-r43a.py", d, d + "/" + E + "patches/patch-k083.py"], capture_output=True, text=True)
    REPLAY_A = (r1.returncode == 0 and r2.returncode == 0 and r1.stdout.count("已改  ") == 8 and r1.stdout.count("已有  ") == 0
                and r2.stdout.count("已有  ") == 8 and r2.stdout.count("已改  ") == 0 and same1 and same_now())
assert REPLAY_A, (r1.stdout, r2.stdout, same1)
# ---------------- 实走：同一个 home、改前改后各一遍
FBRES = only(lines(O + "fresh-boot.txt"), "RESULT: ")
assert FBRES.startswith("RESULT: PASS on DS-Bot 0.4.7") and ("repo " + MC1) in FBRES, FBRES
def case3(tag):
    ls = lines(O + "case3-" + tag + "/run.out")
    base = [l for l in ls if "base: DS-Bot" in l][0]
    repo = re.search(r"repo ([0-9a-f]{8})；", base).group(1); ver = re.search(r"DS-Bot ([0-9.]+)（", base).group(1)
    g = re.search(r"sha256 前 16 位：([0-9a-f]{16})", ls[1]).group(1)
    rows = []
    nxt = {"c1": "c2", "c2": "c3"}
    for c in ("c1", "c2", "c3"):
        rc = only(ls, "goto." + c + " ").split("rc=")[1]
        jb = json.loads(only(ls, "before." + c + " ")[len("before." + c + " "):]); ja = json.loads(only(ls, "after." + c + " ")[len("after." + c + " "):])
        jn = json.loads(only(ls, "before." + nxt[c] + " ")[len("before." + nxt[c] + " "):]) if c in nxt else None
        # 调用之后停在哪儿：左栏标成当前页的是 Team 时，内容区的小节画出来的是「Main Bots」就是 Team 页、是「Agent preset」就是「Team」这个 Bot 的详情页；
        #   c1 那一条读数正好读在页面切换的中途（只画出了标题 Team），要看紧跟着的下一条读数（调用 c2 之前的）才看全
        if "Main Bots" in ja["heads"]: kind = "Team 页"
        elif "Agent preset" in ja["heads"]: kind = "「Team」这个 Bot 的详情页"
        elif ja["heads"] == ["Team"] and jn is not None and "Agent preset" in jn["heads"] and jn["page"] == ja["page"]: kind = "「Team」这个 Bot 的详情页（这一条读数读在切换的中途，只画出了标题；下一条读数才看全）"
        else: kind = "?"
        rows.append((c, rc, jb["page"], ja["page"], kind))
    return dict(repo=repo, ver=ver, g=g, rows=rows, again=len([l for l in ls if "这一遍不再建" in l]), t0=ls[0][1:9], t1=ls[-1][1:9], members=[l for l in ls if " home 里的成员：" in l][0].split("成员：", 1)[1])
B, A = case3("before"), case3("after")
assert B["repo"] == MC1 and A["repo"] == TESTC and B["ver"] == A["ver"] == "0.4.7"      # 改后那一遍是在工作区里跑的：检出停在 faa6dbdf，带着没提交的改法（下面核对那一段和 ae0bedae 里的相同）
def segnc(b): return b"\n".join(l for l in seg(b).split(b"\n") if not l.lstrip().startswith(b"#"))      # 段里去掉注释行
SCSEG = sha(seg(CUR))[:16]
assert B["g"] == GOLD and A["g"] == GNEW and segnc(CUR) == segnc(NEW) and seg(CUR) != seg(NEW), (B["g"], A["g"], GOLD, GNEW, SCSEG)      # 第五个提交只改 goto_team 里的注释（一行拆成两行）：代码没变，段本身变了
assert B["members"] == A["members"] == "Chief Team TeamTools" and B["again"] == 1 and A["again"] == 1
assert [r[1] for r in B["rows"]] == ["0", "0", "0"] and [r[1] for r in A["rows"]] == ["0", "0", "0"]
assert [r[4] for r in B["rows"]] == ["「Team」这个 Bot 的详情页（这一条读数读在切换的中途，只画出了标题；下一条读数才看全）", "Team 页", "「Team」这个 Bot 的详情页"] and [r[4] for r in A["rows"]] == ["Team 页", "Team 页", "Team 页"], (B["rows"], A["rows"])
assert [r[3] for r in B["rows"]] == ["Team", "Team", "Team"] and [r[3] for r in A["rows"]] == ["Team", "Team", "Team"]
assert [r[2] for r in B["rows"]] == ["Overview", "Team", "Overview"] and [r[2] for r in A["rows"]] == ["Overview", "Team", "Overview"]
assert (B["t0"], B["t1"], A["t0"], A["t1"]) == ("12:15:01", "12:15:27", "12:15:52", "12:16:18")
def cands(tag, c): return json.loads(only(lines(O + "case3-" + tag + "/run.out"), "cands." + c + " ")[len("cands." + c + " "):])
CB1 = cands("before", "c1")["c"]
assert [x["zone"] for x in CB1] == ["sidebar", "dialog-left", "dialog-content"] and (CB1[2]["x"], CB1[2]["y"], CB1[2]["lines"]) == (657, 174, ["Team", "glm-5.3-flash"]) and (CB1[1]["x"], CB1[1]["y"]) == (121, 322), CB1
# ---------------- 界面上真跑第 7 步
def fp(tag):
    ls = lines(O + "footprint-" + tag + "/run.out")
    r3j = [l for l in ls if l.startswith("R3 {")]
    return dict(r1=only(ls, "R1 OK: "), r2=only(ls, "R2 OK: "), r3=only([l for l in ls if l.startswith("R3 FAIL") or l.startswith("R3 OK")], "R3 "), r3j=(r3j[0] if r3j else None),
                res=only(ls, "RESULT: "), end=only(ls, "footprint(" + tag + ") rc="), note=[l for l in ls if l.startswith("注意")])
FB_, FA_ = fp("before"), fp("after")
assert FB_["res"] == "RESULT: FAIL" and FB_["end"] == "footprint(before) rc=1 12:17:53" and FB_["r3"].startswith("R3 FAIL: 设置窗的 Team 页上找不到名字是「TeamTools」的成员 Bot") and FB_["r3j"] is None
assert FA_["res"] == "RESULT: PASS" and FA_["end"] == "footprint(after) rc=0 12:18:33" and FA_["r3"] == "R3 OK: Bot 的预设下拉里没有插件的预设"
OPTS = json.loads(FA_["r3j"][3:])["options"]; assert len(OPTS) == 5 and json.loads(FA_["r3j"][3:])["hasOurs"] is False
assert FB_["note"] == [] and FA_["note"] == [], (FB_["note"], FA_["note"])
# ---------------- 测试：对着没改的脚本要红；变异
def mut(name):
    ls = lines(O + "mut/" + name + ".txt")
    return dict(rc=only(ls, "pytest 退出码：").split("：")[1], red=[l.split("::")[-1] for l in ls if l.startswith("FAILED")],
                summ=[l for l in ls if " passed" in l or " failed" in l][-1], concl=only(ls, "结论：").split("：", 1)[1])
RED = mut("red"); assert RED["rc"] == "1" and len(RED["red"]) == 9 and RED["concl"].startswith("红了") and RED["summ"] == "9 failed, 27 passed in 16.42s"
MUT = {k: mut("mut-" + str(k)) for k in range(7)}
assert MUT[0]["rc"] == "0" and MUT[0]["concl"] == "全绿（对照）"
assert [len(MUT[k]["red"]) for k in range(1, 7)] == [5, 5, 3, 1, 1, 1] and all(MUT[k]["rc"] == "1" and MUT[k]["concl"] == "该红的都红了" for k in range(1, 7))
assert all(only(lines(O + "mut/mut-" + str(k) + ".txt"), "语法检查：").endswith("输出里没有 SyntaxError") for k in range(7))      # 第六个提交起每个变异看一眼是不是语法错
assert "test_candidates_come_only_from_the_settings_dialog_left_nav" in MUT[1]["red"] and "test_success_needs_the_left_nav_to_say_team" in MUT[2]["red"] and "test_success_means_the_settings_left_nav_marks_team_as_the_current_page" in MUT[3]["red"]
assert MUT[4]["red"] == ["test_the_three_settings_window_waits_are_non_empty_only_when_that_button_is_there"]
assert MUT[5]["red"] == ["test_a_hidden_button_marked_as_the_current_page_does_not_count"] and MUT[6]["red"] == ["test_only_the_first_team_button_in_the_left_nav_is_picked"] and MUT[0]["summ"].startswith("36 passed")
M5F = mut("mut-5-first"); assert M5F["rc"] == "1" and len(M5F["red"]) == 4 and M5F["concl"].startswith("不对：变异把表达式改成了语法错"), M5F      # a8f2b8ca 里入库的那一份 mut-5 原样再做的一遍
assert "SyntaxError: Unexpected token" + " " + chr(39) + "return" + chr(39) in only(lines(O + "mut/mut-5-first.txt"), "语法检查：") and [l for l in lines(O + "mut/mut-5-first.txt") if " passed" in l][-1].startswith("4 failed")
M4F = mut("mut-4-first"); assert M4F["rc"] == "0" and M4F["concl"].startswith("没有红")
assert lines(O + "mut/mut-run.txt")[-1].endswith("七个变异的结论都和预期相符") and M4F["summ"].startswith("36 passed")
EARLY = {k: [l for l in lines(O + "early/mut-" + str(k) + ".txt") if " passed" in l or " failed" in l][-1] for k in range(4)}
assert EARLY[0] == "11 passed in 0.16s" and all(EARLY[k].startswith("1 failed, 10 passed") for k in (1, 2, 3)), EARLY
PL = lines(O + "early/probe-leftover.out")
assert len(PL) == 10 and PL[0].endswith("：0") and PL[2].endswith("：0") and PL[5] == "那个 TMPDIR 里剩下的条目：0；/tmp 下 ui-footprint-goto-team-*：0" and PL[8] == "被杀之后 GTT_CNT 还在： True", PL
# ---------------- 全量
PY = lines(O + "pytest-full.txt")
PM0 = re.search(r"^repo: ([0-9a-f]{8}) ; 起跑 (\d\d:\d\d:\d\d) 负载 ([\d.]+), [\d.]+, [\d.]+$", PY[0])
PME = re.search(r"^pytest rc=(\d) 收 (\d\d:\d\d:\d\d) 负载 ([\d.]+), [\d.]+, [\d.]+$", PY[-1])
PFAIL = only(PY, "FAILED ")
PTOT = [l for l in PY if re.match(r"^\d+ (failed|passed)", l)][0]
assert PM0.group(1) == FIX and PM0.group(2) == "12:26:32" and (PME.group(1), PME.group(2)) == ("1", "12:30:27") and len(PY) == 8
assert PTOT == "1 failed, 474 passed, 11 subtests passed in 233.88s (0:03:53)" and PFAIL.endswith("::Tables::test_the_pytest_line_in_acceptance_matches_what_is_collected")
RL = rd(R39 + "review43-1.md").count(NL)      # 结论原件的行数
assert RL == 107 and rd(R39 + "review43-1.md").startswith("通过；阻塞 0 条、不阻塞 7 条。")
# ---------------- README
L = []
def W(s): L.append(s)
W("# m34 · K-083：验收清单第 7 步的 goto_team 在成员 Bot 正好叫「Team」时点错页")
W("")
W("这一页是第 43 轮（PR #77）K-083 的证据。被测的是入库的验收清单第 7 步（m2 的 " + T("scripts/gui-footprint-check.sh") + "）里的 goto_team。读数都是脚本（" + T("patches/mk34.py") + "）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。"
  + "提交的顺序：" + T(TESTC) + "（第二个提交：前两处钉住测试，计数文件改放临时目录）、" + T(FIX) + "（第三个提交：第三处的改法和测试）、" + T(FOUR) + "（第四个提交：这一页和文档）；第五个提交是只读审查 7 条不阻塞的处置（判据脚本里一句注释改准、补三条测试、这一页重出）；第六个提交是复查 6 条不阻塞的处置（mut-5 改对、改法记录可以重跑、几句说明改准）。都见第 7 节。")
W("")
W("## 1. 缺陷是什么（在 0.4.7 的真界面上实走到）")
W("")
W("隔离 home 是 11:51:39–11:53:52 用 fresh-boot 建的（驱动的起止时刻没有入库，只有 " + T("home-fresh-boot.txt") + " 的修改时间 11:53:52 对得上；它的最后一行：" + T(FBRES) + "），成员 Chief、TeamTools。实走脚本 " + T("scripts/k083-case3.sh") + " 起界面，用和主路径走查同一双手（mp-hands 的 newbot）在界面上又建了一个名字正好叫「Team」的成员——这个名字不拦。"
  + "然后把它从 m2 的脚本里原样切出来的 goto_team（不改一个字）在三种状态下各调用一次：c1 设置窗第一次打开（停在 Overview 上）；c2 已经停在 Team 页；c3 关掉再打开（0.4.7 重新打开还是停在 Overview 上）。"
  + "同一个 home、同一台机器，改前（检出 " + T("/tmp/bot-wt/r42p") + "，" + T(MC1) + " 的脚本）一遍、" + B["t0"] + "–" + B["t1"] + "；改后（工作区 /tmp/bot-wt/r42：检出停在 " + T(TESTC) + "、带着还没提交的改法；跑出来的 goto_team 那一段 " + T(A["g"]) + "，和后来 " + T(FIX) + " 里的相同，上面核对过）一遍、" + A["t0"] + "–" + A["t1"] + "。")
W("")
W("| 调用 | 调用之前停在 | 改前：rc，调用之后停在 | 改后：rc，调用之后停在 |")
W("|---|---|---|---|")
for b, a in zip(B["rows"], A["rows"]):
    W("| " + b[0] + " | " + b[2] + " | " + b[1] + "，" + b[4] + " | " + a[1] + "，" + a[4] + " |")
W("")
W("原件：" + T("case3/before-run.out") + "、" + T("case3/after-run.out") + "（脚本自己的输出：每一步的候选、最后一个的中心点、调用前后的页面状态）。")
W("")
W("改前的 goto_team 到整个页面上找「第一行正好是 Team」的可见的钮、取最后一个。设置窗停在 Overview 上时这样的钮有三处（改前那一遍的 cands.c1）：侧栏里叫 Team 的成员的会话行、设置窗左栏的 Team 那一项（x " + str(CB1[1]["x"]) + "、y " + str(CB1[1]["y"]) + "）、Overview 页上它的卡片（x " + str(CB1[2]["x"]) + "、y " + str(CB1[2]["y"]) + "，文字「" + " / ".join(CB1[2]["lines"]) + "」）。"
  + "取最后一个取到的是那张卡片，点过去开的是「Team」这个 Bot 的详情页；详情页的标题也是 Team，成功的条件（整页里可见的标题正好有一个是 Team）成立，回 0。c1 调用之后那一条读数（after.c1）读在页面切换的中途，内容区只画出了标题「Team」；紧跟着的下一条读数（before.c2）才是看全的详情页（Profile、Engine、Agent preset……），截图也是。c2 那一下是对的：那时同名钮只剩侧栏的会话行和左栏那一项，最后一个正好是左栏那一项。")
W("")
W("实走脚本自己头两版有毛病，读数不以它们为准：第一遍（11:58）起界面时环境里带着 ELECTRON_RUN_AS_NODE，AppRun 报 bad option、没起图形界面；第二遍（12:00:55–12:02:33）起来了，但设置窗第一次打开时盖着一个引导框（Search settings 1 / 5），脚本没点 Skip，goto_team 点不到任何东西，停在 Overview 上也回 0——Overview 页上「Team」那一节的小标题就让条件成立。"
  + "那一遍的输出和截图在第三遍重跑时被同一个输出目录先 rm -rf 删掉了，没有入库（H-257）；所以让改前回 0 的其实有两条路，入库的读数记的是第二条：点到了卡片、进了详情页。")
W("")
W("## 2. 界面上真跑验收清单第 7 步（同一个 home，成员名传 TeamTools）")
W("")
W("| 脚本 | R1 | R2 | R3 | RESULT | 收（驱动追加在输出末尾的那一行） |")
W("|---|---|---|---|---|---|")
W("| 改前（" + T(MC1) + "） | " + T(FB_["r1"]) + " | " + T(FB_["r2"]) + " | " + T(FB_["r3"]) + " | " + T(FB_["res"]) + " | " + T(FB_["end"]) + " |")
W("| 改后（同一个工作区，带着还没提交的改法） | " + T(FA_["r1"]) + " | " + T(FA_["r2"]) + " | " + T(FA_["r3"]) + " | " + T(FA_["res"]) + " | " + T(FA_["end"]) + " |")
W("")
W("原件：" + T("footprint/before-run.out") + "、" + T("footprint/after-run.out") + "（两遍的输出里都没有记被测的是哪个提交：改前那一遍的检出是 " + T("/tmp/bot-wt/r42p") + "（" + T(MC1) + "），改后那一遍是上面说的那个工作区）。改前报的是「界面的问题」，其实是 goto_team 点错了页；改后 R3 的下拉选项是 " + "、".join(T(x) for x in OPTS) + "。两遍的起跑时刻没有单独记，只有收的时刻。改前 R3 没走到截图那一步；改后的三张截图只入库了第三张（" + T("footprint/after-03-bot-preset-dropdown.png") + "）。")
W("")
W("## 3. 改法（三处）和可重放")
W("")
W("都在 m2 的 " + T("scripts/gui-footprint-check.sh") + " 里（第三个提交里 sha256 前 16 位 " + T(SOLD) + " → " + T(SNEW) + "；第五个提交只把它里面的一行注释改准、拆成两行，现在是 " + T(SCUR) + "；goto_team 的代码没有变——那一段去掉注释行之后和第三个提交里的相同，实走时记下的那一段是 " + T(B["g"]) + " → " + T(A["g"]) + "，现在是 " + T(SCSEG) + "）：")
W("")
W("1. goto_team 找钮：只到设置窗自己的左栏里找（" + T("[role=dialog] nav[class*=settings-nav] button") + "），取第一个。")
W("2. goto_team 认成功：看左栏把哪一页标成当前页（" + T("button[aria-current=page]") + "），是 Team 才算。0.4.7 实测：停在 Overview 上标的是 Overview，点了 Team 之后标的是 Team。开着 Team 里某个 Bot 的详情页时，左栏仍把 Team 标成当前页（实走的读数里就有：" + T("case3/before-run.out") + " 的 after.c1、before.c2）——这个条件是必要的、不是充分的，判得对靠的是第 1 条只在左栏里找；在详情页上点左栏那一项会回到 Team 列表页（只读审查第 3 条，第五个提交写进注释和测试）。")
W("3. open_settings 里等设置窗左栏出现的那一条：也只在左栏里找。")
W("4. （第五个提交）goto_team 里那句注释「设置窗三次都停在 Overview 上」改准——那是没入库的第二遍的情形，入库的读数正相反；记录是 " + T("patches/patch-r43a.py") + "（它也记着假页面补的三种情形和三条测试）。")
W("")
W("三处改法的记录是 " + T("patches/patch-k083.py") + "。" + T("patches/mk34.py") + " 每跑一遍都核对一遍：在 " + T(BASE) + " 的那一份上跑它，得到的就是现在这一份；m2 的 SHA256SUMS 里那一行记的也是现在这一份的 sha256。")
W("")
W("## 4. 测试：先红后绿，变异")
W("")
W("改好的两个测试文件（第五个提交里的 16 + 20 条）对着没改的脚本（" + T(BASE) + " 的那一份）跑：" + T(RED["summ"]) + "，红的是——")
W("")
W(FENCE)
for x in RED["red"]: W(x)
W(FENCE)
W("")
W("原件 " + T("mut/red.txt") + "（" + T("scripts/red-again.py") + "）。第三个提交之后做的同一件事红的是 6 条，那一份在 " + T(FOUR) + " 的 m34/mut/red.txt 里（这一个文件名重跑就换，旧的一份只在 git 里）；更早先改测试时看到的是 5 条，那一遍没有单独留输出文件——多红的一条是 page_wait_test.py 里的，它第一版按「这一行里有没有 settings-nav 这几个字」认行，对没改的脚本整段跳过。第五个提交补了三条测试之后是这 9 条。")
W("")
W("改好之后的七个变异（" + T("scripts/mut-k083c.py") + "，把脚本改坏、各跑一遍两个测试文件、跑完还原并核对 sha256）。mut-0 到 mut-4 是第三个提交之后做的五个，第五个提交补了三条测试之后重跑，红的条数跟着变多（原来依次是 0、3、3、2、1）；mut-5、mut-6 是只读审查自己做的九个变异里活着的那两个（mA、mB），补测试之后也红了。mut-5 第一版入库的那一份（" + T(SIX) + " 里）改得不对：锚点多换了数组的右括号和空值判断，改出来的页面表达式是语法错（node 报 SyntaxError: Unexpected token 'return'），4 条红里 3 条和可见过滤无关——复查 review43-2 指出，第六个提交把锚点改成只换那一个谓词、重跑，是表里现在的 1 条红；第一版照原样再做的一遍在 " + T("mut/mut-5-first.txt") + "（" + T("scripts/mut5-first.py") + "）。变异驱动从此每个变异看一眼 pytest 的输出里有没有 SyntaxError，有就不算数：")
W("")
W("| 变异 | 结果 | 红的 |")
W("|---|---|---|")
WHAT = {"mut-0": "对照：不改", "mut-1": "找钮的那一条退回整个页面上找", "mut-2": "成功的条件退回「整页里可见的标题正好有一个是 Team」", "mut-3": "成功的条件不认 aria-current：左栏里有一项叫 Team 就算", "mut-4": "open_settings 里等左栏的那一条退回整个页面上找", "mut-5": "认成功那一条拿掉可见过滤（find 的谓词 e => e.getClientRects().length > 0 换成 () => true）；a8f2b8ca 里的那一份是语法错，见上", "mut-6": "找钮那一条 all[0] 改成 all.at(-1)"}
for k in range(7):
    n = "mut-" + str(k)
    W("| " + T("mut/" + n + ".txt") + "：" + WHAT[n] + " | " + T(MUT[k]["summ"]) + " | " + ("无" if not MUT[k]["red"] else str(len(MUT[k]["red"])) + " 条：" + "、".join(T(x) for x in MUT[k]["red"])) + " |")
W("")
W("mut-4 第一遍没有红（" + T("mut/mut-4-first.txt") + "：" + T(M4F["summ"]) + "——入库的这一份是第五个提交之后重跑的；第一遍的原件是 33 passed，只在 " + T(FOUR) + " 的 m34 里）：page_wait_test.py 的那两种情形按选择器里的字认行，选择器一被改掉就整段跳过；改成按「等的是哪个钮」认行之后才红（留下这一遍的驱动是 " + T("scripts/mut4-first.py") + "）。七遍的汇总是 " + T("mut/mut-run.txt") + "。审查者另做的七个变异（mC、mD、mF、mI、mL、mR、mS）都红；其中 mF（找钮那一条不限左栏、仍取第一个）只有静态断言拦——0.4.7 的页面里左栏排在内容区之前，行为测试分不出（" + T("reviews/review43-1.md") + "）。")
W("")
W("## 5. 全量 pytest（" + T(FIX) + " 的干净检出上）")
W("")
W("全量：" + T(PTOT) + "，退出码 1（" + T("pytest-full.txt") + "；" + PM0.group(2) + " 起跑，" + PME.group(2) + " 收；检出是 /tmp/bot-wt/r42p，跑之前 git status --porcelain 为空；文件里只有头一行和 pytest 输出的最后 6 行，完整的输出没有存）。挂的是核对 ACCEPTANCE 那一行的守卫（" + T(PFAIL.split("::")[-1]) + "）：测试多了 5 条，pytest 那一行还写着总数 470、" + T("ui_footprint_goto_team_test.py") + " 8 条，实际是 475、13 条——按设计拦住了，第四个提交把那一行改掉。那一行在 " + T(TESTC) + " 上就已经对不上了（那个提交是从别的分支 cherry-pick 过来的，当时没有跑全量）。"
  + "起跑时负载 " + PM0.group(3) + "、收时 " + PME.group(3) + "，比平时的 216–219 秒慢；起跑之前没有先看负载。")
W("")
W("## 6. 第 1、2 处钉住时的证据（" + T(TESTC) + "；09:39 前后）")
W("")
W("那时测试 11 条。" + T("early/mut.sh") + "、" + T("early/mut1.sh") + "、" + T("early/mut1.py") + " 把脚本改坏三种样子，各跑一遍 goto_team 的测试：对照 " + T(EARLY[0]) + "；拿掉找钮的可见过滤 " + T(EARLY[1]) + "；标题的选择器改成只看 h1 " + T(EARLY[2]) + "；标题拿掉可见过滤 " + T(EARLY[3]) + "（原件 " + T("early/mut-0.txt") + "、" + T("early/mut-1.txt") + "、" + T("early/mut-2.txt") + "、" + T("early/mut-3.txt") + "）。"
  + "第三个提交之后脚本不再按标题找，后两个变异对着的是当时的脚本。计数文件改放临时目录之后的探针（" + T("early/probe-leftover.out") + "，驱动 " + T("early/probe-leftover.sh") + "）：")
W("")
W(FENCE)
for l in PL: W(l)
W(FENCE)
W("")
W("## 7. 只读审查（review-r43a，在 " + T(FOUR) + " 上）")
W("")
W("结论原件 " + T("reviews/review43-1.md") + "（" + str(RL) + " 行，入库时 sha256 前 16 位 " + REV_SHA["review43-1.md"] + "，原件的修改时间 " + REV_MTIME["review43-1.md"] + "）；任务书 " + T("reviews/review43-1-prompt.md") + "（" + REV_SHA["review43-1-prompt.md"] + "，" + REV_MTIME["review43-1-prompt.md"] + "）。通过，阻塞 0 条、不阻塞 7 条。它核过的：改法对着 0.4.7 的包和这一页的读数、七张截图；两遍「对着没改的脚本 6 条红」；m34 的五个变异重跑；自己另做九个变异（七红两活）；十五组数回到原件和 git；两个核对脚本在它的检出里 PASS；改法重放。它没核的：没起界面，没跑全量，没入库的第二遍和建 home 的时刻回查不了。")
W("")
W("7 条的处置（都在第五个提交；第 (6) 条第一次没改干净，见下面 7.1）：(1) 判据脚本的注释和 " + T("patches/patch-k083.py") + " 里还留着 H-258 那句「设置窗三次都停在 Overview 上」——改准（第 3 节第 4 条）。(2) 两处写法没有测试钉住（认成功那一条的可见过滤、「取第一个」）——假页面补两种情形、补两条测试，" + T("mut/mut-5.txt") + "、" + T("mut/mut-6.txt") + " 入表（第 4 节）。(3)「认成功」在 Bot 详情页上也成立——第 3 节补上，并写成测试（假页面的 detail-page）。(4) 这一页文件表把提交序号和文档数写错（「第三个提交」「五个文档」）——" + T("patches/mk34.py") + " 改准重出。(5) " + T("patches/build-44.sh") + " 头注释的「十个目录」改成十一个。(6) 幻觉日志里 H-257、H-258 的几处出入——改准，另记 H-260（" + T("page_wait_test.py") + " 第一版判得松）；起跑全量前没看负载那一件记在 work/LOG.md，不进幻觉日志。(7) PR 正文的两句和 PLAN 快进那一行——PR 正文改了，PLAN 在第五个提交改。")
W("")
W("### 7.1 复查（review43-2，在 " + T(SIX) + " 上；只核第五个提交）")
W("")
W("结论原件 " + T("reviews/review43-2.md") + "（" + str(RL2) + " 行，入库时 sha256 前 16 位 " + REV_SHA["review43-2.md"] + "，原件的修改时间 " + REV_MTIME["review43-2.md"] + "）；任务书 " + T("reviews/review43-2-prompt.md") + "（" + REV_SHA["review43-2-prompt.md"] + "，" + REV_MTIME["review43-2-prompt.md"] + "）。通过，阻塞 0 条、不阻塞 6 条。它核过的：上一次 7 条逐条（含它自己把脚本改坏跑 mA、mB、mB2、mF），第五个提交带进的数（收集 478 条、9 条红同名同序、七个变异、脚本和两份审查文件的 sha256），verify-r35.sh 在它的克隆里 PASS，三个文档守卫 37 passed，十一个目录的清单，两份改法记录的重放。它没核的：没起界面，没跑全量，入库脚本没有重跑，这一页里手写的起点时刻回查不了。")
W("")
W("6 条的处置（都在第六个提交）：(1) 入库的 mut-5 不是审查者的 mA——锚点多换了数组的右括号和空值判断，是语法错，4 条红里 3 条和可见过滤无关：改成只换那一个谓词、重跑，1 条红（第 4 节）；变异驱动加语法检查。(2) " + T("patches/patch-r43a.py") + " 重跑不是「都是已有」（每重跑一遍多一个分支和三条重复定义的测试，照样 16 passed）：「已有」改成认新文本，入库脚本里在 " + T(FOUR) + " 的四个文件上跑两遍核对（第一遍 8 处已改、第二遍 8 处已有、四个文件和提交里的逐字节相同）。(3) 幻觉日志 H-257 的「怎么发现的」一栏还写着「第一遍的读数」：改准。(4) H-262 的纠正栏说过头（提交短号是读出来的，序数和文档数在说明里还是手写的）、PLAN 那一句是第 43 轮第一笔换提交号时留下的：改准。(5) 这一页把重跑的 " + T("mut/mut-4-first.txt") + " 当成「第一遍」：第 4 节补半句。(6) " + T("patches/mk34.py") + " 一行注释没跟上：改准。")
W("")
W("## 截图（入库七张，作者逐张打开看过；都是 1319×859）")
W("")
W("- " + T("case3/before-c1.png") + "、" + T("case3/before-c3.png") + "：改前 c1、c3 调用之后。设置窗左栏 Team（角标 3）高亮；内容区是「Team」这个 Bot 的详情页——返回箭头、紫色头像、Name = Team、Engine（Built-in engine，模型 glm-5.3-flash）、Agent preset（DS Bot default (Standard)）、Working folder（Team workspace）。")
W("- " + T("case3/before-c2.png") + "：改前 c2 调用之后，设置窗停在真的 Team 页：Main Bots 是 Chief、TeamTools、Team 三个 chip，All Bots · 3 列着 Chief（Chief of Staff，Main Bot）、TeamTools（Task runner）、Team；Group chats · 0、Scheduled tasks · 0。")
W("- " + T("case3/after-c1.png") + "、" + T("case3/after-c2.png") + "、" + T("case3/after-c3.png") + "：改后三次调用之后，都是 Team 页；after-c1 那张最下面一块还是 Loading…，后两张画完了。")
W("- " + T("footprint/after-03-bot-preset-dropdown.png") + "：改后第 7 步的第三项——TeamTools 的详情页，Agent preset 下拉打开着五个内置选项。")
W("")
W("## 文件表")
W("")
W("| 文件 | 是什么 |")
W("|---|---|")
W("| home-fresh-boot.txt | 建隔离 home 的 fresh-boot 输出（11:51–11:53，--keep） |")
W("| case3/ | 实走的输出和截图：before- 是改前那一遍，after- 是改后那一遍；run.out 是脚本自己的输出（每一步的候选、中心点、调用前后的页面状态） |")
W("| footprint/ | 界面上真跑第 7 步的输出（before- 改前，after- 改后）和改后的第三张截图 |")
W("| mut/ | 第 4 节：red.txt、mut-0 到 mut-6、mut-4-first、mut-5-first、mut-run |")
W("| reviews/ | " + "；".join(k + "（" + v + "）" for k, v in REV.items()) + " |")
W("| early/ | 第 6 节：" + T(TESTC) + " 时的变异输出、计数文件的探针输出和做它们的脚本 |")
W("| pytest-full.txt | 第 5 节的全量输出 |")
W("| scripts/ | k083-case3.sh（实走：起界面、建叫 Team 的成员、三种状态下调用原样的 goto_team）；mut-k083c.py、mut4-first.py、red-again.py（变异和先红的驱动；都只写自己的输出、跑完还原脚本并核对 sha256） |")
pat = sorted(k for k, _ in SRC if k.startswith("patches/"))
want = set(k.split("/", 1)[1] for k in pat)
have = set(os.listdir(D + "patches")) if os.path.isdir(D + "patches") else set()
assert not (have - want), ("m34 的 patches/ 目录里有、来源清单里没有的文件（来源清单是不是被改掉了？）", sorted(have - want))
if not WRITE:
    assert want <= have, ("来源清单里有、m34 的 patches/ 目录里没有的文件", sorted(want - have))
W("| patches/ | " + "；".join(k.split("/")[1] + "（" + DESC[k.split("/")[1]] + "）" for k in pat) + " |")
W("")
W("## 复现")
W("")
W("在这个提交的干净检出里（要 /tmp/r43-run 和 /tmp/r39-run/keep 在：实走的输出、任务书在前者，审查结论的原件在后者；当时的检出是 /tmp/bot-wt/r42p）：")
W("")
W(FENCE)
W("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的")
W("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/ui_footprint_goto_team_test.py scripts/tests/page_wait_test.py   # 36 passed")
W("bash work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/verify-r36.sh . /tmp/m34-verify   # 六个文档退回 ae0bedae，按入库的顺序重放三个文档脚本；verify-r34.sh、verify-r35.sh 分别只适用于 a695af73、a8f2b8ca 那两个提交")
W("bash work/p10-product-polish/evidence/m34-k083-2026-12-12/scripts/k083-case3.sh <试验目录> <隔离 home> <输出目录>   # 第 1 节的实走再跑一遍（要 key；成员叫 Team 的那一遍照实记）")
W(FENCE)
W("")
W("m34 里的文件重出：" + T("python3 work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/mk34.py .") + "（不带 --write 只比对）。")
W("")
text = NL.join(L) + NL
for rel, src in SRC:
    assert os.path.isfile(src), ("要入库的文件不在", rel, src)
    if not rel.startswith("patches/"):
        assert T(rel) in text, ("README 里没有点到入库的文件", rel)
for k in REV: assert T("reviews/" + k) in text, k
ALL = SRC
assert sorted(k for k, _ in ALL) == sorted(set(k for k, _ in ALL))
if WRITE:
    for rel, src in ALL:
        os.makedirs(os.path.dirname(D + rel), exist_ok=True)
        shutil.copyfile(src, D + rel)
for rel, src in ALL:
    if os.path.exists(D + rel):
        assert open(D + rel, "rb").read() == open(src, "rb").read(), ("入库之后被换掉了", rel)
for k, v in REV_SHA.items():      # 审查者原件和入库的那一份都不能变（H-229 之后入库脚本都这样做）
    assert sha16(REV_SRC[k]) == v, ("审查者原件变了", k, sha16(REV_SRC[k]), v)
    if os.path.exists(D + "reviews/" + k): assert sha16(D + "reviews/" + k) == v, ("reviews/ 里入库的那一份变了", k)
cur = rd(D + "README.md") if os.path.exists(D + "README.md") else None
n = sum(len(f) for _, _, f in os.walk(D))
if cur == text:
    print("这一页和重出来的一样（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")
else:
    print("这一页%s（%d 行，%d 个文件）" % ("写了" if WRITE else "和重出来的不一样", len(text.splitlines()), n))
    if not WRITE:
        sys.exit(1)      # 只比对而不一致：退出码不能是 0（第 45 轮只读审查的 B9）
    os.makedirs(D, exist_ok=True)
    io.open(D + "README.md", "w", encoding="utf-8").write(text)
