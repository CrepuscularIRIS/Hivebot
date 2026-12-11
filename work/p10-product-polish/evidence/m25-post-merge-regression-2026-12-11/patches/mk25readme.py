"""m25 的 README：数都从回测的输出文件里读，不手抄。用法：M25_SRC=<回测输出目录> python3 mk25readme.py <检出> <facts.json> [--write]
不带 --write 只把结果打到标准输出。facts.json 里是没法从文件读出来的话（看过哪些截图、没做的）。"""
import json, os, re, sys
from pathlib import Path

BT = chr(96); FENCE = BT * 3
REPO = Path(sys.argv[1]); F = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
SRC = Path(os.environ.get("M25_SRC", "/tmp/bot-r37-postmerge")); WRITE = "--write" in sys.argv
DST = REPO / "work/p10-product-polish/evidence/m25-post-merge-regression-2026-12-11/README.md"
NAMES = {"01": "pytest", "02": "fresh-boot", "02b": "安顿", "03": "启动时序", "04": "退出码 4", "04b": "安顿", "05": "崩溃恢复",
         "06": "空闲观感", "07": "界面三处核对", "08": "fresh-boot（故障注入用的 home）", "09": "provision（故障注入用的 home）",
         "10": "故障注入", "11": "干净安装实走", "12": "演示"}
PATH = {"05": "out/05-crash-recovery.txt", "07": "out/07-ui-footprint.txt", "11": "out/11-clean-install-walk.txt", "12": "out/12-demo.txt"}


def code(s):
    return BT + s + BT


def need(pattern, text, what):
    m = re.search(pattern, text, re.M)
    assert m, "没找到：" + what
    return m


def one(pattern, text, what):
    return need(pattern, text, what).group(1)


# ---- 清单的汇总 ----
SUM = (SRC / "summary.txt").read_text(encoding="utf-8").splitlines()
steps = []
for l in SUM:
    m = re.match(r"^(\d\d[bc]?)-(\S+)\s+rc=(-?\d+)（期望 (-?\d+)）(一致|不一致)\s+用时 (\d+) 秒\s*(.*)$", l)
    if m:
        steps.append(dict(id=m[1], name=m[2], rc=int(m[3]), want=int(m[4]), ok=m[5] == "一致", sec=int(m[6]), detail=m[7]))
assert len(steps) == 14, [s["id"] for s in steps]
assert [s["id"] for s in steps] == list(NAMES), [s["id"] for s in steps]
S = {s["id"]: s for s in steps}
ok_n = sum(1 for s in steps if s["ok"])
bad = [s["id"] for s in steps if not s["ok"]]
assert SUM[0].startswith("repo: ") and "dirty: 0" in SUM[1], SUM[:2]
repo_sha = SUM[0].split()[1]
end_line = [l for l in SUM if l.startswith("结束时：")][0]
tally = [l for l in SUM if l.startswith("和期望一致的步骤")][0]
assert tally == "和期望一致的步骤：%d；不一致的步骤：%d" % (ok_n, len(bad)), tally
drv = (SRC / "driver.out").read_text(encoding="utf-8").splitlines()
m0 = need(r"^起跑时 Xvfb=(\d+) 负载 ([\d., ]+) (\d\d:\d\d:\d\d)$", drv[0], "driver 第一行")
m1 = need(r"^跑完后 Xvfb=(\d+) 负载 ([\d., ]+) (\d\d:\d\d:\d\d)$", drv[1], "driver 第二行")
assert "app=0 engines=0 Xvfb :96=0" in end_line and "监听数=0" in end_line and "调试口监听数=0" in end_line, end_line
assert repo_sha == F["merge_sha"], (repo_sha, F["merge_sha"])


def row(n, res):
    s = S[n]; mark = "" if s["ok"] else "**"
    assert "@@" not in res, res
    return "| %s %s | %s%s%s | %d 秒 |" % (n, NAMES[n], mark, res, mark, s["sec"])


