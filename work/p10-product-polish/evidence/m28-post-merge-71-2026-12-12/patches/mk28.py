#!/usr/bin/env python3
"""m28 入库，并写这一页的 README（第 39 轮）。用法：mk28.py <仓库> [--write]
收进来（原样拷贝；已经有了且内容相同就不动，不同就报错，除非带 --write）：
  /tmp/r38-run/postmerge71/ 的两份输出、/tmp/r38-run/post-merge71.sh、/tmp/r39-run/ 下的脚本 -> 本目录和 patches/
  /tmp/bot-r39-demo-pub、/tmp/bot-r39-demo-local（演示 3 遍的运行目录）-> demo-public/、demo-local/；跳过 home0/（克隆下来的仓库），
    .log 改名成 -log.txt（仓库的 .gitignore 不收 .log）；另收 /tmp/r39-run/demo-*/ 里的 driver.out、demo.out；
    克隆目录的 HEAD 和工作区状态在收的时候核一次、记成 clone-head.txt（原件删了以后这一页还能重出）。
  /tmp/r39-k079/out（K-079 实测的输出）-> k079/；跳过每个例子的 clone/ 目录（里面是克隆下来的仓库，.git/config 带着假令牌）。
  /tmp/r39-review1/review-1.md、/tmp/r39-run/review1-prompt.md、/tmp/r39-run/tdd/*.txt（第一次复核的结论、任务书、先红后绿的输出）-> reviews/、tdd/。
  /tmp/r39-review2/review-2.md、/tmp/r39-run/review2-prompt.md（第二次复核的结论、任务书）和 tdd-19 的三个输出 -> reviews/、tdd/。
  /tmp/r39-review3/review-3.md、/tmp/r39-run/review3-prompt.md（第三次复核的结论、任务书）和 guard-20 -> reviews/、tdd/。
README 里的数都从这些文件和 git 里读，不手写；文件数数本目录里除 README.md 和 SHA256SUMS 之外的文件（定稿时现算）。
不带 --write：只报会不会动；这一页已经有了的话，再和重出来的一份逐字节比。"""
import io, os, re, subprocess, sys
from datetime import datetime
from zoneinfo import ZoneInfo
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
NL = chr(10); BT = chr(96); FENCE = BT * 3
REL = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12"
D = R + "/" + REL + "/"
MERGE, BASE, REVIEWED = "1f3f874c", "5b536066", "9cc786c8"
M26 = BT + "work/p10-product-polish/evidence/m26-clone-source-2026-12-11" + BT
M27 = BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11" + BT
def g(*a): return subprocess.check_output(["git", "-C", R] + list(a)).decode("utf-8").strip()
FULL = g("rev-parse", MERGE)
SHORT7 = g("rev-parse", "--short=7", MERGE)
changed = []
def put(rel, data):
    dst = D + rel
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    old = open(dst, "rb").read() if os.path.exists(dst) else None
    if old == data:
        return
    assert old is None or WRITE, rel + " 已经有了、内容不同；确认要换就带 --write"
    changed.append(("收进  " if old is None else "换掉  ") + rel)
    if WRITE:
        open(dst, "wb").write(data)
def bring(src, rel): put(rel, open(src, "rb").read())
def bring_tree(src, rel, skip):
    for root, dirs, files in os.walk(src):
        dirs[:] = sorted(x for x in dirs if x not in skip and x != "clone" and x != "__pycache__")
        for f in sorted(files):
            if f.endswith(".pyc"):
                continue
            p = os.path.join(root, f)
            r = os.path.relpath(p, src)
            if f.endswith(".log"):
                r = r[:-4] + "-log.txt"
            bring(p, rel + "/" + r)
