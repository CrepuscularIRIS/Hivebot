#!/usr/bin/env python3
"""m35（第 43 轮收尾，PR #78）的入库和这一页的 README：PR #77 合并后的回测（全量、model_check、三个文档守卫、入库的核对脚本、清单）和入库的验收清单在合并提交上的整遍重跑。
回测跑了两遍：第一遍的裁决是 FAIL，有两个原因——驱动调错了核对脚本（verify-r35.sh）；清单跑着的时候驱动被原地重写，收尾读乱了几行。驱动只改核对脚本那一处，整个再跑一遍。各节记第二遍的数；第一遍的汇总、那一步的输出、被盖掉的 accept-driver.out 和「跑着的时候改脚本」的实测都入库（first/ 和根目录）。
第 5 节是只读审查（review44-1）和它的处置，5.1 是第二个提交的复查（review44-2）和处置；这一页在 PR #78 的第三个提交里重出。
读数都是脚本从输出文件和 git 里读出来的。用法：mk35.py <检出> [--write]"""
import hashlib, io, json, os, re, shutil, subprocess, sys, time
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96); FENCE = BT * 3; NL = chr(10)
def T(x): return BT + x + BT
E = "work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/"
D = ROOT + "/" + E
Q = "/tmp/r43-run/"; P = Q + "postmerge77/"; F = Q + "postmerge77-first/"; PRE = Q + "pre-merge/"
PM, MC, SH, FIFTH, FOUR = "80aeb909", "4eedec91", "63eea6ba", "a8f2b8ca", "a695af73"      # 之前的主线、合并提交、PR #77 的头、第五个提交、第四个提交
def git(*a): return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8").strip()
def rd(p): return io.open(p, encoding="utf-8").read()
def lines(p): return rd(p).rstrip(NL).split(NL)
def only(ls, pre):
    x = [l for l in ls if l.startswith(pre)]
    assert len(x) == 1, (pre, len(x))
    return x[0]
def dl(ls, key): return only(ls, key)[len(key):].strip()          # 驱动输出里的「键：值」
def head(p):      # 输出文件的头一行里：日期时刻、负载
    m = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载 ([\d.]+ [\d.]+ [\d.]+)", lines(p)[0])
    assert m, lines(p)[0]
    return m.group(1), m.group(2)
def sha16(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def sha16b(t): return hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]
EXT = {"reviews/review44-1.md": ("/tmp/r39-run/keep/review44-1.md", "15:53:39"), "reviews/review44-2.md": ("/tmp/r39-run/keep/review44-2.md", "16:24:31"),
      "patches/accept-run.sh": ("/tmp/r38-run/accept-run.sh", None)}      # 树外的原件（不在 /tmp/r43-run 里；复查 review44-2 的 M3）
def ext(rel):     # 在就和树里入库的那一份逐字节比（修改时刻也比）；不在就只用树里的（修改时刻用 EXT 里记下的那一个值）
    tmp, mt = EXT[rel]; p = D + rel
    if not os.path.isfile(p):                      # 头一回重出这一页（树里还没有那一份）：原件必须在，--write 的时候入库
        assert os.path.isfile(tmp), ("树里入库的那一份和 /tmp 的原件都不在", rel)
        if WRITE:
            os.makedirs(os.path.dirname(p), exist_ok=True); shutil.copyfile(tmp, p)
    b = open(p if os.path.isfile(p) else tmp, "rb").read()
    if os.path.isfile(tmp):
        assert open(tmp, "rb").read() == b, ("树里入库的和 /tmp 的原件不一样", rel)
        if mt is not None:
            got = time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(tmp))); assert got == mt, (rel, got, mt)
    return b.decode("utf-8"), mt
STEP_RE = r"^(\d\d[a-z]?-[a-z0-9-]+)\s+rc=(\d+)（期望 (\d+)）(\S+)\s+用时 (\d+) 秒\s*(.*)$"      # 02b、04b 也认
STEPS14 = ["01-pytest", "02-fresh-boot", "02b-settle", "03-startup-timing", "04-exit-code-4", "04b-settle", "05-crash-recovery", "06-idle-look",
           "07-ui-footprint", "08-fresh-boot-fi", "09-provision-fi", "10-fault-injection", "11-clean-install-walk", "12-demo"]      # m15 的 accept.sh 自己的 14 步（02b、04b 是等一等；04 的期望是 rc=4）
def acc(base):    # 验收清单那一遍：run.out、driver.out
    AC = lines(base + "accept/run.out")
    r = dict(ok=AC[-1].startswith("accept rc=0 "), t0=AC[0].split()[-1], t1=AC[-1].split()[-1])
    assert AC[0].startswith("accept start "), AC[0]
    r["repo"] = only(AC, "repo: ").split()[1]; r["clone"] = only(AC, "第 11、12 步 clone 自：")
    r["steps"] = []
    for l in AC:
        m = re.match(STEP_RE, l)
        if m: r["steps"].append(dict(name=m.group(1), rc=m.group(2), want=m.group(3), same=m.group(4), sec=m.group(5), rest=m.group(6)))
    if r["ok"]:
        assert [s["name"] for s in r["steps"]] == STEPS14, [s["name"] for s in r["steps"]]
        assert all(s["rc"] == s["want"] and s["same"] == "一致" for s in r["steps"]), r["steps"]
        r["end"] = only(AC, "结束时："); r["cnt"] = only(AC, "和期望一致的步骤：")
        assert r["cnt"] == "和期望一致的步骤：14；不一致的步骤：0" and "app=0 engines=0 Xvfb :96=0（起跑时 0）" in r["end"], (r["cnt"], r["end"])
        r["tot"] = sum(int(s["sec"]) for s in r["steps"])
        AD = lines(base + "accept/driver.out"); assert len(AD) == 2 and AD[0].startswith("起跑时 Xvfb=0 负载 ") and AD[1].startswith("跑完后 Xvfb=0 负载 "), AD
        r["l0"] = AD[0].split("负载 ")[1].rsplit(" ", 1)[0]; r["l1"] = AD[1].split("负载 ")[1].rsplit(" ", 1)[0]
        AST = [l for l in lines(base + "accept/summary.txt") if re.match(STEP_RE, l)]
        assert AST == [l for l in AC if re.match(STEP_RE, l)], "summary.txt 和 run.out 里的步骤行不一样"
    return r