def verdict(n):
    return "PASS" if S[n]["ok"] else "FAIL（rc=%d）" % S[n]["rc"]


rows = []
m = re.search(r"(\d+ passed.*)$", S["01"]["detail"])
rows.append(row("01", m[1] if m else "见 out/01-pytest.txt"))
rows.append(row("02", verdict("02")))
rows.append(row("02b", "一致" if S["02b"]["ok"] else "不一致"))
o03 = (SRC / "out/03-startup-timing.txt").read_text(encoding="utf-8")
t03 = [o03, "第 03 步的时序"]
rows.append(row("03", "第一个 page %s 秒；团队窗口页 %s 秒（相差 %s 秒）" % (
    one(r"第一个 page（启动窗口）出现在第 ([\d.]+) 秒", *t03), one(r"团队窗口页出现在第 ([\d.]+) 秒", *t03), one(r"相差 ([\d.]+) 秒", *t03))))
rows.append(row("04", "rc=%d（期望 %d）" % (S["04"]["rc"], S["04"]["want"])))
rows.append(row("04b", "一致" if S["04b"]["ok"] else "不一致"))
o05 = (SRC / PATH["05"]).read_text(encoding="utf-8")
r05 = verdict("05")
if re.search(r"点 Continue 后 (\d+) 秒结果文件落盘", o05):
    r05 += "（点 Continue 后 %s 秒结果文件落盘）" % one(r"点 Continue 后 (\d+) 秒结果文件落盘", o05, "05 的 C5")
rows.append(row("05", r05))
rows.append(row("06", verdict("06")))
o07 = (SRC / PATH["07"]).read_text(encoding="utf-8")
notes = sum(1 for l in o07.splitlines() if l.startswith("注意"))
n_ok = len(re.findall(r"^R[123] OK", o07, re.M))
rows.append(row("07", verdict("07") + "（输出里「注意」%d 行；R1、R2、R3 里 %d 行 OK）" % (notes, n_ok)))
rows.append(row("08", verdict("08")))
rows.append(row("09", "一致" if S["09"]["ok"] else "不一致"))
m10 = re.search(r"RESULT: (.*)$", S["10"]["detail"])
rows.append(row("10", m10[1] if m10 else verdict("10")))
o11 = (SRC / PATH["11"]).read_text(encoding="utf-8")
l11 = [l for l in o11.splitlines() if re.search(r"\tTIMES clone=", l)]
m11 = need(r"T\+([\d.]+)\tTIMES clone=([\d.]+) 秒\s+provision=([\d.]+) 秒\s+出开场=([\d.]+) 秒", l11[0], "11 的 TIMES")
repo11 = one(r"RESULT: PASS on DS-Bot [\d.]+（repo (\w+)", o11, "11 的 RESULT")
r11 = "PASS（T+%s 秒；clone %s 秒、安装 %s 秒、出开场 %s 秒；克隆到的提交 %s）" % (m11.group(1), m11.group(2), m11.group(3), m11.group(4), repo11)
rows.append(row("11", r11))
o12 = (SRC / PATH["12"]).read_text(encoding="utf-8")
t12 = [o12, "12 的演示"]
repo12 = one(r"clone 好了（[\d.]+ 秒；提交 (\w+)）", *t12)
r12 = "%s × %s（第 1 遍合计 %s 秒，其中主路径 %s 秒；clone %s 秒，克隆到的提交 %s；从开始到结束 %s 秒）" % (
    verdict("12").replace("PASS", "PASS"), one(r"RESULT: PASS on DS-Bot [\d.]+ × (\d+)", *t12),
    one(r"这一遍合计=([\d.]+)", *t12), one(r"主路径走通（([\d.]+) 秒）", *t12),
    one(r"clone 好了（([\d.]+) 秒", *t12), repo12, one(r"从开始到结束 ([\d.]+) 秒", *t12))
rows.append(row("12", r12))