SRC = [("pytest-main.txt", "/tmp/r38-run/postmerge71/pytest-main.txt"),
       ("model-check-main.txt", "/tmp/r38-run/postmerge71/model-check-main.txt"),
       ("patches/post-merge71.sh", "/tmp/r38-run/post-merge71.sh"),
       ("patches/demo39.sh", "/tmp/r39-run/demo39.sh"),
       ("patches/k079.sh", "/tmp/r39-run/k079.sh"),
       ("patches/k079-server.py", "/tmp/r39-run/k079-server.py"),
       ("patches/k079-real.sh", "/tmp/r39-run/k079-real.sh"),
       ("patches/k079-ghq.sh", "/tmp/r39-run/k079-ghq.sh"),
       ("patches/mk28.py", "/tmp/r39-run/mk28.py"),
       ("patches/docs-r39a.py", "/tmp/r39-run/docs-r39a.py"),
       ("patches/verify-r39.sh", "/tmp/r39-run/verify-r39.sh"),
       ("patches/docs-r39b.py", "/tmp/r39-run/docs-r39b.py"),
       ("patches/msg-r39a.txt", "/tmp/r39-run/msg-r39a.txt"),
       ("patches/msg-r39b.txt", "/tmp/r39-run/msg-r39b.txt"),
       ("patches/docs-r39c.py", "/tmp/r39-run/docs-r39c.py"),
       ("patches/msg-r39c.txt", "/tmp/r39-run/msg-r39c.txt"),
       ("patches/tdd-18.sh", "/tmp/r39-run/tdd-18.sh"),
       ("reviews/review-1.md", "/tmp/r39-review1/review-1.md"),
       ("reviews/review1-prompt.md", "/tmp/r39-run/review1-prompt.md"),
       ("tdd/tdd-18.txt", "/tmp/r39-run/tdd/tdd-18.txt"),
       ("tdd/green-18.txt", "/tmp/r39-run/tdd/green-18.txt"),
       ("tdd/guard-18.txt", "/tmp/r39-run/tdd/guard-18.txt"),
       ("patches/docs-r39d.py", "/tmp/r39-run/docs-r39d.py"),
       ("patches/msg-r39d.txt", "/tmp/r39-run/msg-r39d.txt"),
       ("patches/msg-r39e.txt", "/tmp/r39-run/msg-r39e.txt"),
       ("patches/tdd-19.sh", "/tmp/r39-run/tdd-19.sh"),
       ("reviews/review-2.md", "/tmp/r39-review2/review-2.md"),
       ("reviews/review2-prompt.md", "/tmp/r39-run/review2-prompt.md"),
       ("tdd/tdd-19.txt", "/tmp/r39-run/tdd/tdd-19.txt"),
       ("tdd/green-19.txt", "/tmp/r39-run/tdd/green-19.txt"),
       ("tdd/guard-19.txt", "/tmp/r39-run/tdd/guard-19.txt"),
       ("patches/docs-r39e.py", "/tmp/r39-run/docs-r39e.py"),
       ("reviews/review-3.md", "/tmp/r39-review3/review-3.md"),
       ("reviews/review3-prompt.md", "/tmp/r39-run/review3-prompt.md"),
       ("tdd/guard-20.txt", "/tmp/r39-run/tdd/guard-20.txt"),
       ("patches/docs-r39f.py", "/tmp/r39-run/docs-r39f.py"),
       ("reviews/recheck-1.md", "/tmp/r39-review3/recheck-1.md"),
       ("reviews/recheck1-prompt.md", "/tmp/r39-run/recheck1-prompt.md")]
for rel, src in SRC:
    bring(src, rel)
DEMO = [("demo-public", "/tmp/bot-r39-demo-pub", "/tmp/r39-run/demo-pub", "公开仓库（脚本默认的 clone 地址；克隆到的是当时公开仓库的主干）"),
        ("demo-local", "/tmp/bot-r39-demo-local", "/tmp/r39-run/demo-local", "本地检出（DEMO_CLONE_URL 指向被测的干净检出；路径照规矩不写）")]
for name, src, out, _ in DEMO:
    bring_tree(src, name, {"home0"})
    bring(out + "/driver.out", name + "/driver.out")
    bring(out + "/demo.out", name + "/demo.out")
    rel = name + "/clone-head.txt"
    if not os.path.exists(D + rel):
        home = src + "/home0/Hivebot"
        def hg(*a): return subprocess.check_output(["git", "-C", home] + list(a)).decode("utf-8").strip()
        put(rel, ("# 演示的运行目录 %s/home0/Hivebot（三遍共用的克隆）跑完之后核的\nHEAD %s\nstatus --porcelain 行数 %d\n"
                  % (name, hg("rev-parse", "HEAD"), len(hg("status", "--porcelain").splitlines()))).encode())
bring_tree("/tmp/r39-k079/out", "k079", set())

# ---------------- 回测那一段的数
pt = io.open(D + "pytest-main.txt", encoding="utf-8").read()
mc = io.open(D + "model-check-main.txt", encoding="utf-8").read()
PYSUM = re.search("[0-9]+ passed, [0-9]+ subtests passed in [0-9.]+s [(][0-9:]+[)]", pt).group(0)
PYRC = re.search("pytest rc=([0-9]+)", pt).group(1)
MCSUM = re.search("pass=[0-9]+ fail=[0-9]+", mc).group(0)
MCRC = re.search("model_check rc=([0-9]+)", mc).group(1)
T0 = re.search("[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9:]{8}", pt).group(0)
T1 = re.search("[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9:]{8}", mc).group(0)
LOAD = re.search("负载 ([0-9.]+ [0-9.]+ [0-9.]+)", pt).group(1)
assert pt.split(NL)[0].startswith("# 主工作区 main " + MERGE) and mc.split(NL)[0].startswith("# 主工作区 main " + MERGE), "两份输出不是在这个合并提交上跑的"
SAME_TREE = g("rev-parse", MERGE + "^{tree}") == g("rev-parse", REVIEWED + "^{tree}")
DIFF = g("diff", "--stat", BASE + ".." + MERGE, "--", "scripts", "app")
NCOM = int(g("rev-list", "--count", BASE + ".." + MERGE))
WHEN = g("log", "-1", "--format=%cI", MERGE)
WHEN_NY = datetime.fromisoformat(WHEN).astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M:%S")
assert SAME_TREE and DIFF == "", ("合并提交的树应该和被审的提交相同，scripts/ 和 app/ 应该没动", SAME_TREE, DIFF)
assert PYRC == "0" and MCRC == "0" and MCSUM == "pass=15 fail=0", (PYRC, MCRC, MCSUM)