L = []
def A(s): L.append(s)
# ---------------- 事实：合并
PRJ = json.loads(rd(Q + "pr-merge.json"))
assert PRJ["state"] == "MERGED" and PRJ["number"] == 77 and PRJ["mergedAt"] == "2026-12-12T19:21:10Z" and PRJ["baseRefName"] == "main", PRJ
assert PRJ["mergeCommit"]["oid"].startswith(MC) and PRJ["headRefOid"].startswith(SH), PRJ
FULL = git("rev-parse", MC, MC + "^", MC + "^2").split(NL)
TREE = git("rev-parse", MC + "^{tree}", SH + "^{tree}").split(NL)
assert FULL[1] == git("rev-parse", PM) and FULL[2] == git("rev-parse", SH) and TREE[0] == TREE[1], (FULL, TREE)
CT = git("log", "-1", "--format=%cI", MC)
CHANGED = sorted(git("diff", "--name-only", PM, MC, "--", "scripts", "app").split(NL))
assert CHANGED == sorted(["scripts/tests/page_wait_test.py", "scripts/tests/ui_footprint_goto_team_test.py"]) and not [c for c in CHANGED if c.startswith("app/")], CHANGED      # app/ 下没有；清单用的判据脚本在 work/ 的 m2 里（K-083），不在这两个目录里
STAT = git("diff", "--stat", PM, MC, "--", "scripts", "app").split(NL)[-1].strip()
S7 = MC[:7]; assert git("rev-parse", "--short=7", MC).startswith(S7)      # 清单第 11、12 步的结果行里 repo 只写 7 位
LOGCMD = 'git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 7'
MERGE = NL.join([
    "PR #77（第 43 轮）的合并记录。mk35.py 生成。前几行的时刻：gh 记的 mergedAt 是 UTC，后面的括号里换成机器当地时间（EST，UTC-5）；git log 那几行带着提交自己的时区。",
    "合并提交：" + FULL[0] + "（提交时刻 " + CT + "；gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 14:21:10）",
    "父提交：" + FULL[1] + "（main，PR #76 的合并提交 " + PM + "）、" + FULL[2] + "（PR #77 的头 " + SH + "）",
    "树：" + TREE[0] + "（合并提交）、" + TREE[1] + "（" + SH + "）；相同",
    "scripts/、app/ 相对 " + PM + " 的改动：" + STAT.strip() + "——" + "、".join(CHANGED),
    FENCE,
    "$ " + LOGCMD + " " + MC,          # 写出来的命令就是下面真跑的那一条
    git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "7", MC),
    FENCE,
    "gh pr view 77 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName：",
    FENCE,
    rd(Q + "pr-merge.json").strip(),
    FENCE,
]) + NL
# ---------------- 事实：第二遍（改过的驱动）
DR = lines(Q + "postmerge77.out"); assert DR[-1] == "driver rc=0" and DR[-2] == "POST-MERGE RESULT: PASS", DR[-2:]
DCHG = dl(DR, "scripts/ app/ 相对 " + PM + " 的改动："); assert DCHG.strip("[] ") == STAT, (DCHG, STAT)      # 驱动那一行里括号后面带着一个空格
PY = lines(P + "pytest.txt"); PYS = [l for l in PY if re.match(r"^\d+ (passed|failed)", l)][-1]; PYT0, PYL0 = head(P + "pytest.txt")
assert PYS.startswith("478 passed, 11 subtests passed in ") and PY[-1] == "pytest rc=0" and "游离检出 /tmp/bot-wt/r42pm77" in PY[0], (PYS, PY[-1])
assert dl(DR, "全量：") == PYS + " pytest rc=0", dl(DR, "全量：")
MCk = lines(P + "model-check.txt"); MCS = [l for l in MCk if "pass=" in l][-1]; MCT = re.search(r"(\d\d:\d\d:\d\d)", MCk[0]).group(1)      # 头一行是「…；2026-12-12 14:25:13」，取时刻
assert MCS.replace(" ", "") == "pass=15fail=0" and MCk[-1] == "model_check rc=0" and dl(DR, "model_check：") == MCS + " model_check rc=0", (MCS, MCk[-1])
G = lines(P + "doc-guards.txt"); GSUM = [l for l in G if " passed" in l][-1]; GT = re.search(r"(\d\d:\d\d:\d\d)", G[0]).group(1)      # 头一行是「…；2026-12-12 14:25:13」，取时刻
assert GSUM.startswith("37 passed") and G[-1] == "guards rc=0" and dl(DR, "文档守卫：") == GSUM + " guards rc=0", (GSUM, G[-1])
V = lines(P + "verify.txt"); VT = re.search(r"(\d\d:\d\d:\d\d)", V[0]).group(1)      # 头一行是「…；2026-12-12 14:25:13」，取时刻
VB = only(V, "docs-r43b --strict-first："); VC = only(V, "docs-r43c --strict-first："); VD = only(V, "docs-r43d --strict-first："); VDD = only(V, "docs-r43d 再干跑："); VM = only(V, "mk34 重出：")
assert VB.endswith("rc=0；已写 6 个文件；已改 10、新加 6、已有 0") and VC.endswith("rc=0；已写 6 个文件；已改 17、新加 2、已有 0"), (VB, VC)
assert VD.endswith("rc=0；已写 6 个文件；已改 11、新加 2、已有 0") and VDD.endswith("rc=0；干跑 6 个文件；已改 0、新加 0、已有 13"), (VD, VDD)
assert "六个文档和提交里的逐字节相同" in V and VM.endswith("rc=0；这一页和重出来的一样（139 行，59 个文件）") and "检出还原干净" in V and V[-2:] == ["VERIFY RESULT: PASS", "verify-r36 rc=0"], V[-3:]
assert dl(DR, "核对脚本：").endswith("检出还原干净 VERIFY RESULT: PASS verify-r36 rc=0"), dl(DR, "核对脚本：")
SUMS = lines(P + "sums.txt"); assert len(SUMS) == 11 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS) and dl(DR, "清单：") == "11 个目录 rc=0", SUMS
AC2 = acc(P); assert AC2["repo"].startswith(S7) and AC2["clone"].startswith("第 11、12 步 clone 自：https://github.com/CrepuscularIRIS/Hivebot（"), (AC2["repo"], AC2["clone"])
S7L = [s for s in AC2["steps"] if s["name"].startswith("07-")][0]; S11 = [s for s in AC2["steps"] if s["name"].startswith("11-")][0]; S12 = [s for s in AC2["steps"] if s["name"].startswith("12-")][0]; S1 = [s for s in AC2["steps"] if s["name"].startswith("01-")][0]
assert "RESULT: PASS" in S7L["rest"] and "repo " + S7 in S11["rest"] and "repo " + S7 in S12["rest"], (S7L, S11["rest"][:80], S12["rest"][:80])
S1P = re.search(r"\d+ passed, 11 subtests passed in [\d.]+s \(0:03:\d\d\)", S1["rest"]); assert S1P, S1["rest"]
assert dl(DR, "验收清单：").startswith("rc=0 ") and dl(DR, "验收清单起跑") .split()[0] == AC2["t0"] and DR[-1] == "driver rc=0"
PR = lines(PRE + "pytest.txt"); PRS = [l for l in PR if re.match(r"^\d+ (passed|failed)", l)][-1]; PRT0, PRL0 = head(PRE + "pytest.txt")
assert PRS == "478 passed, 11 subtests passed in 216.40s (0:03:36)" and PR[-1] == "pytest rc=0" and "a8f2b8ca" in PR[0], (PRS, PR[-1])
# ---------------- 事实：第一遍（裁决 FAIL 有两个原因：核对脚本调错；跑着的时候驱动被原地重写，收尾读乱）
DRf = lines(Q + "postmerge77-first.out"); assert DRf[-1] == "driver rc=1" and DRf[-2] == "POST-MERGE RESULT: FAIL" and len(DRf) == 14, DRf[-2:]
PYSf = re.match(r"(\d+ passed, 11 subtests passed in [\d.]+s \(0:03:\d\d\)) pytest rc=0$", dl(DRf, "全量：")); assert PYSf, dl(DRf, "全量：")
PYf = lines(F + "pytest.txt"); PYTf, PYLf = head(F + "pytest.txt"); assert [l for l in PYf if re.match(r"^\d+ (passed|failed)", l)][-1] == PYSf.group(1), PYf[-2:]
assert dl(DRf, "model_check：") == MCS + " model_check rc=0" and dl(DRf, "文档守卫：").startswith("37 passed") and dl(DRf, "清单：") == "11 个目录 rc=0", DRf
VF = dl(DRf, "核对脚本："); assert VF.endswith("VERIFY RESULT: FAIL verify-r35 rc=1"), VF
Vf = lines(F + "verify.txt"); assert "VERIFY RESULT: FAIL" in Vf and Vf[-1] == "verify-r35 rc=1", Vf[-2:]
VfD = [l for l in Vf if l.startswith("docs-r43") or "不一样" in l or l.startswith("mk34 重出")]
ACf = acc(F)
# 收尾那几行是读乱的结果（驱动在清单跑着的时候被原地重写）：清单跑完之后，读出位置落在裁决那一行的中间、VRC 的值被当成命令执行了一句（第 9 行），又把「验收清单起跑」和调用 accept-run.sh 的两行各执行了一遍
assert DRf[7].startswith("验收清单起跑 " + ACf["t0"]) and "command not found" in DRf[8] and DRf[9].startswith("验收清单起跑 " + ACf["t1"]), (DRf[7], DRf[8], DRf[9])
assert DRf[10].startswith("验收清单：rc=2 ") and "和期望一致的步骤：14；不一致的步骤：0" in DRf[10] and DRf[10].endswith("accept rc=0 " + ACf["t1"]), DRf[10]
ADF = lines(F + "accept-driver.out"); assert ADF == [Q[:-1] + "/postmerge77/accept 里已经有跑过的记录，换一个目录"], ADF      # 第二次调用被拒的那一句；它盖掉了第一遍的那一份
MT = time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(Q + "post-merge-77.sh"))); assert ACf["t0"] < MT < ACf["t1"], MT      # 驱动文件的修改时刻落在清单跑着的那一段时间里
MTF = time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(Q + "post-merge-77-first.sh"))); assert MTF < PYTf[-8:], MTF      # 第一版的那一份是在第一遍起跑之前写的
EXP = rd(Q + "exp-rewrite.out"); E1, E2 = EXP.split("## 情形二"); E2 = E2.split(NL + "# 读法")[0]      # 末尾那行「读法」是说明，不算输出
assert "## 情形一：原地进行重写" in E1 and E1.count("command not found") == 1 and E2.count("verify-A rc=0") == 1 and "command not found" not in E2, EXP[-500:]
MCf = lines(F + "model-check.txt"); MCSf = [l for l in MCf if "pass=" in l][-1]; MCTf = re.search(r"(\d\d:\d\d:\d\d)", MCf[0]).group(1)
assert MCSf == MCS and MCf[-1] == "model_check rc=0" and dl(DRf, "model_check：") == MCSf + " model_check rc=0", (MCSf, MCf[-1])
Gf = lines(F + "doc-guards.txt"); GSf = [l for l in Gf if " passed" in l][-1]; GTf = re.search(r"(\d\d:\d\d:\d\d)", Gf[0]).group(1)
assert GSf.startswith("37 passed") and Gf[-1] == "guards rc=0" and dl(DRf, "文档守卫：") == GSf + " guards rc=0", (GSf, Gf[-1])
SUMSf = lines(F + "sums.txt"); assert len(SUMSf) == 11 and all(l.endswith(" sha256sum -c rc=0") for l in SUMSf), SUMSf
# 重放（patches/exp-rewrite-driver.py 的输出）：情形 A 是手里那一版（少 1 个字节），情形 B 是入库的第二版，情形 C 是换文件
EXPD = rd(Q + "exp-rewrite-driver.out"); CA, CB, CC = EXPD.split("## 情形 ")[1:]; CC = CC.split(NL + "# 读法")[0]      # 末尾那三行「读法」是说明，不算输出
assert CA.startswith("A（inode 改前 ") and "line 44: verify-r35 rc=1: command not found" in CA and CA.count("验收清单起跑") == 2 and "验收清单：rc=2" in CA and "POST-MERGE RESULT: FAIL" in CA, CA
assert CB.startswith("B（inode 改前 ") and "command not found" not in CB and CB.count("验收清单起跑") == 2 and "验收清单：rc=2" in CB and "POST-MERGE RESULT: FAIL" in CB, CB      # 没有那句报错，但「验收清单起跑」和被拒的第二次调用照样重复
assert CC.startswith("C（inode 改前 ") and CC.count("验收清单起跑") == 1 and "验收清单：rc=0" in CC and "command not found" not in CC, CC
V1B, V2AB, V2B, XOFF = [int(x) for x in re.search(r"第一版 (\d+) 字节；中间那一版（原地重写、带笔误 a8f2bca）(\d+) 字节；入库的第二版 (\d+) 字节.*?读出位置 (\d+)。", EXPD).groups()]
DRV1, DRV2 = rd(Q + "post-merge-77-first.sh").encode("utf-8"), rd(Q + "post-merge-77.sh").encode("utf-8")
assert (V1B, V2AB, V2B, XOFF) == (len(DRV1), len(DRV2) - 1, len(DRV2), 3792) and DRV2[XOFF:XOFF + 7] == b'[ "$VRC' and "a8f2b8ca" in DRV2.decode("utf-8") and b"a8f2bca" not in DRV2, (V1B, V2AB, V2B, XOFF)
# 只读审查（review44-1，在 e7bf9ef2 上）
REV, RVT = ext("reviews/review44-1.md"); RVL = len(REV.rstrip(NL).split(NL)); RVS = sha16b(REV); assert RVS == "a54290af14614619" and RVT == "15:53:39", (RVS, RVT)
assert REV.startswith("通过；阻塞 0 条、不阻塞 5 条。") and RVL == 112 and all(k in REV for k in ("**N1｜", "**N2｜", "**N3｜", "**N4｜", "**N5｜")), (RVL, REV[:30])
RPD = rd(Q + "review44-1-prompt.final.md"); RPS = sha16(Q + "review44-1-prompt.final.md"); RPM = time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(Q + "review44-1-prompt.final.md")))
assert len(RPD.rstrip(NL).split(NL)) == 13 and "e7bf9ef2" in RPD, len(RPD.rstrip(NL).split(NL))
# 复查（review44-2，在 b21575cf 上；同一位审查者，接着上一次的上下文）
REV2, RV2T = ext("reviews/review44-2.md"); RVL2 = len(REV2.rstrip(NL).split(NL)); RVS2 = sha16b(REV2)
assert REV2.startswith("通过；阻塞 0 条、不阻塞 3 条。") and RVL2 == 89 and all(k in REV2 for k in ("**M1｜", "**M2｜", "**M3｜")) and RV2T == "16:24:31", (RVL2, RV2T)
RPD2 = rd(Q + "review44-2-prompt.final.md"); RPS2 = sha16(Q + "review44-2-prompt.final.md"); RPM2 = time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(Q + "review44-2-prompt.final.md")))
assert len(RPD2.rstrip(NL).split(NL)) == 12 and "b21575cf" in RPD2, len(RPD2.rstrip(NL).split(NL))
# M1 的依据：作者会话记录里那一次失败的摘录（patches/extract-tpl-failure.py 写的；原件 decompress-b56.txt 没有入库）
TPX = rd(Q + "tpl-failure-b56.txt"); TXL = len(TPX.rstrip(NL).split(NL))
assert TXL == 47 and TPX.startswith("作者会话记录里的一次失败（摘录）") and "前 2026-12-12 14:08:36，后 2026-12-12 14:18:43" in TPX, (TXL, TPX[:40])
assert TPX.count("Error: code run failed (exception): Unterminated template") == 1 and chr(34) + "description" + chr(34) + ":" + chr(34) + "Apply sixth-commit changes to page builder" + chr(34) in TPX and "一共 1 次" in TPX, TPX[200:420]
ext("patches/accept-run.sh")      # 树外的原件（/tmp/r38-run）：在就和树里入库的那一份比一下（M3）
S7f = [s for s in ACf["steps"] if s["name"].startswith("07-")][0]; assert "RESULT: PASS" in S7f["rest"]
# ---------------- README
A("# m35 · PR #77 合并后的回测；入库的验收清单在合并提交上重跑")
A("")
A("这一页是第 43 轮收尾（PR #78）的证据。合并记录（" + T("merge.txt") + "）和读数都是脚本（" + T("patches/mk35.py") + "）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。PR #77 一共六个提交：" + T("e010848e") + "（m33 和文档）、" + T("faa6dbdf") + "、" + T("ae0bedae") + "（K-083 的改法和测试）、" + T(FOUR) + "（m34 第一版和文档）、" + T(FIFTH) + "（只读审查的处置）、" + T(SH) + "（复查的处置）。第一个提交 " + T("e7bf9ef2") + " 之后做了只读审查（第 5 节），第二个提交 " + T("b21575cf") + " 之后做了复查（5.1 节）；这一页在第三个提交里重出。")
A("")
A("回测跑了两遍。第一遍（" + T(PYTf[-8:]) + " 起跑）的裁决是 FAIL，有两个原因（第 4 节）：驱动是第六个提交之前写的（13:50，那时最新的核对脚本就是它调的那个），核对脚本那一步调的还是 " + T("verify-r35.sh") + "（只适用于 " + T(FIFTH) + "），在合并提交上 FAIL；清单跑着的时候驱动被原地重写，收尾读乱了几行。回测的各项本身都过了。驱动只改了核对脚本那一处，整个再跑一遍（第二遍起跑之后没有再碰驱动文件）；下面第 2、3 节是第二遍的数（" + T(PYT0[-8:]) + " 起跑）。")
A("")
A("## 1. 合并")
A("")
A("合并提交 " + T(MC) + "（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "，就是当地的 14:21:10）；父提交是 " + T(PM) + "（主线，PR #76 的合并提交）和 " + T(SH) + "（PR #77 的头）；合并提交的树和 " + T(SH) + " 的相同。合并之前那一刻（14:20:52）gh 报的是头 " + T(SH) + "、MERGEABLE、CLEAN、base main，主线是 " + T(PM) + "——作者在屏幕上看到的，没有留下输出文件；这一页用的是合并之后读的那一份（" + T("pr-merge.json") + "）。")
A("")
A("scripts/、app/ 相对 " + T(PM) + " 的改动：" + T(STAT) + "——" + "、".join(T(c) for c in CHANGED) + "。产品代码（app/）没动；清单第 7 步用的判据脚本（" + T("m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh") + "，在 work/ 的证据目录里）改了，是 K-083。合并记录全文（提交、父提交、树、git log、gh 的那一份 json）在 " + T("merge.txt") + "。")
A("")
A("## 2. 合并后回测（第二遍；都在合并提交的干净检出上）")
A("")
A("游离检出 /tmp/bot-wt/r42pm77，在 " + T(MC) + " 上，跑之前 " + T("git status --porcelain") + " 为空；驱动是 " + T("patches/post-merge-77.sh") + "（第二版；作者的输出在 " + T("driver.out") + "）。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。")
A("")
A("| 项 | 结果 | 起跑时刻、负载（1、5、15 分钟） | 原件 |")
A("|---|---|---|---|")
A("| 全量 pytest（" + T("scripts/tests") + "） | " + T(PYS) + "，rc=0 | " + T(PYT0[-8:]) + "，" + T(PYL0) + " | " + T("pytest.txt") + " |")
A("| model_check | " + T(MCS) + "，rc=0 | " + T(MCT) + " | " + T("model-check.txt") + " |")
A("| 三个文档守卫 | " + T(GSUM) + "，rc=0 | " + T(GT) + " | " + T("doc-guards.txt") + " |")
A("| 入库的核对脚本 " + T("m34/patches/verify-r36.sh") + " | PASS：docs-r43b.py「" + VB.split("；", 2)[2] + "」；docs-r43c.py「" + VC.split("；", 2)[2] + "」；docs-r43d.py「" + VD.split("；", 2)[2] + "」，再干跑「" + VDD.split("；", 1)[1] + "」；六个文档和提交里的逐字节相同；m34 重出一样（" + VM.split("（", 1)[1].rstrip("）") + "） | " + T(VT) + " | " + T("verify.txt") + "、" + T("verify/verify.out") + " |")
A("| m1 到 m34 的清单 | 11 个目录 " + T("sha256sum -c") + " 都是 rc=0 | — | " + T("sums.txt") + " |")
A("")
A("合并提交的树和 " + T(SH) + " 的相同，所以这些数也应该和合并前在 " + T(FIFTH) + " 上预跑的那一遍一样（那时 " + T(SH) + " 还没有提交；第 6 个提交只动 m34 和文档）：预跑是 " + T(PRS) + "，rc=0（" + T("pre-merge-pytest.txt") + "；" + T(PRT0[-8:]) + " 起跑，负载 " + T(PRL0) + "）。")
A("")
A("## 3. 入库的验收清单在合并提交上整遍重跑（第二遍）")
A("")
A("K-083 改的就是这份清单（m15 的 " + T("scripts/accept.sh") + "）第 7 步用的判据脚本，所以合并之后整遍重跑。驱动是 " + T("patches/accept-run.sh") + "：在同一个干净检出（" + T(MC) + "）上，带 key、起图形界面；第 11、12 步按新人走的路，clone 的是公开仓库当时的主干——" + T(AC2["clone"].split("：", 1)[1].split("（")[0]) + "，克隆到的提交是 " + T(AC2["repo"]) + "，就是合并提交。起跑 " + T(AC2["t0"]) + "、收 " + T(AC2["t1"]) + "（14 步自己的用时之和是 " + T(str(AC2["tot"] // 60) + " 分 " + str(AC2["tot"] % 60) + " 秒") + "）" + "；起跑时 Xvfb=0、负载 " + T(AC2["l0"]) + "，跑完后 Xvfb=0、负载 " + T(AC2["l1"]) + "（" + T("accept/driver.out") + "）。")
A("")
A("| 步骤 | rc（期望） | 和期望 | 用时（秒） | 结果那一行的后半 |")
A("|---|---|---|---|---|")
for s in AC2["steps"]:
    A("| " + T(s["name"]) + " | " + s["rc"] + "（" + s["want"] + "） | " + s["same"] + " | " + s["sec"] + " | " + re.sub(r"运行目录 .*$", "运行目录 …", s["rest"].replace("|", "/").replace(chr(9), " "))[:400] + " |")
A("")
A(T(AC2["end"]) + "；" + T(AC2["cnt"]) + "。原件：" + T("accept/summary.txt") + "（14 步的结果）、" + T("accept/run.out") + "（清单自己的输出）、" + T("accept/driver.out") + "（起跑和收尾时的 Xvfb、负载）、" + T("accept/accept-driver.out") + "（驱动的收尾那几行）。")
A("")
A("第 7 步跟着整遍清单在界面上跑，RESULT: PASS，" + S7L["sec"] + " 秒；改后的判据脚本头一回这样跑是第一遍（" + S7f["sec"] + " 秒）。")
A("")
A("## 4. 第一遍：裁决是 FAIL，有两个原因")
A("")
A("第一遍用的驱动是 " + T("patches/post-merge-77-first.sh") + "（" + T(MTF) + " 写的：第五个提交之后、第六个提交之前，那时最新的核对脚本就是 " + T("verify-r35.sh") + "）。它的前四项和清单都过了（下表）。")
A("")
A("**原因一：核对脚本调错了（幻觉日志 H-266）。** 核对脚本那一步调的是 " + T("verify-r35.sh") + "——第五个提交的核对脚本，比的是那一个提交的 m34（133 行 51 个文件），在合并提交上对不上，所以 " + T(VF) + "。这一步的输出在 " + T("first/verify.txt") + "、" + T("first/verify/verify.out") + "。第二版驱动的头注释里写的是「第五、六个提交把核对脚本换成 verify-r36.sh」，不准——只有第六个提交换了；那个文件第二遍跑完之后没有再动（它的修改时刻是一个证据），就不改了。")
A("")
A("**原因二：跑着的时候驱动被原地重写了，收尾读乱（幻觉日志 H-267、H-268）。** 清单那一遍 " + T(ACf["t0"]) + " 起跑。作者先后改了两次：先 " + T("cp -p") + " 另存第一版（" + T("post-merge-77-first.sh") + "），再用 Python 的 " + T('open(…, "w")') + " 把驱动原地重写成第二版——头注释里带着一个笔误 a8f2bca；" + T(MT) + " 又用 " + T("sed -i") + " 把笔误补成 a8f2b8ca（两次相隔 11 秒：副本的 ctime 是 14:27:46，复查 review44-2 量的；打包恢复之后 ctime 会变，脚本不断言它）。原地进行重写，正在跑的 bash 手里那一份就换了内容；" + T("sed -i") + " 是换文件（新的 inode），它手里一直是少 1 个字节的那一版（" + str(V2AB) + " 个字节，入库的第二版是 " + str(V2B) + " 个）。bash 是边读边执行的：清单跑完（" + T(ACf["t1"]) + "）之后，它从第 43 行之后的读出位置（第 " + str(XOFF) + " 个字节）接着读手里的那一版，那个位置落在裁决那一行的中间——" + T('"$VRC"') + " 的引号前，VRC 的值就是第一版核对脚本留下的 " + T("verify-r35 rc=1") + "，于是有了第 9 行那一句 " + T("line 44: verify-r35 rc=1: command not found") + "；接着又把「验收清单起跑」和调用 " + T("accept-run.sh") + " 的两行各执行了一遍。第二次调用被 " + T("accept-run.sh") + " 拒了（目录里已经有跑过的记录，退出码 2），它那一句提示被驱动的重定向写进 " + T("first/accept-driver.out") + "，把第一遍的那一份盖掉了；那一份只是 " + T("run.out") + " 末四行的副本，内容还在。")
A("")
A("所以第一遍的 " + T("driver.out") + " 里：第 8 行（" + T(ACf["t0"]) + " 起跑）和清单自己的输出是那一遍的；第 11 行「验收清单：rc=2」记的是第二次被拒的那一次的退出码，不是清单的结果；第 9、10 行是读乱多出来的。清单自己的文件（" + T("first/accept/run.out") + "、" + T("first/accept/summary.txt") + "、" + T("first/accept/driver.out") + "）没有被碰，是完整的（下表最后一行）。")
A("")
A("这几句是实测和重放出来的。" + T("patches/exp-rewrite.sh") + "（输出 " + T("exp-rewrite.out") + "）在一个 6 行的小脚本上实测机制：趁 " + T("sleep 2") + " 的时候原地进行重写，sleep 之后 bash 先执行到半截的一句（command not found），又把新文件里从「起跑」那一行起的几行执行了一遍；写成新文件再 " + T("mv") + " 盖上来，不受影响。" + T("patches/exp-rewrite-driver.py") + "（输出 " + T("exp-rewrite-driver.out") + "）把这一份驱动的收尾重放一遍：按入库的两份驱动，把会动真文件的每一行换成等长的空操作（读出位置不变），趁第 43 行在跑的时候改脚本——原地写成少 1 个字节的那一版（情形 A），出第 9 行那一句和后面五行，和 " + T("first/driver.out") + " 第 8 到 13 行一一对应；原地写成入库的第二版（情形 B）没有那一句报错；写成新文件再 " + T("mv") + " 盖上来（情形 C）收尾只有一遍。只读审查的 N1（第 5 节）说按入库的两份重放不出第 9 行，差的就是那 1 个字节——第一稿在这里写的「先执行到半截的一句」当时并没有对这一份驱动重放过（H-268）。第二遍起跑之后没有再碰驱动文件（它的修改时刻就是上面那个）。")
A("")
A("| 项 | 第一遍 |")
A("|---|---|")
A("| 全量 pytest | " + T(PYSf.group(1)) + "（" + T(PYTf[-8:]) + " 起跑，负载 " + T(PYLf) + "；" + T("first/pytest.txt") + "） |")
A("| model_check | " + T(MCSf) + "（" + T(MCTf) + "；" + T("first/model-check.txt") + "） |")
A("| 三个文档守卫 | " + T(GSf) + "（" + T(GTf) + "；" + T("first/doc-guards.txt") + "） |")
A("| m1 到 m34 的清单 | 11 个目录 " + T("sha256sum -c") + " 都是 rc=0（" + T("first/sums.txt") + "） |")
A("| 入库的核对脚本 | " + T("verify-r35.sh") + " FAIL（rc=1；逐行见下表） |")
A("| 入库的验收清单整遍重跑（" + T(ACf["t0"]) + "–" + T(ACf["t1"]) + "；清单自己的输出，没被碰） | " + T(ACf["cnt"]) + "，" + T(ACf["end"].split(" 代理口")[0]) + "；克隆到的提交 " + T(ACf["repo"]) + "（" + T("first/accept/") + "） |")
A("| 驱动里「验收清单」那一项 | " + T("rc=2") + "——第二次（被拒的）调用的退出码，读乱的结果；不是清单的结果 |")
A("")
A("| " + T("first/verify.txt") + " 里的各行（第一遍调错的那个核对脚本） | 结果 |")
A("|---|---|")
for x in VfD:
    lab, val = x.split("：", 1) if "：" in x else ("六个文档", x)      # 没有冒号的那一行是「六个文档和提交里的不一样」
    A("| " + T(lab) + " | " + val.replace("|", "/") + " |")
A("")
A("合并之后这份清单在界面上跟着整遍跑了两遍（第一遍、第二遍），第 7 步两遍都是 RESULT: PASS（" + S7f["sec"] + " 秒、" + S7L["sec"] + " 秒）。")
A("")
A("## 5. 只读审查（review44-1，在 " + T("e7bf9ef2") + " 上）")
A("")
A("第一个提交 " + T("e7bf9ef2") + " 入库之后、合并之前派的只读审查（review-r44a，另一家厂商的模型，全新的小上下文；任务书 " + T("reviews/review44-1-prompt.md") + "，sha16 " + T(RPS) + "，mtime " + T(RPM) + "；结论 " + T("reviews/review44-1.md") + "，" + str(RVL) + " 行，sha16 " + T(RVS) + "，mtime " + T(RVT) + "）。结论：**通过，阻塞 0 条、不阻塞 5 条**。")
A("")
A("它核过的：m35 里 31 个带来源的文件和原件逐字节相同；第二遍 PASS、两遍清单 14 步一致都有原件；抽 12 组数回到原件；文件表和目录一一对应；在干净检出里三个守卫 37 passed、十二个目录的清单、" + T("verify-r37.sh") + " PASS；" + T("verify-r35.sh") + " 在 " + T(MC) + " 上重跑，输出和 " + T("first/verify.txt") + " 相同（它把这一步比的是什么说准了：红 9 条、27 passed 都成立，对不上的是七个变异各自的红数——脚本要的是第五个提交的 [0, 5, 5, 3, 1, 4, 1]，合并提交上是 [0, 5, 5, 3, 1, 1, 1]）；给 " + T("patches/mk35.py") + " 解析清单的那一段喂了 5 个改坏的 run.out，都被拦下；把驱动逐行换成等长的空操作做重放。它没核的：全量 pytest 和验收清单没有重跑（要 key、要起界面）。")
A("")
A("| 条 | 它指出的 | 处置（第二个提交） |")
A("|---|---|---|")
A("| N1 | 第一遍 " + T("first/driver.out") + " 第 9 行那一句，按入库的两份驱动重放不出来（读出位置差 2 个字节）；README、H-267、PR 正文把成因写成了已查清 | 查清了：两份之间还有一版（原地重写的、少 1 个字节），见第 4 节；把中间那一版重建出来重放，六行全对上（" + T("patches/exp-rewrite-driver.py") + "）；README 第 4 节和 H-267 改准，记 H-268；复查里它自己换了 10 种改法再核（5.1 节） |")
A("| N2 | H-265 的「何时」写成「写第六个提交的脚本时」，和提交说明、脚本的修改时刻对不上 | 第二个提交里改成「写 PR #78 第一笔的脚本时」、记 H-269；复查 M1 指出这是照着弱的推断改的，第三个提交改回并写明（5.1 节） |")
A("| N3 | 第一遍的 model_check、文档守卫、清单三项只有汇总行入库，原件还只在 /tmp | 三份原件补进来（" + T("first/model-check.txt") + "、" + T("first/doc-guards.txt") + "、" + T("first/sums.txt") + "），第 4 节那张表的每一行都有原件 |")
A("| N4 | 提交说明里「第 7 步 RESULT: PASS（42 秒）。」重复了一遍 | 不 amend（会换提交号，PR 正文里已经写了第一个提交的号）；记 H-270，第二个提交的说明里不重复 |")
A("| N5 | work/LOG.md 合并那一句把「gh 报 MERGEABLE、CLEAN」写成既成事实，没写那一下没有留输出 | 那一句后面补「（那一下没有留输出文件）」；事实没有错，不进幻觉日志 |")
A("")
A("它另记了一条可记可不记的：第二版驱动的头注释里「第五、六个提交把核对脚本换成 verify-r36.sh」不准（只有第六个提交换了），第 4 节已经说明并保留原样。")
A("")
A("### 5.1 复查（review44-2，在 " + T("b21575cf") + " 上）")
A("")
A("第二个提交入库之后请的复查：还是 review-r44a 那一位（接着上一次的上下文），只核第二个提交；16:09:39 发的任务书 " + T("reviews/review44-2-prompt.md") + "（sha16 " + T(RPS2) + "，mtime " + T(RPM2) + "，12 行），结论 " + T("reviews/review44-2.md") + "（" + str(RVL2) + " 行，sha16 " + T(RVS2) + "，mtime " + T(RV2T) + "）。结论：**通过，阻塞 0 条、不阻塞 3 条**。")
A("")
A("它核过的：N1 的答复——重放脚本是从入库的两份驱动出发的，三处替换和会话记录里第一条命令的原文一致；它从入库的两份重跑，输出相同。它自己换了 10 种改法再核（都是原地重写、读出位置都是第 " + str(XOFF) + " 个字节）：只有落点之前少 1 个或 2 个字节能重放出那六行——少 1 个落在引号前的空格上（手里那一版），少 2 个落在引号上，出的是同一句；少 3 个、4 个是别的报错，多 1 个、2 个和改在落点之后的都不出那句。上一轮它只试了少 2 个，说的「差 2 个字节」漏了少 1 个那一种。N3、N4、N5 的处置对（" + T("first/") + " 三份和原件逐字节相同；第一个提交说明里重复的那一句在模板里就有；work/LOG.md 合并那一句已经补上）。干净检出里 " + T("verify-r38.sh") + " PASS（16:15:21–16:15:22）、十二个目录的 " + T("sha256sum -c") + " 都是 rc=0、三个守卫 37 passed；抽 10 组数回到原件；第二个提交带来源的 7 个新文件和原件逐字节相同。它没核的：全量 pytest 和验收清单没有重跑；三次模板字符串失败里另外两次的时间看不到。")
A("")
A("| 条 | 它指出的 | 处置（第三个提交） |")
A("|---|---|---|")
A("| M1 | H-265 的「何时」和 H-269 现在的说法不对：它上一轮的 N2 是拿这一笔脚本的修改时刻去推没落盘的失败，推错了；作者没有对照记录就照改 | 翻会话记录：能在记录里核到的一次（反引号那一次，Unterminated template）出在 14:08:36 到 14:18:43 之间、给第六个提交的页面脚本打补丁的时候，在合并之前——摘录在 " + T("author/tpl-failure-b56.txt") + "（" + T("patches/extract-tpl-failure.py") + " 从解出来的那一块里摘的；原件没有入库）；另两次不在解出来的那一块里，没有可核的记录。H-265 的「何时」改回并写明哪一次有记录；H-269 改成实际发生的事（编号不动）；这一节上面的 N2 那一行、work/LOG.md、PR 正文同步 |")
A("| M2 | 「一分钟之后用 sed -i」不准：副本的 ctime 是 14:27:46，sed -i 是 " + T(MT) + "，相差 11 秒（H-267、H-268、work/LOG.md、PR 正文两处） | 都改成「11 秒之后」；第 4 节写明这个数是它量的、脚本不断言它；记 H-271 |")
A("| M3 | " + T("patches/mk35.py") + " 还读 /tmp/r39-run 里的审查结论和 /tmp/r38-run 里的 " + T("accept-run.sh") + "，复现那一句和 " + T("verify-r38.sh") + " 的头注释只写「要 /tmp/r43-run 在」——原件一清掉，干净检出里的核对就会失败 | " + T("patches/mk35.py") + " 对树外的这几份原件改成「在就和树里入库的那一份逐字节比（修改时刻也比），不在就只用树里的」；复现那一句和 " + T("verify-r39.sh") + " 的头注释写明；核对是 " + T("patches/ext-test.py") + "（四种情形）；记 H-272 |")
A("")
A("它另记了一条可记可不记的：" + T("patches/mk35.py") + " 里一句注释还是旧说法「驱动先执行到半截的一句」，一并改准。")
A("")
A("第三个提交的入库脚本是 " + T("patches/build-49.sh") + "、核对脚本是 " + T("patches/verify-r39.sh") + "、文档脚本是 " + T("patches/docs-r43g.py") + "、提交说明是 " + T("patches/msg-r43g.txt") + "（前两个提交的不动）。")
A("")
A("## 6. 没做的")
A("")
A("- 演示只跑 ×1（两遍都是）。演示 3 遍、20 单元这一轮没有重跑：PR #77 没动演示脚本和 soak 的判据（只动了上面那两个文件），第 42 轮在 " + T(PM) + " 上跑过的那两样还在 m33 里。")
A("- 这一遍没有单独收界面截图：清单第 7 步自己看的三处（预设页、插件行、Bot 的预设下拉）只留了输出里的三行。")
A("- 主工作区还没有快进到 " + T(MC) + "（另一个会话的暂存区里还有文件）。")
A("- 第三个提交按约定不再单独复查（只读审查通过之后的处置提交，只动 m35 和三个文档；入库脚本和核对脚本照前两个提交的样子）。")
A("- H-265 里三次失败中另两次的时间没有可核的记录（更早的会话块没有解出来），条目里只写能核到的那一次。")
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
SRC = [("merge.txt", None), ("pr-merge.json", Q + "pr-merge.json"), ("driver.out", Q + "postmerge77.out"),
       ("pytest.txt", P + "pytest.txt"), ("pre-merge-pytest.txt", PRE + "pytest.txt"), ("model-check.txt", P + "model-check.txt"), ("doc-guards.txt", P + "doc-guards.txt"),
       ("verify.txt", P + "verify.txt"), ("verify/verify.out", P + "verify/verify.out"), ("sums.txt", P + "sums.txt"),
       ("accept/summary.txt", P + "accept/summary.txt"), ("accept/run.out", P + "accept/run.out"), ("accept/driver.out", P + "accept/driver.out"), ("accept/accept-driver.out", P + "accept-driver.out"),
       ("first/driver.out", Q + "postmerge77-first.out"), ("first/pytest.txt", F + "pytest.txt"), ("first/verify.txt", F + "verify.txt"), ("first/verify/verify.out", F + "verify/verify.out"),
       ("first/accept/summary.txt", F + "accept/summary.txt"), ("first/accept/run.out", F + "accept/run.out"), ("first/accept/driver.out", F + "accept/driver.out"), ("first/accept-driver.out", F + "accept-driver.out"),
       ("patches/mk35.py", Q + "mk35.py"), ("patches/build-47.sh", Q + "build-47.sh"), ("patches/verify-r37.sh", Q + "verify-r37.sh"),
       ("patches/docs-r43e.py", Q + "docs-r43e.py"), ("patches/msg-r43e.txt", Q + "msg-r43e.txt"),
       ("patches/post-merge-77.sh", Q + "post-merge-77.sh"), ("patches/post-merge-77-first.sh", Q + "post-merge-77-first.sh"), ("patches/accept-run.sh", None),      # 树外的原件（M3）：ext() 里比
        ("patches/exp-rewrite.sh", Q + "exp-rewrite.sh"), ("exp-rewrite.out", Q + "exp-rewrite.out"),
        ("first/model-check.txt", F + "model-check.txt"), ("first/doc-guards.txt", F + "doc-guards.txt"), ("first/sums.txt", F + "sums.txt"),
        ("patches/exp-rewrite-driver.py", Q + "exp-rewrite-driver.py"), ("exp-rewrite-driver.out", Q + "exp-rewrite-driver.out"),
        ("reviews/review44-1.md", None), ("reviews/review44-1-prompt.md", Q + "review44-1-prompt.final.md"),
        ("patches/build-48.sh", Q + "build-48.sh"), ("patches/verify-r38.sh", Q + "verify-r38.sh"), ("patches/docs-r43f.py", Q + "docs-r43f.py"), ("patches/msg-r43f.txt", Q + "msg-r43f.txt"), ("reviews/review44-2.md", None), ("reviews/review44-2-prompt.md", Q + "review44-2-prompt.final.md"),
         ("author/tpl-failure-b56.txt", Q + "tpl-failure-b56.txt"), ("patches/extract-tpl-failure.py", Q + "extract-tpl-failure.py"),
         ("patches/build-49.sh", Q + "build-49.sh"), ("patches/verify-r39.sh", Q + "verify-r39.sh"), ("patches/docs-r43g.py", Q + "docs-r43g.py"), ("patches/msg-r43g.txt", Q + "msg-r43g.txt"),
         ("patches/ext-test.py", Q + "ext-test.py")]
DESC = {"merge.txt": "合并记录（mk35.py 用 git 和 pr-merge.json 生成）", "pr-merge.json": "合并之后读到的 gh pr view 77 的那一份",
        "driver.out": "post-merge-77.sh（第二遍）的输出：回测的汇总行和验收清单那一遍的收尾",
        "pytest.txt": "第 2 节的全量输出", "pre-merge-pytest.txt": "合并前的预跑（a8f2b8ca 的干净检出上）", "model-check.txt": "第 2 节的 model_check 输出", "doc-guards.txt": "第 2 节的三个文档守卫",
        "verify.txt": "入库的核对脚本 verify-r36.sh 在合并提交上的输出和退出码（第二遍）", "verify/verify.out": "它自己写的那一份汇总", "sums.txt": "m1 到 m34 的 sha256sum -c",
        "accept/summary.txt": "第 3 节：清单 14 步的结果", "accept/run.out": "第 3 节：清单自己的输出", "accept/driver.out": "第 3 节：起跑和收尾时的 Xvfb、负载", "accept/accept-driver.out": "第 3 节：驱动的收尾",
        "first/driver.out": "第一遍驱动的输出（裁决是 FAIL：核对脚本调错；第 9 到 11 行是跑着的时候驱动被原地重写、收尾读乱的结果）", "first/pytest.txt": "第一遍的全量输出", "first/verify.txt": "第一遍调错的 verify-r35.sh 的输出", "first/verify/verify.out": "它自己写的那一份汇总",
        "first/accept-driver.out": "第一遍里被盖掉的那一份：只剩第二次（被拒的）调用的一句提示（H-267）", "first/accept/summary.txt": "第一遍清单 14 步的结果", "first/accept/run.out": "第一遍清单自己的输出", "first/accept/driver.out": "第一遍起跑和收尾时的 Xvfb、负载",
        "mk35.py": "入库和写这一页", "build-47.sh": "第一个提交的入库脚本（在 4eedec91 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
        "verify-r37.sh": "第一个提交的核对脚本：六个文档退回 4eedec91 的状态重放 docs-r43e.py，要和提交里的逐字节相同；m35 重出一样",
        "docs-r43e.py": "第一个提交的文档脚本", "msg-r43e.txt": "第一个提交的提交说明（第 3 条末尾有一句重复——只读审查的 N4，没有回改）", "post-merge-77.sh": "合并后回测的驱动（第二遍；第 2、3 节）", "post-merge-77-first.sh": "合并后回测的驱动的第一版（第 4 节）", "accept-run.sh": "在干净检出上跑入库的验收清单的驱动（和第 42 轮用的同一份，没有改；原件在 /tmp/r38-run/，不在时只用树里的这一份）",
         "exp-rewrite.sh": "实测：正在跑的 bash 脚本被原地重写、被换文件，各会怎样（第 4 节）", "exp-rewrite.out": "实测的输出（两种情形）",
         "model-check.txt": "第 2 节的 model_check 输出", "first/model-check.txt": "第一遍的 model_check 输出（只读审查 N3 之后补进来）", "first/doc-guards.txt": "第一遍的三个文档守卫（同上）", "first/sums.txt": "第一遍 m1 到 m34 的 sha256sum -c（同上）",
         "exp-rewrite-driver.py": "把这一份驱动的收尾重放一遍（第 4 节；只读审查 N1 的答复）", "exp-rewrite-driver.out": "重放的输出（三种情形）",
         "review44-1.md": "只读审查的结论（在 e7bf9ef2 上；第 5 节；原件在 /tmp/r39-run/keep/，不在时只用树里的这一份）", "review44-1-prompt.md": "只读审查的任务书",
         "build-48.sh": "第二个提交的入库脚本（在 e7bf9ef2 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
         "verify-r38.sh": "第二个提交的核对脚本：六个文档退回 4eedec91，依次重放 docs-r43e.py、docs-r43f.py，要和提交里的逐字节相同；m35 重出一样",
         "docs-r43f.py": "第二个提交的文档脚本", "msg-r43f.txt": "第二个提交的提交说明", 
         "review44-2.md": "复查的结论（在 b21575cf 上；5.1 节；原件在 /tmp/r39-run/keep/，不在时只用树里的这一份）", "review44-2-prompt.md": "复查的任务书",
         "tpl-failure-b56.txt": "作者会话记录里「Unterminated template」那一次失败的摘录（5.1 节 M1 的依据；原件没有入库）", "extract-tpl-failure.py": "从会话记录里摘那一段的脚本",
         "build-49.sh": "第三个提交的入库脚本（在 b21575cf 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名）",
         "verify-r39.sh": "第三个提交的核对脚本：六个文档退回 4eedec91，依次重放 docs-r43e.py、docs-r43f.py、docs-r43g.py，要和提交里的逐字节相同；m35 重出一样",
         "docs-r43g.py": "第三个提交的文档脚本", "msg-r43g.txt": "第三个提交的提交说明",
         "ext-test.py": "M3 的核对：树外的原件不在时改读树里入库的那一份（重出来的一样），在但不一样时拦下（四种情形）"}
for rel, src in SRC:
    A("| " + T(rel) + " | " + DESC[rel if rel in DESC else rel.split("/")[-1]] + " |")      # patches/ 下的在 DESC 里按文件名记
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里（要 /tmp/r43-run 在。两份审查结论和 " + T("patches/accept-run.sh") + " 的原件在 /tmp/r39-run/keep/、/tmp/r38-run/ 下：在就和树里入库的那一份逐字节比，不在就只用树里的——它们清掉之后这里照样跑得通）：")
A("")
A(FENCE)
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的")
A("bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/verify-r39.sh . /tmp/m35-verify   # 六个文档退回 4eedec91，依次重放 docs-r43e.py、docs-r43f.py、docs-r43g.py；m35 重出一样")
A("bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/post-merge-77.sh 4eedec91   # 第 2、3 节整个再跑一遍（要 key；约 30 分钟；会开游离检出 /tmp/bot-wt/r42pm77、写 /tmp/r43-run/postmerge77/）")
A("bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/exp-rewrite.sh /tmp/exp-rewrite.out   # 第 4 节的实测，几秒钟（在临时目录里做，不动别的文件）")
A("python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/extract-tpl-failure.py   # 5.1 节 M1 的摘录重出一遍（要 /tmp/r43-run/decompress-b56.txt 在；写 /tmp/r43-run/tpl-failure-b56.txt）")
A("python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/ext-test.py .   # M3：树外的原件不在、被改过各会怎样（把 mk35.py 拷到临时目录里改了路径跑，几秒钟；不动检出里的文件）")
A("python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/exp-rewrite-driver.py work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/post-merge-77-first.sh work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/post-merge-77.sh /tmp/exp-rewrite-driver.out   # 第 4 节的重放，几秒钟（同上）")
A(FENCE)
A("")
A("m35 里的文件重出：" + T("python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/mk35.py .") + "（不带 --write 只比对）。")
A("")
A("清单的驱动 " + T("patches/accept-run.sh") + " 写死了 /tmp/bot-demo-047 下的 0.4.7 AppImage 和它的解包目录（squashfs-root）；上面跑清单那一条命令要它们在。")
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
        if src is not None: shutil.copyfile(src, D + rel)
    io.open(D + "merge.txt", "w", encoding="utf-8").write(MERGE)
for rel, src in SRC:
    if src is not None and os.path.exists(D + rel):
        assert open(D + rel, "rb").read() == open(src, "rb").read(), ("入库之后被换掉了", rel)
NF = sum(len(f) for _, _, f in os.walk(D))      # 目录里现在的文件数（重出之后含 merge.txt、README.md；清单是之后另出的）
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
    print("m35 的 README 还没有"); sys.exit(1)