def tail2(path):
    L = Path(path).read_text(encoding="utf-8").splitlines()
    return L[-2], L[-1]


def tri(s):
    assert s.strip() == "pass=15 fail=0", s
    return s.strip()


main_p, main_p_rc = tail2(F["pytest_main"]); main_m, main_m_rc = tail2(F["model_main"])
pre_p, pre_p_rc = tail2(F["pre_pytest"]); pre_m, pre_m_rc = tail2(F["pre_model"])
assert main_p_rc == "pytest rc=0" and main_m_rc == "model_check rc=0", (main_p_rc, main_m_rc)
assert pre_p_rc == "pytest rc=0" and pre_m_rc == "model_check rc=0", (pre_p_rc, pre_m_rc)

accept_rc = int(one(r"^accept rc=(-?\d+) ", (SRC / "run.out").read_text(encoding="utf-8"), "run.out 末尾的 accept rc"))

png = {}
for d in sorted((SRC / "shots").iterdir()):
    if d.is_dir():
        png[d.name] = sum(1 for f in d.iterdir() if f.suffix.lower() == ".png")
png_all = sum(png.values())

fail_part = "" if not bad else "，" + F["explain_bad"]
hit = repo11 == repo12 == F["merge_sha"][:7]
k075 = F["k075_hit"] if hit else F["k075_miss"]

T = []
A = T.append
A("# m25 · PR #68 合并后的回测（2026-12-11 %s–%s，main %s）" % (m0[3], m1[3], code(F["merge_sha"])))
A("")
A("**一句话结论**：入库的验收清单 14 步里 %d 步和期望一致%s。产品没有变（这个 PR 没有动产品代码、安装器和教程：" % (ok_n, fail_part) +
  code("git diff --stat a16da02c..%s -- app/ scripts/dsbot-provision scripts/fresh-boot.sh" % F["merge_sha"]) + " 为空）。%s" % k075)
A("")
A("## 怎么做的")
A("")
A("| 项 | 内容 |")
A("|---|---|")
A("| 被测 | main 的合并提交 %s（PR #68，12 个提交，460 个文件 +15290 −69） |" % code(F["merge_sha"]))
A("| 检出 | /tmp/bot-wt/r37m2（游离，%s，跑之前 %s 为空） |" % (code(F["merge_sha"]), code("git status --porcelain")))
A("| 驱动 | %s（和 m23、m24 归档的那一份逐字节相同）：key 只进环境变量；先记 Xvfb 数和负载，再跑 %s |" % (
    code("patches/accept-run.sh"), code("m15-wait-window-2026-12-09/scripts/accept.sh")))
A("| 时间 | %s–%s；起跑时负载 %s，结束时 %s；起跑时 Xvfb %s 个、结束时 %s 个 |" % (
    m0[3], m1[3], m0[2].split(",")[0], m1[2].split(",")[0], m0[1], m1[1]))
A("| 顺序 | 先在主工作区跑全量 pytest 和 %s，跑完再起清单（两件事不同时跑）；合并前最后的提交 %s 上另跑过一遍全量（见下面） |" % (
    code("model_check_test.sh"), code(F["pre_sha"])))
A("")
A("## 结果")
A("")
A("| 步 | 结果 | 用时 |")
A("|---|---|---|")
T.extend(rows)
A("")
A("结束时 %s（起跑时 Xvfb %s 个）。%s。" % (end_line[len("结束时："):].strip(), m0[1], tally))
A("")
A("## 主工作区")
A("")
A("- 快进（%s %s --apply）：work/LOG.md、PLAN.md 三方合并干净，另一个会话没提交的 3 个文件 15 行原样（备份在 %s）。" % (
    code("/tmp/r32-run/ff-main.py"), code(F["merge_sha"]), code(F["ff_backup"])))
A("- pytest：**%s**（%s；带着另一个会话没提交的那 3 个文件）；%s **%s**（%s）。" % (
    main_p, code("pytest-main.txt"), code("model_check_test.sh"), tri(main_m), code("model-check-main.txt")))