# ---------------- 演示 3 遍的数（从 demo.out、steps/00-clone.txt、run-N/main-path.txt、clone-head.txt、driver.out 里读）
def demo_facts(name, source):
    o = io.open(D + name + "/demo.out", encoding="utf-8").read()
    m = re.search(r"RESULT: ([A-Z]+) on DS-Bot ([0-9.]+) × ([0-9]+)（repo ([0-9a-f]+)；(.*?)；运行目录 (.*?)）", o)
    t = re.search(r"TIMES clone=([0-9.]+) 秒；各遍合计（秒）：第1 遍=([0-9.]+) 第2 遍=([0-9.]+) 第3 遍=([0-9.]+)；从开始到结束 ([0-9.]+) 秒", o)
    runs = re.findall(r"TIMES \[(\d)\] 首启并退出=([0-9.]+) 安装=([0-9.]+) 选模型到开场=([0-9.]+) 健康与模型检查=([0-9.]+) 主路径=([0-9.]+) 撤销=([0-9.]+) 撤销后启动=([0-9.]+) 这一遍合计=([0-9.]+)", o)
    rc = re.search(r"demo rc=(\d+) (\d\d:\d\d:\d\d)", o)
    start = re.search(r"demo start (\d\d:\d\d:\d\d)", o)
    clone = io.open(D + name + "/steps/00-clone.txt", encoding="utf-8").read().strip()
    headtxt = io.open(D + name + "/clone-head.txt", encoding="utf-8").read()
    head = re.search(r"HEAD ([0-9a-f]{40})", headtxt).group(1)
    dirty = int(re.search(r"status --porcelain 行数 (\d+)", headtxt).group(1))
    repos = [re.search(r"RESULT: ([A-Z]+) on DS-Bot ([0-9.]+)（repo ([0-9a-f]+)；", io.open(D + name + "/run-%d/main-path.txt" % i, encoding="utf-8").read()) for i in (1, 2, 3)]
    drv = io.open(D + name + "/driver.out", encoding="utf-8").read().strip().split(NL)
    bad = len([l for l in o.split(NL) if re.search("FAIL|WARN|注意|失败", l)])
    f = dict(name=name, source=source, verdict=m.group(1), ver=m.group(2), n=int(m.group(3)), repo=m.group(4), rundir=m.group(6),
             clone_s=t.group(1), sum3=(t.group(2), t.group(3), t.group(4)), total=t.group(5), runs=runs, rc=int(rc.group(1)), end=rc.group(2),
             start=start.group(1), clone=clone, head=head, dirty=dirty, repos=[x.group(3) for x in repos], repov=[(x.group(1), x.group(2)) for x in repos],
             first=drv[0], last=drv[-1], bad=bad)
    assert f["verdict"] == "PASS" and f["n"] == 3 and f["rc"] == 0 and len(runs) == 3 and f["bad"] == 0, f
    assert FULL.startswith(f["repo"]) and FULL.startswith(f["clone"]) and f["head"] == FULL and f["dirty"] == 0, (f["repo"], f["clone"], f["head"], f["dirty"])
    assert all(FULL.startswith(x) for x in f["repos"]) and all(x == ("PASS", f["ver"]) for x in f["repov"]), f["repos"]
    assert len(runs[0]) == 9 and [r[0] for r in runs] == ["1", "2", "3"]
    return f
DEMOS = [demo_facts(name, source) for name, src, out, source in DEMO]
assert DEMOS[0]["clone"] == SHORT7, (DEMOS[0]["clone"], SHORT7)     # 公开仓库克隆下来，git 给的短号是 7 位
NPNG = {}
for name, src, out, source in DEMO:
    NPNG[name] = sum(len([x for x in fs if x.endswith(".png")]) for _, _, fs in os.walk(D + name))

# ---------------- K-079 的数（从 k079/summary.txt、k079/real-summary.txt 里读）
KS = io.open(D + "k079/summary.txt", encoding="utf-8").read().strip().split(NL)
KR = io.open(D + "k079/real-summary.txt", encoding="utf-8").read().strip().split(NL)
kres = [l for l in KS if l.startswith("K079 RESULT:")]
krres = [l for l in KR if l.startswith("K079 REAL RESULT:")]
assert len(kres) == 1 and len(krres) == 1, (kres, krres)
GHQ = "k079/github-query-fake/stderr.txt"      # 这一页引的路径都要真的在
assert os.path.isfile(D + GHQ) and os.path.isfile(D + "k079/http-404/stderr.txt"), GHQ
assert "令牌出现 0 行" in kres[0] and "令牌出现 0 行" in krres[0], (kres, krres)
KOK = [l.strip() for l in KS if l.startswith("  ") and "rc=0" in l]
NLIST = [l for l in KS if re.match("^[a-z0-9-]+ +rc=", l)]     # 第二次复核不阻塞 1：逐例清单的行数从文件里数，不手写
NDIST = len(set(x.strip() for x in NLIST))
assert len(NLIST) == 14 and NDIST == 13 and NLIST[-1].strip() == NLIST[-2].strip(), (len(NLIST), NDIST)
KBAD = [l.strip() for l in KS if l.startswith("  ") and "rc=128" in l]
GH = [l for l in KR if l.startswith("github-")]
assert "FAKE.token.for-K079" in KS[0] and len(KOK) == 7 and len(KBAD) == 6 and len(GH) == 3, (len(KOK), len(KBAD), len(GH))
GH_OK = [l for l in GH if "rc=0" in l]
GH_BAD = [l for l in GH if "rc=128" in l]
assert len(GH_OK) == 2 and len(GH_BAD) == 1, (GH_OK, GH_BAD)

