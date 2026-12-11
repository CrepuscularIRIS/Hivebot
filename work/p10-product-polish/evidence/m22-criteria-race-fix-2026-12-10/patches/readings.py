"""第 36 轮文档补丁（第二段）：m21、m3-soak-20、m1-main-path 三份证据页的补记，m22 的 README，work/LOG.md 的小节。
用法：python3 docs2.py <检出> --write"""
import re, sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
ACC = Path("/tmp/r36-accept")
soak = (ACC / "soak.out").read_text(encoding="utf-8", errors="replace")
demo = (ACC / "demo.out").read_text(encoding="utf-8", errors="replace")
driver = (ACC / "driver.out").read_text(encoding="utf-8")
inv = R / "work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/rerun-1-invalid"
inv_soak = (inv / "soak.out").read_text(encoding="utf-8")
inv_demo = (inv / "demo.out").read_text(encoding="utf-8")
def one(pattern, text, flags=0):
    m = re.findall(pattern, text, flags)
    assert len(m) == 1, (pattern, len(m))
    return m[0]
units = re.findall(r"\d\d:\d\d:\d\d 单元 (\d+)/20（(\w[\w-]*)）：(OK|FAIL) — 结果文件 ([^，]+)，Chief 空下来 ([^，]+)，Chief (\d+) 轮，worker (\d+) 轮(.*)", soak)
assert len(units) == 20 and all(u[2] == "OK" for u in units)
summary = one(r"\d\d:\d\d:\d\d (汇总：.*)", soak)
warm = one(r"暖场：Chief ([\d.]+) 秒 回了 PONG", soak)
secs = one(r"总耗时 ([^；]+)；", summary)
median = one(r"正常单元耗时中位数 ([^（]+)（", summary)
first6 = one(r"（前 6 个 ([^，]+)，", summary); last6 = one(r"后 6 个 ([^）]+)）", summary)
grace = [u for u in units if u[1] == "graceful-stop"][0]; crash = [u for u in units if u[1] == "crash"]
norm = sorted(float(u[3].rstrip(" 秒")) for u in units if u[1] == "normal")
soak_start = one(r"soak start (\d\d:\d\d:\d\d)", soak); soak_end = one(r"soak rc=0 (\d\d:\d\d:\d\d)", soak)
load0 = one(r"起跑时 Xvfb=\d+ 负载 ([\d.]+)", driver); load1 = one(r"soak 跑完 Xvfb=\d+ 负载 ([\d.]+)", driver); load2 = one(r"演示跑完 Xvfb=\d+ 负载 ([\d.]+)", driver)
assert re.search(r"RESULT: PASS on DS-Bot 0\.4\.7 × 3（repo (\w+)", demo), demo[-700:]
totals = re.findall(r"TIMES \[(\d)\] 首启并退出=[\d.]+ 安装=[\d.]+ 选模型到开场=[\d.]+ 健康与模型检查=[\d.]+ 主路径=([\d.]+) 撤销=[\d.]+ 撤销后启动=[\d.]+ 这一遍合计=([\d.]+)", demo)
assert len(totals) == 3, totals
whole = one(r"从开始到结束 ([\d.]+) 秒", demo)
demo_start = one(r"demo start (\d\d:\d\d:\d\d)", demo); demo_end = one(r"demo rc=0 (\d\d:\d\d:\d\d)", demo)
mp = [(Path("/tmp/bot-r36-demo/run-%d/main-path.txt" % n)).read_text(encoding="utf-8") for n in (1, 2, 3)]
groups = [one(r"OK   建好了：群「([^」]+)」", t) for t in mp]
assert all(g.startswith("You, Chief,") for g in groups), groups
group_secs = [one(r"建群=([\d.]+)秒", t) for t in mp]
drops = [one(r"发出到文件落盘=([\d.]+)秒", t) for t in mp]
exit_secs = re.findall(r"这一步 ([\d.]+) 秒）", demo)
assert all("RESULT: PASS on DS-Bot 0.4.7（" in t for t in mp)
inv_units_fail = len(re.findall(r"FAIL: 单元 \d+：30 秒内 Chief 或 worker 的会话尾没加载出来", inv_soak))
inv_demo_fail = one(r"RESULT: FAIL \((\d+)\)", inv_demo)
print(dict(warm=warm, secs=secs, median=median, first6=first6, last6=last6, grace=grace[3], crash=[c[3] for c in crash], norm=(norm[0], norm[-1]), totals=totals, whole=whole, groups=groups, exit_secs=exit_secs, inv=(inv_units_fail, inv_demo_fail), loads=(load0, load1, load2)))

SOAK_READING = ("20/20，" + secs + "，引擎启动 4 次、会话段轮转 3 次；暖场 " + warm + " 秒回了 PONG；正常单元的结果文件 "
                + (str(norm[0]) if norm[0] == norm[-1] else str(norm[0]) + " 到 " + str(norm[-1])) + " 秒落盘、中位数 " + median
                + "（前 6 个 " + first6 + "、后 6 个 " + last6 + "）；正常退出后 worker 自己续跑，" + grace[3] + "文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（"
                + crash[0][3] + "、" + crash[1][3] + "文件落盘）")
DEMO_READING = "3 遍全过（" + "、".join(t[2] for t in totals) + " 秒，从开始到结束 " + whole + " 秒）"
print(dict(groups=groups, group_secs=group_secs, drops=drops))
print(SOAK_READING); print(DEMO_READING)

