#!/usr/bin/env python3
"""m26 的 README：数都从入库的输出文件里读（不手抄）。用法：python3 mk26readme.py <检出>   产出写到 /tmp/r38-run/m26-README.md 和 m26-facts.json"""
import json, re, statistics, sys
from pathlib import Path

M = Path(sys.argv[1]) / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
rd = lambda rel: (M / rel).read_text(encoding="utf-8", errors="replace")
BT = chr(96)


def one(pat, text, conv=str, what=""):
    m = re.search(pat, text, re.M)
    assert m, what or pat
    if m.groups() == ():
        return conv(m.group(0))
    return [conv(x) for x in m.groups()] if len(m.groups()) > 1 else conv(m.group(1))


F = {}
# ---- 变异、全量
mut = rd("mutations/on-d22d100f-mut-r38.txt")
F["mut_total"], F["mut_killed"], F["mut_survived"], F["mut_skipped"] = one(r"# 合计 (\d+) 项：KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)", mut, int)
F["mut_baseline"] = one(r"BASELINE rc=0 (.*)", mut)
F["m00"] = one(r"KILLED\s+M00 .*", mut)
F["m00_result"] = [l.strip() for l in mut.splitlines() if "M00" in l or l.startswith("         12 failed")][-1].strip()
assert "12 failed" in F["m00_result"], F["m00_result"]
F["pytest_b"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", rd("mutations/on-d22d100f-pytest.txt").replace("(0:03:33)", "") + "\n", what="pytest")
F["pytest_b_head"] = one(r"^# 被测提交 (\S+)", rd("mutations/on-d22d100f-pytest.txt"))
F["mc_b"] = one(r"(pass=\d+ fail=\d+)", rd("mutations/on-d22d100f-model-check.txt"))
# ---- 20 单元
so = rd("rerun-soak/soak.out"); sd = rd("rerun-soak/driver.out"); d = json.loads(rd("rerun-soak/soak-out/soak.json"))
u = d["units_detail"]; normal = [x for x in u if x["kind"] == "normal"]
f = sorted(x["fileMs"] / 1000 for x in normal); t = sorted(x["totalMs"] / 1000 for x in normal)
F["soak_units"] = one(r"汇总：(\d+) 个单元里 (\d+) 个通过；引擎启动 (\d+) 次；轮转 (\d+) 次；总耗时 ([\d.]+) 秒", so)
F["soak_secs"] = one(r"soak\.mjs exit=0，耗时 (\d+) 秒", so)
F["warmup"] = one(r"暖场：Chief ([\d.]+) 秒 回了 PONG", so)
F["file_med"] = "%g" % statistics.median(f); F["file_lo"] = "%g" % f[0]; F["file_hi"] = "%g" % f[-1]
F["total_med"] = "%g" % statistics.median(t); F["total_lo"] = "%g" % t[0]; F["total_hi"] = "%g" % t[-1]
F["inter"] = []
for l in so.splitlines():
    m = re.search(r"(正常退出|崩溃) （单元 (\d+)，worker 开工后 ([\d.]+) 秒）", l)
    if m:
        nxt = [x for x in so.splitlines() if re.search(r"单元 %s/20（" % m.group(2), x)][0]
        fl = re.search(r"结果文件 ([\d.]+) 秒", nxt).group(1)
        how = "重启后活被自动续跑完，不要人点" if "自动续跑" in nxt else ("重启后出暂停的委派，点一次 Continue" if "Continue ok" in nxt else "?")
        F["inter"].append("%s（单元 %s，worker 开工后 %s 秒，结果文件 %s 秒落盘；%s）" % (m.group(1), m.group(2), m.group(3), fl, how))
assert len(F["inter"]) == 3, F["inter"]
F["rot_refused"] = len([l for l in so.splitlines() if "轮转第 1 次没成" in l])
F["soak_summary"] = one(r"^\S+\s+汇总：(.*)$", so)
F["soak_units_passed"] = len([l for l in so.splitlines() if re.search(r"单元 \d+/20（[^）]*）：OK", l)])
F["cleanup"] = one(r"^(launcher=.*)$", so)
F["soak_note"] = len([l for l in so.splitlines() if "注意" in l])
F["soak_driver"] = [l.strip() for l in sd.splitlines()]
F["soak_health"] = one(r"^RESULT: (\S+)", so)
# ---- 入库的验收清单
sm = rd("rerun-accept/summary.txt"); L = sm.splitlines()
F["acc_repo"] = one(r"^repo: (\S+)", sm); F["acc_dirty"] = one(r"^dirty: (.*)$", sm)
F["acc_clone"] = one(r"^(第 11、12 步 clone 自：.*?)（这两步", sm)
F["acc_driver"] = [l.strip() for l in rd("rerun-accept/driver.out").splitlines()]
F["acc_same"] = one(r"和期望一致的步骤：(\d+)；不一致的步骤：(\d+)", sm)
F["acc_end"] = one(r"^(结束时：.*?)\s+\d\d:\d\d:\d\d$", sm)
rows = []
for l in L:
    m = re.match(r"^(\S+)\s+rc=(\S+)（期望 (\S+)）(\S+)\s+用时 (\d+) 秒\s*(.*)$", l)
    if m:
        rows.append((m.group(1), m.group(2), m.group(4), int(m.group(5)), m.group(6).strip()))
assert len(rows) == 14, len(rows)
F["rows"] = rows
o = lambda n: rd("rerun-accept/out/" + n)
F["py_acc"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s)", o("01-pytest.txt"))
t03 = [m.groups() for l in o("03-startup-timing.txt").splitlines() if (m := re.match(r"\s*([\d.]+) 秒  page=(\d+) 团队窗口=(\d+)", l))]
F["t_first_page"] = [float(a) for a, p, _ in t03 if int(p) >= 1][0]
F["t_team_page"] = [float(a) for a, _, w in t03 if int(w) >= 1][0]
F["t_team_count_at_end"] = int(t03[-1][2])
F["c5"] = one(r"C5\s+点 Continue 后 (\d+) 秒结果文件落盘", o("05-crash-recovery.txt"))
F["fi"] = one(r"RESULT: PASS（(\d+) 项通过）", o("10-fault-injection.txt"))
F["r1"] = one(r'"setDefaultCards":(\d+)', o("07-ui-footprint.txt"))
F["foot_note"] = len([l for l in o("07-ui-footprint.txt").splitlines() if "注意" in l])
w = o("11-clean-install-walk.txt")
F["w_mark"] = one(r"S0\.1 准备：git clone（.*?）", w)
F["w_clone_s"] = one(r"W1a git clone 成功（([\d.]+) 秒）", w)
F["w_times"] = one(r"(TIMES clone=.*)", w)
F["w_result"] = one(r"(RESULT: PASS on DS-Bot \S+（repo \S+；.*?clone 来源：.*?）)", w)
dm = o("12-demo.txt")
F["d_clone"] = one(r"D1 取仓库：git clone（(.*?)；各遍共用）", dm)
F["d_main"] = one(r"主路径走通（([\d.]+) 秒）", dm)
F["d_run"] = one(r"第1 遍=([\d.]+)", dm)
F["d_from"] = one(r"从开始到结束 ([\d.]+) 秒", dm)
F["d_result"] = one(r"(RESULT: PASS on DS-Bot \S+ × \d+（repo \S+)", dm)
F["png"] = sum(1 for p in M.rglob("*.png"))
F["files"] = sum(1 for p in M.rglob("*") if p.is_file())
Path("/tmp/r38-run/m26-facts.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(F, ensure_ascii=False, indent=1)[:6000])