DESC = {"post-merge71.sh": "回测的驱动", "demo39.sh": "演示 3 遍的驱动", "k079.sh": "K-079 实测的驱动，本机", "k079-server.py": "实测用的本地 git 服务器", 
        "k079-real.sh": "K-079 在真的 GitHub 上的对照，只留计数", "k079-ghq.sh": "补一条：真 GitHub 上查询串里放假令牌的报错原文",
        "mk28.py": "入库和写这一页", "docs-r39a.py": "第十二次复核之后改八个文档的脚本", "verify-r39.sh": "核对六个文档脚本的四条路",
        "docs-r39b.py": "演示 3 遍、K-079 之后改文档的脚本", "msg-r39a.txt": "第一笔的提交说明", "msg-r39b.txt": "第二笔的提交说明",
        "docs-r39c.py": "第一次复核之后改文档的脚本", "msg-r39c.txt": "第三笔的提交说明", "tdd-18.sh": "第一次复核之后两条新守卫的红、变异",
        "docs-r39d.py": "第二次复核之后改文档的脚本", "docs-r39e.py": "第三次复核之后改文档的脚本", "docs-r39f.py": "日志提交改文档的脚本（复查、合并、合并后的回测）", "msg-r39d.txt": "第四笔的提交说明", "msg-r39e.txt": "第五笔的提交说明", "tdd-19.sh": "第二次复核之后两条守卫收紧：旧守卫穿过、新守卫拦住"}
have = sorted(x for x in os.listdir(D + "patches") if x in DESC)
extra = sorted(x for x in os.listdir(D + "patches") if x not in DESC)
assert not extra, ("patches/ 里有这一页没说的文件", extra)
L = []
A = L.append
A("# m28 · 第 39 轮：PR #71 合并之后的回测；演示 3 遍在合并后的主线上重跑；K-079 实测")
A("")
A("**一句话结论**：(1) PR #71 合并之后，主工作区全量 " + PYSUM + "、model_check " + MCSUM + "；(2) 演示脚本在合并提交 " + BT + MERGE + BT + " 的干净检出上连跑 3 遍，两种 clone 来源各一遍，都是 PASS × 3、退出码 0；(3) K-079 实测：clone 成功时 git 不回显地址里的令牌（本机 7 种、真 GitHub 2 种，输出里令牌 0 行），失败时 git 自己去掉用户名和令牌、查询串和片段原样打印——判据脚本现在的处理（地址本身带着用户名、令牌、查询串或片段而 clone 失败时不收 git 的报错）是对的，不用改；地址本身不带令牌、令牌从别处来的情形里，现在没有防护的只有服务器重定向那一种，记成 K-085（第二次复核对着代码核过：另几种到不了 git）。三样都是作者跑的；只读复核了三次——第一次（review-r39a，在 8996cd52 上）不通过，必改 2 条、不阻塞 7 条；第二次（review-r39b，在 4dd590b5 上，只审处置那一个提交）不通过，必改 3 条、不阻塞 5 条；第三次（review-r39c，在 b85a11c3 上，只审第二次复核的处置那一个提交）不通过，阻塞合并 2 条、记录不阻塞 6 条——处置见「只读审查」；处置之后的那一笔（c68f9fb5）复查通过（阻塞 0 条、不阻塞 2 条，留到日志提交里处置）。")
A("")
A("被测的都是 main 的合并提交 " + BT + MERGE + BT + "（树和被审的 " + BT + REVIEWED + BT + " 相同；" + BT + "scripts/" + BT + "、" + BT + "app/" + BT + " 相对 PR #70 的合并提交 " + BT + BASE + BT + " 一个字节没动，所以入库的验收清单和 20 单元没有重跑）。")
A("")
A("## 一、回测：主工作区的全量和 model_check（" + T0[:10] + " " + T0[11:] + "–" + T1[11:] + "）")
A("")
A("| 项 | 内容 |")
A("|---|---|")
A("| 在哪跑 | 主工作区（/home 下的那个检出，路径写在 " + BT + "patches/post-merge71.sh" + BT + " 里），带着另一个会话没提交的改动（CLAUDE.md、work/LOG.md、PLAN.md），不是干净检出 |")
A("| 驱动 | " + BT + "patches/post-merge71.sh " + MERGE + BT + "：先确认主工作区在这个提交上，去掉 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR，跑全量 pytest，再跑 " + BT + "scripts/tests/model_check_test.sh" + BT + " |")
A("| 时间 | " + T0[11:] + "–" + T1[11:] + "（美东时间，机器本地时钟）；全量起跑时负载 " + LOAD + " |")
A("| 为什么只跑这两样 | " + BT + "git diff --stat " + BASE + ".." + MERGE + " -- scripts app" + BT + " 是空的，合并提交的树和 " + BT + REVIEWED + BT + " 的相同（mk28.py 每次都重新核这两条；合并提交在 " + BASE + " 之后 " + str(NCOM) + " 个提交，提交时刻 " + WHEN + "，美东时间 " + WHEN_NY + "） |")
A("")
for l in pt.split(NL):
    if l.startswith("# ") or "passed" in l or l.startswith("pytest rc="):
        A("> " + l)
for l in mc.split(NL):
    if l.startswith("# ") or l.startswith("pass=") or l.startswith("model_check rc="):
        A("> " + l)