A("")
A("## 合并前最后一道")
A("")
A("- PR 的最后一个提交 %s 的干净检出上：pytest **%s**、%s **%s**（%s、%s）。这份输出在 PR 合并之后才入库。" % (
    code(F["pre_sha"]), pre_p, code("model_check_test.sh"), tri(pre_m),
    code("pre-merge/on-%s-pytest.txt" % F["pre_sha"]), code("pre-merge/on-%s-model-check.txt" % F["pre_sha"])))
A("")
A("## 补收：m24 演示里主路径走查自己拍的截图")
A("")
SUPP = Path("/tmp/r37-run/m24-supp")
supp_n = sum(1 for _, _, fs in os.walk(SUPP) for f in fs if f.endswith(".png"))
assert supp_n == 12, supp_n
A("- " + F["supp"])
A("")
A("## 没做的")
A("")
for x in F["not_done"]:
    A("- " + x)
A("")
A("## 文件")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
A("| %s | 本页 |" % code("README.md"))
A("| %s、%s、%s | 清单的汇总、原始输出、驱动的两行读数 |" % (code("run/summary.txt"), code("run/run.out"), code("run/driver.out")))
A("| %s | 每一步的输出（14 个 .txt；%s 被 %s 挡着进不了库，没有收） |" % (code("run/out/"), code("exit4-gui.log"), code("*.log")))
A("| %s | 清单自己存的截图 %d 张（%s） |" % (code("run/shots/"), png_all, "、".join("%s %d" % (k, v) for k, v in png.items())))
A("| %s、%s | 主工作区快进之后的回测 |" % (code("pytest-main.txt"), code("model-check-main.txt")))
A("| %s | 合并前最后的提交上的全量和 model_check |" % code("pre-merge/"))
A("| %s、%s、%s、%s、%s、%s | 清单的驱动、合并后的驱动、合并前最后一道的驱动、本页的生成脚本、文档补丁脚本、facts |" % tuple(
    code(x) for x in ("patches/accept-run.sh", "patches/post-merge.sh", "patches/run-g.sh", "patches/mk25readme.py", "patches/docs-r37log.py", "patches/m25-facts.json")))
A("| %s | 演示（被测 9a737779、61844b06）每一遍主路径走查自己拍的开场、建群两张，共 12 张；合并后补收 |" % code("m24-supplement/"))
A("| %s | 清单 |" % code("SHA256SUMS"))
A("")
A("## 复现")
A("")
A(FENCE + "bash")
A("# 在一个干净的检出上（约 32 分钟；Xvfb、应用、引擎都由清单自己起、自己收）")
A("bash work/p10-product-polish/evidence/m25-post-merge-regression-2026-12-11/patches/accept-run.sh <检出> <工作目录>")
A(FENCE)
readings = dict(t0=m0[3], t1=m1[3], l0=m0[2].split(",")[0], l1=m1[2].split(",")[0], ok_n=ok_n, nbad=len(bad), accept_rc=int(accept_rc),
              rows=[dict(id=n, name=NAMES[n], res=r.split("|")[2].strip().strip("*"), sec=S[n]["sec"]) for n, r in zip(NAMES, rows)],
              main_p=main_p, main_m=main_m.strip(), pre_p=pre_p, pre_m=pre_m.strip(), end_short=re.sub(r" \d\d:\d\d:\d\d$", "", end_line[len("结束时："):].strip()).strip(),
              repo11=repo11, repo12=repo12, notes=notes, png=png, png_all=png_all)
Path("/tmp/r37-run/m25-readings.json").write_text(json.dumps(readings, ensure_ascii=False, indent=1), encoding="utf-8")
text = "\n".join(T) + "\n"
assert "@@" not in text, [l for l in T if "@@" in l]
if WRITE:
    DST.write_text(text, encoding="utf-8"); print("写了", DST, len(T), "行")
else:
    sys.stdout.write(text)