A("")
A("## 二、演示 3 遍（AC-8）在合并后的主线上重跑（作者）")
A("")
A("为什么重跑：演示脚本 " + BT + "scripts/demo/demo-run.sh" + BT + " 最后一次改是 " + BT + "bbcce844" + BT + "，之后只作为入库验收清单的第 12 步单遍跑过，没有再连跑 3 遍。被测的检出：/tmp/bot-wt/r39demo，" + BT + "git rev-parse HEAD" + BT + " 是 " + FULL + "，跑之前 " + BT + "git status --porcelain" + BT + " 是 0 行（驱动里查到不干净就拒绝起跑）。跑了两个 3 遍：")
A("")
for f in DEMOS:
    A("### " + ("公开仓库 clone" if f["name"] == "demo-public" else "本地检出 clone") + "（" + f["start"] + "–" + f["end"] + "）")
    A("")
    A("- clone 来源：" + f["source"] + "；clone 用了 " + f["clone_s"] + " 秒。")
    A("- 结论行：RESULT: " + f["verdict"] + " on DS-Bot " + f["ver"] + " × " + str(f["n"]) + "，repo " + f["repo"] + "（运行目录那一段不引）；退出码 " + str(f["rc"]) + "；输出里带 FAIL、WARN、注意、失败的行 " + str(f["bad"]) + " 行。")
    A("- 克隆到的是不是被测提交：克隆之后记下的短号是 " + BT + "steps/00-clone.txt" + BT + " 里的 " + BT + f["clone"] + BT + "；三遍共用的克隆目录跑完之后 " + BT + "git rev-parse HEAD" + BT + " 是 " + BT + f["head"] + BT + "、工作区 0 个改动（" + BT + f["name"] + "/clone-head.txt" + BT + "）；每一遍主路径的结论行里记的 repo 见下表。都是被测提交。")
    A("- 各遍合计 " + "、".join(f["sum3"]) + " 秒；从开始到结束 " + f["total"] + " 秒（不含下载 AppImage）。")
    A("- 起跑和收尾：" + f["first"] + "；" + f["last"].replace("演示跑完 ", "") + "。")
    A("")
    A("| 遍 | 主路径结论行里记的 repo | 首启并退出 | 安装 | 选模型到开场 | 健康与模型检查 | 主路径 | 撤销 | 撤销后启动 | 这一遍合计（秒） |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for r, rp in zip(f["runs"], f["repos"]):
        A("| " + " | ".join([r[0], rp] + list(r[1:])) + " |")
    A("")
    A("原始输出在 " + BT + f["name"] + "/" + BT + "：" + BT + "driver.out" + BT + "（驱动）、" + BT + "demo.out" + BT + "（演示脚本的屏幕输出）、" + BT + "demo-log.txt" + BT + "、每一步的输出在 " + BT + "steps/" + BT + "，每一遍的主路径输出在 " + BT + "run-N/main-path.txt" + BT + "，截图 " + str(NPNG[f["name"]]) + " 张（每遍主路径 4 张、开场 / 建 bot / 群结果 / 撤销后各 1 张）。克隆下来的仓库（home0/）没有收。")
    A("")
A("## 三、K-079 实测：带令牌的远程地址 clone 时，git 的输出里有没有地址或令牌（作者，本机）")
A("")
A("问题（第 38 轮记下）：判据脚本 clone 成功时 git 的输出原样收进 " + BT + "00-clone.txt" + BT + "，远程地址带着令牌时会不会被 git 回显出来，没有实测过。做法：本机起一个 smart HTTP 的 git 服务器（" + BT + "patches/k079-server.py" + BT + "，转给 " + BT + "git http-backend" + BT + "；一个不要认证的 http、一个要 Basic 认证或查询串令牌的 https，自签证书用 " + BT + "GIT_SSL_CAINFO" + BT + " 认、不进命令行），用 git " + re.search("[0-9]+[.][0-9]+[.][0-9]+", KS[0]).group(0) + "（" + BT + "git --version" + BT + " 的输出）以 13 种地址 clone，数 stdout、stderr 里令牌出现的行数；令牌是假的（FAKE.token.for-K079）。再在真的 GitHub 上做三种对照：地址里带 gh 的登录令牌两种（令牌只当 clone 的参数，不打印、不留文件，数完就清掉工作目录）、查询串里放假令牌一种。")
A("")
A("- " + kres[0].strip() + "（本机）。")
A("- " + krres[0].strip() + "（真 GitHub）。")
A("- 成功时 git 只打一行「Cloning into '…'...」（不带 -q）或者什么都不打（带 -q，演示脚本的写法）。")
A("- 失败时：用户名和令牌（" + BT + "用户:令牌@主机" + BT + "）git 自己去掉，报错里只有去掉之后的地址（仓库不存在、口令不对、证书不受信任三种都这样）；查询串和片段原样打印（带片段的地址：报错里带着；带查询串的地址：重定向失败时「asked for」和「redirect」两行都带着；真 GitHub 上带查询串的地址直接被拒，报错原样带着）。")
A("- clone 成功之后，令牌留在克隆目录的 " + BT + ".git/config" + BT + " 里（remote.origin.url）：证据只收 " + BT + "steps/" + BT + " 的输出，不收克隆目录。")
A("- 地址里已经有问号时，git 请求的是「…/info/refs&service=git-upload-pack」（不是问号）：令牌会进服务器的访问日志（" + BT + "k079/server-http-log.txt" + BT + " 里看得到）。")
A("- 所以判据脚本不用改：clone 成功时 git 的输出原样收（里面没有地址）；地址属于不进输出的那几种而 clone 失败时，不收 git 的报错、改收一句（" + BT + "scripts/lib/clone-source.sh" + BT + " 的 clone_failed_note）。")
A("- 没测的：SSH 的地址（" + BT + "git@主机:路径" + BT + "、" + BT + "ssh://" + BT + "）；真 HTTPS 上认查询串令牌的网关（GitHub 不认这种地址）；git 2.43.0 以外的版本；submodule；另有想到但没测、记成 K-085 的四种（服务器把不带令牌的地址重定向到带令牌的地址之后失败、令牌只在用户名位、用户级 gitconfig 的 insteadOf 改写、GIT_TRACE 一类环境变量开着）。这一份清单和 work/p10-product-polish/PLAN.md 的 K-079 条、work/LOG.md 第 39 轮 K-079 那一段、KNOWN-ISSUES 的 K-079 行写成一样的。")
A("")
A("成功的几种（" + BT + "k079/summary.txt" + BT + " 里的行，令牌是假的）：")
A("")
A(FENCE + "text")
for l in KOK:
    A(l)
for l in GH_OK:
    A(l)
A(FENCE)
A("")
A("失败的几种（同上，令牌换成 <令牌>；最后一种在真 GitHub 上，报错原文在 " + BT + GHQ + BT + "。真 GitHub 那三行里的「出」「误」是驱动里两个计数的标签：出是 stdout 里的行数、误是 stderr 里的行数，不是「误报」——所以最后一种的「误 1 行」就是报错里原样带着的那个假令牌）：")
A("")
A(FENCE + "text")
for l in KBAD + GH_BAD:
    A(l)
A(FENCE)
A("")
A("## 四、这一页还收了什么")
A("")
A("第十二次复核（review-r38f，在 " + BT + REVIEWED + BT + " 上；通过，必改 0 条、不阻塞 2 条）的结论和任务书入在 m27 的 " + BT + "reviews/" + BT + "（recheck-12.md、recheck12-prompt.md）。它指出的两处小地方由 " + BT + "patches/docs-r39a.py" + BT + " 改：m26 的 README 文件表里一行的范围；另一处（PR 正文里的引文）改在 PR #71 的正文里，不占提交。演示 3 遍和 K-079 的结果由 " + BT + "patches/docs-r39b.py" + BT + " 写进各份文档；三次复核之后的处置和日志提交由 " + BT + "patches/docs-r39c.py" + BT + "、" + BT + "patches/docs-r39d.py" + BT + "、" + BT + "patches/docs-r39e.py" + BT + "、" + BT + "patches/docs-r39f.py" + BT + " 写（一个接一个跑）。六个脚本都由 " + BT + "patches/verify-r39.sh" + BT + " 核对：八个文档分别换成旧状态各跑一遍，产物逐字节相同；从最早的状态带 --strict-first 起跑，第一遍不许出现「已有」。")
A("")
A("## 只读审查")
A("")
A("第十二次复核的结论在 m27 的 " + BT + "reviews/recheck-12.md" + BT + "。")
A("")
A("第一次复核（review-r39a，在 " + BT + "8996cd52" + BT + " 上；不通过，必改 2 条、不阻塞 7 条）的结论和任务书在 " + BT + "reviews/review-1.md" + BT + "、" + BT + "reviews/review1-prompt.md" + BT + "。它核过没问题的：改动只在文档和证据；回测、两个演示 3 遍、K-079 的数逐个到原始文件里找，都对得上；本机 13 种把入库的驱动改了路径重跑，逐字节相同，克隆目录的 .git/config 里带令牌也直接查到了；证据页里没有真令牌；两个文档脚本（当时只有 docs-r39a.py、docs-r39b.py）的四条路逐字节相同。")
A("")
A("必改的两条（这一页正文和文件表里三个写错的文件名；幻觉日志版本行的日期）和七条不阻塞的处置在 work/LOG.md 第 39 轮「第一次复核」「处置（第三次提交）」两段，改文档的是 " + BT + "patches/docs-r39c.py" + BT + "。它没核的：全量、演示 3 遍、真 GitHub 那 3 种没有重跑；48 张截图只看了 3 张；另有三条见 " + BT + "reviews/review-1.md" + BT + " 第五节。")
A("")
A("第二次复核（review-r39b，在 " + BT + "4dd590b5" + BT + " 上；不通过，必改 3 条、不阻塞 5 条）只审 " + BT + "8996cd52..4dd590b5" + BT + " 这一个提交，外加「第一次复核核过没问题的有没有被弄坏」；结论和任务书在 " + BT + "reviews/review-2.md" + BT + "、" + BT + "reviews/review2-prompt.md" + BT + "。它核过没问题的：第一次复核的两条必改都改干净了，第一次复核核过没问题的没有被弄坏（范围还是只有文档、证据和一个测试文件；三条文档脚本的四条路逐字节相同；三个清单都过；没有真令牌）。必改的三条都是第三次提交自己新写的话和事实对不上：「没测的」写着统一了，可 KNOWN-ISSUES 的 K-079 行没改；K-055 新加的那句把两条数法说成一条；K-085 把两种到不了 git 的情形写成「没有防护」。不阻塞的五条：两条新守卫和 mk28.py 的自查比概括的松；三处小话。处置在 work/LOG.md 第 39 轮「第二次复核」「处置（第四次提交）」两段，改文档的是 " + BT + "patches/docs-r39d.py" + BT + "。")
A("")
A("第三次复核（review-r39c，在 " + BT + "b85a11c3" + BT + " 上；不通过，阻塞合并 2 条、记录不阻塞 6 条）只审 " + BT + "4dd590b5..b85a11c3" + BT + " 这一个提交，外加上一条 3 条必改、5 条不阻塞落没落地；结论和任务书在 " + BT + "reviews/review-3.md" + BT + "、" + BT + "reviews/review3-prompt.md" + BT + "。它核过：第二次复核的 3 条必改都落地，5 条不阻塞里 3 条落地、2 条落了一部分；三个文档守卫 36 passed、收集数 459；K-055 的四个数、幻觉日志的条数重算相同；这一页的 SHA256SUMS 核对通过；没有真令牌；两条守卫的查法用 12 个探针核过，和提交说明、work/LOG.md 写的一致。阻塞的两条都是第四次提交自己新写的：更新说明和 work/LOG.md 写着「§4 另两行的短号也改成 8 位」，那两行没改、也不该改（那一页里只有 7 位）；mk28.py 把逐例清单本身写进了文件表，写的不是行数。记录不阻塞六条：「四处都写明是哪四处」说过头（这一页没点名）；K-085 第二格对「令牌只在用户名位」说得不准；ACCEPTANCE 和测试文件的头注释把索引守卫说成「每一行里的」，实际只查第三格；全是数字的短号不查，概括里没提；work/LOG.md 里「（K-084）」指路不准；两处小话（docs-r39d.py 开头的说明写「前两段里说过头的四句话」，实际改了三段五句；work/LOG.md 上一段写「三处小话改掉」，实际两处）——docs-r39d.py 是当时跑的那份，不改。处置在 work/LOG.md 第 39 轮「第三次复核」「处置（第五次提交）」两段，改文档的是 " + BT + "patches/docs-r39e.py" + BT + "。")
A("")
A("复查（review-r39c，在 " + BT + "c68f9fb5" + BT + " 上；只核第三次复核 2 条阻塞、6 条不阻塞的处置和这一笔自己新写的行）通过：阻塞 0 条、记录不阻塞 2 条（结论和任务书在 " + BT + "reviews/recheck-1.md" + BT + "、" + BT + "reviews/recheck1-prompt.md" + BT + "）。上次 2 条阻塞都落地；6 条不阻塞 5 条落地，1 条（docs-r39d.py 开头说明那一句）是有意不改、改用记录，它认为说得通。两条不阻塞——这一页里 " + BT + "verify-r39.sh" + BT + " 还写着「核对四个文档脚本」；「两处小话」的括号里只列了一处——在日志提交里改掉，没有再请复核。PR #72 合并的就是 c68f9fb5（合并提交 ed3b560e）；合并后的回测在 m29（" + BT + "../m29-post-merge-72-2026-12-12/" + BT + "）。")
A("")
A("## 没做的")
A("")
A("- 入库的验收清单、20 单元没有重跑：判据脚本和被测产品都没变。上一次的结果：清单是 m27 那一遍（14 步一致），20 单元是 " + BT + "fa85326b" + BT + " 上的 20/20。")
A("- 主工作区的全量带着另一个会话没提交的改动跑的（和 m27 那一次一样）；那一笔之后那三个文件还在，没有动它们。")
A("- K-083、K-084、K-085 记着没修。")
A("")
A("## 文件")
A("")
A("| 目录或文件 | 内容 |")
A("|---|---|")
A("| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |")
A("| pytest-main.txt、model-check-main.txt | 主工作区在 " + BT + MERGE + BT + " 上的全量和 model_check 的输出（原样） |")
for name, src, out, source in DEMO:
    A("| " + name + "/ | 演示 3 遍（clone 来源：" + source.split("（")[0] + "）：driver.out、demo.out、demo-log.txt、clone-head.txt；steps/（clone、AppImage、解包、安装、健康检查、模型检查、撤销的输出）；run-1 到 run-3/（launch.txt、main-path.txt、main-path/ 里的主路径输出和 4 张截图）；shots/（12 张） |")
A("| k079/ | K-079 实测：summary.txt（本机 13 种的汇总；里面的逐例清单是 " + str(len(NLIST)) + " 行、只有 " + str(NDIST) + " 行不同，最后一种重复了一次——驱动把同一行写了两次，结论行不受影响）、real-summary.txt（真 GitHub 三种，只有计数）、<例子>/{stdout.txt,stderr.txt,rc.txt}（16 种各一个目录）、server-http-log.txt、server-https-log.txt（本地服务器收到的请求行）、openssl.out |")
A("| patches/ | " + "、".join(x + "（" + DESC[x] + "）" for x in have) + " |")
A("| reviews/ | 三次只读复核的结论和任务书，加上对第五笔的复查（原样）：第一次（review-r39a，在 8996cd52 上）review-1.md、review1-prompt.md；第二次（review-r39b，在 4dd590b5 上，只审第三次提交）review-2.md、review2-prompt.md；第三次（review-r39c，在 b85a11c3 上，只审第四次提交）review-3.md、review3-prompt.md；对第五笔的复查（在 c68f9fb5 上）recheck-1.md、recheck1-prompt.md |")
A("| tdd/ | 两条新守卫的先红后绿：第一次复核之后 tdd-18.txt（日期那条在旧文档上红；索引那条在两个变异上红）、green-18.txt（改完两条都过）、guard-18.txt（三个文档守卫 36 passed）；第二次复核之后两条收紧，tdd-19.txt（第二次复核的七个探针：旧守卫穿过、新守卫都拦）、green-19.txt、guard-19.txt（36 passed）；第三次复核之后只改了测试文件的头注释，guard-20.txt（36 passed） |")
ALLF = []
for root, _, fs in os.walk(D):
    for f in fs:
        p = os.path.join(root, f)
        if os.path.relpath(p, D) in ("README.md", "SHA256SUMS") or f.endswith(".pyc") or "__pycache__" in root:
            continue
        ALLF.append(p)
A("")
A("共 %d 个文件，另有本页和 SHA256SUMS（%d 行）（这一行定稿时现算，数的是本目录里的文件）。" % (len(ALLF), len(ALLF) + 1))
A("")
A("## 复现")
A("")
A(FENCE + "sh")
A("# 主工作区先在合并提交上；输出写 /tmp/r38-run/postmerge71（已有记录会被盖掉）")
A("bash patches/post-merge71.sh " + MERGE)
A("# 演示 3 遍：<检出> 是合并提交的干净检出，<运行目录> 是新的目录；public 用默认的 clone 地址，local 把 DEMO_CLONE_URL 指向 <检出>")
A("bash patches/demo39.sh <检出> <运行目录> <输出目录> public")
A("# K-079：本机起服务器做 13 种（输出写 /tmp/r39-k079）；真 GitHub 的那三种要用 gh 的登录令牌，只留计数")
A("bash patches/k079.sh")
A("# 入库并重写这一页（不带 --write 只核对：这一页能逐字节重出）")
A("python3 patches/mk28.py <仓库> --write")
A("# 第一次复核之后两条新守卫的红和变异（在带着旧文档的检出上跑；做完把 ACCEPTANCE.md 还原）")
A("bash patches/tdd-18.sh <检出> <输出目录>")
A("# 第二次复核之后两条守卫收紧的对照（旧守卫是 4dd590b5 里的那一版；做完把变异还原）")
A("bash patches/tdd-19.sh <检出> <输出目录>")
A("# 核对改文档的六个脚本（跑完工作区里是产物，要重新 git add）")
A("bash patches/verify-r39.sh <检出> <输出目录>")
A(FENCE)
A("")
A("这一页由 " + BT + "patches/mk28.py" + BT + " 写：数从输出文件和 git 里读，不手写。")
for m in sorted(set(re.findall(BT + "(k079/[A-Za-z0-9_./-]+)" + BT, NL.join(L)))):
    assert os.path.isfile(D + m), ("这一页里写在反引号里的 k079/ 路径不在：", m)   # 必改 1：文件名写错过
for sub in ("k079", "reviews", "tdd"):      # 第二次复核不阻塞 2：文件表那几行里点名的文件也要真的在（k079/ 的可以不在顶层）
    r = [l for l in L if l.startswith("| " + sub + "/ |")]
    assert len(r) == 1, (sub, len(r))
    for fn in re.findall("[A-Za-z0-9_-]+[.](?:txt|out|md)", r[0]):
        ok = os.path.isfile(D + sub + "/" + fn) or any(os.path.isfile(os.path.join(root, fn)) for root, _, _ in os.walk(D + sub))
        assert ok, ("文件表 " + sub + "/ 那一行里的文件名不在：", fn)
krow = [l for l in L if l.startswith("| k079/ |")]
assert len(krow) == 1 and ("逐例清单是 %d 行" % len(NLIST)) in krow[0], "第三次复核阻塞 2：文件表里写的是行数，不是清单本身"      # str(NLIST) 写错过
mrow = [l for l in L if l.startswith("- 没测的：")]
assert len(mrow) == 1 and all(t in mrow[0] for t in ("PLAN.md", "work/LOG.md", "KNOWN-ISSUES")), "「没测的」这一行要点名四处"      # 第三次复核不阻塞 1
text = NL.join(L)
cur = io.open(D + "README.md", encoding="utf-8").read() if os.path.exists(D + "README.md") else None
if cur == text:
    print("这一页和重出来的一样（%d 行，%d 个文件）" % (len(L), len(ALLF)))
elif WRITE:
    io.open(D + "README.md", "w", encoding="utf-8").write(text)
    print("写了这一页（%d 行，%d 个文件）" % (len(L), len(ALLF)))
else:
    a = (cur or "").split(NL); b = text.split(NL)
    n = 0
    for i, (x, y) in enumerate(zip(a, b), 1):
        if x != y and n < 3:
            print("第 %d 行不一样：库里：%s；重出：%s" % (i, x[:110], y[:110])); n += 1
    print("这一页和重出来的不一样（%d 行 / %d 行）；确认后带 --write" % (len(a), len(b)))
    sys.exit(1)
for c in changed:
    print(c)
print("%s：动了 %d 个文件" % ("已写" if WRITE else "干跑", len(changed)))
