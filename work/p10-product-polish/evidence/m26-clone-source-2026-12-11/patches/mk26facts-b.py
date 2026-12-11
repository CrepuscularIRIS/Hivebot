#!/usr/bin/env python3
"""m26 第二批（第 38 轮返修）的数：都从入库的输出文件里读（不手抄）。用法：python3 mk26facts-b.py <检出>
产出写到 /tmp/r38-run/m26b-facts.json，并在屏幕上打一份。读不到、对不上的地方直接断言失败。"""
import json
import re
import statistics
import sys
from pathlib import Path

M = Path(sys.argv[1]) / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"


def rd(rel):
    return (M / rel).read_text(encoding="utf-8", errors="replace")


def one(pat, text, conv=str, what=""):
    m = re.search(pat, text, re.M)
    assert m, what or pat
    if m.groups() == ():
        return conv(m.group(0))
    return [conv(x) for x in m.groups()] if len(m.groups()) > 1 else conv(m.group(1))


F = {}
# ---- 先红后绿
F["red3"] = one(r"^(\d+ failed, \d+ passed.*?) in [\d.]+s", rd("tdd/red-3-rework-first-version.txt"), what="red-3")
F["green5"] = one(r"^(\d+ passed.*?) in [\d.]+s", rd("tdd/green-5-rework-three-files.txt"), what="green-5")
F["red4"] = one(r"^(\d+ failed, \d+ passed.*?) in [\d.]+s", rd("tdd/red-4-a3-first-version.txt"), what="red-4")
F["green6"] = one(r"^(\d+ passed.*?) in [\d.]+s", rd("tdd/green-6-a3-three-files.txt"), what="green-6")
# ---- 变异
F["checkout"] = "/tmp/bot-wt/r38k"
F["h_driver"] = [l.strip() for l in rd("rerun-2-driver.out").splitlines() if l.strip()]
F["mut_head"] = one(r"被测提交 ([0-9a-f]{8})", F["h_driver"][0])
F["t0"] = F["h_driver"][0].split()[2]
def stage(prefix):
    hit = [l for l in F["h_driver"] if l.startswith(prefix)]
    assert len(hit) == 1, (prefix, hit)
    return hit[0]
F["h_key"] = {k: stage(pfx) for k, pfx in (("mut", "变异 rc="), ("a3", "开场判据的变异 rc="), ("full", "全量那一段 rc="), ("acc", "清单那一段 rc="), ("soak", "20 单元那一段 rc="), ("end", "结束时"))}
F["t_mut"], F["t_a3"], F["t_full"], F["t_acc"], F["t_soak"] = [F["h_key"][k].split()[-1] for k in ("mut", "a3", "full", "acc", "soak")]
for k in ("mut", "a3", "full", "acc", "soak"):
    assert "rc=0" in F["h_key"][k].split(), (k, F["h_key"][k])      # 每一段的 rc 都是 0
F["a3mut"] = one(r"^# 合计 (\d+) 项：KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)", rd("mutations/on-%s-mut-a3.txt" % F["mut_head"]), int)
F["a3mut_lines"] = [l for l in rd("mutations/on-%s-mut-a3.txt" % F["mut_head"]).splitlines() if l.startswith(("KILLED", "SURVIVED"))]
mut = rd("mutations/on-%s-mut-r38b.txt" % F["mut_head"])
assert one(r"^# 被测提交 ([0-9a-f]{8})", mut) == F["mut_head"]
F["mut_base"] = one(r"^BASELINE rc=0 (.*)$", mut)
F["new_items"] = [l for l in mut.splitlines() if l.startswith(("KILLED", "SURVIVED", "SKIPPED")) and l.split()[1].startswith("N")]
for key, title in (("a", "A 老批·作者 27 项（原样重跑）"), ("b", "B 老批·只读审查者 21 项（原样重跑）"), ("c", "C 新批·返修之后的写法")):
    F["mut_" + key] = one(r"^# " + re.escape(title) + r"：合计 (\d+) 项，KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)", mut, int)
F["mut_total"] = one(r"^# 合计 (\d+) 项：KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)", mut, int)
F["mut_skipped"] = [l.split()[1] for l in mut.splitlines() if l.startswith("SKIPPED")]
F["mut_survived"] = [l for l in mut.splitlines() if l.startswith("SURVIVED")]
F["mut_r00"] = one(r"^(KILLED\s+R00 .*)$", mut)
i = [k for k, l in enumerate(mut.splitlines()) if l.startswith("KILLED") and " R00 " in l][0]
F["mut_r00_tail"] = mut.splitlines()[i + 1].strip()
assert "failed" in F["mut_r00_tail"], F["mut_r00_tail"]
# ---- 全量、model_check
pt = rd("mutations/on-%s-pytest.txt" % F["mut_head"])
F["pytest"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", re.sub(r"\(\d:\d\d:\d\d\)", "", pt) + "\n", what="pytest").strip()
F["pytest_head"] = one(r"^# 被测提交 (\S+)", pt)
F["pytest_rc"] = one(r"^pytest rc=(\d+)", pt, int)
F["mc"] = one(r"(pass=\d+ fail=\d+)", rd("mutations/on-%s-model-check.txt" % F["mut_head"]))
# ---- 20 单元
so = rd("rerun-soak-2/soak.out"); sd = rd("rerun-soak-2/soak-driver.out")
d = json.loads(rd("rerun-soak-2/soak-out/soak.json"))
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
F["soak_units_passed"] = len([l for l in so.splitlines() if re.search(r"单元 \d+/20（[^）]*）：OK", l)])
F["cleanup"] = one(r"^(launcher=.*)$", so)
F["soak_note_lines"] = [l for l in so.splitlines() if "注意" in l]
F["soak_result"] = one(r"^(SOAK RESULT: .*)$", so)
F["soak_health"] = one(r"^RESULT: (\S+)", so)
F["soak_driver"] = [l.strip() for l in sd.splitlines()]
# ---- 入库的验收清单
sm = rd("rerun-accept-2/summary.txt"); L = sm.splitlines()
F["acc_repo"] = one(r"^repo: (\S+)", sm); F["acc_dirty"] = one(r"^dirty: (.*)$", sm)
F["acc_clone"] = one(r"^(第 11、12 步 clone 自：.*?)（没设 ACCEPT_CLONE_URL 时", sm)
F["acc_check"] = re.findall(r"^(第 1[12]-\S+ 步克隆到的提交：.*)$", sm, re.M)
assert len(F["acc_check"]) == 2, F["acc_check"]
F["acc_driver"] = [l.strip() for l in rd("rerun-accept-2/driver.out").splitlines()]
F["acc_same"] = one(r"和期望一致的步骤：(\d+)；不一致的步骤：(\d+)", sm, int)
F["acc_end"] = one(r"^(结束时：.*?)\s+\d\d:\d\d:\d\d$", sm)
rows = []
for l in L:
    m = re.match(r"^(\S+)\s+rc=(\S+)（期望 (\S+)）(\S+)\s+用时 (\d+) 秒\s*(.*)$", l)
    if m:
        rows.append((m.group(1), m.group(2), m.group(4), int(m.group(5)), m.group(6).strip()))
assert len(rows) == 14, len(rows)
F["rows"] = rows
o = lambda n: rd("rerun-accept-2/out/" + n)
F["py_acc"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s)", o("01-pytest.txt"))
t03 = [m.groups() for l in o("03-startup-timing.txt").splitlines() if (m := re.match(r"\s*([\d.]+) 秒  page=(\d+) 团队窗口=(\d+)", l))]
F["t_first_page"] = [float(a) for a, p, _ in t03 if int(p) >= 1][0]
F["t_team_page"] = [float(a) for a, _, w in t03 if int(w) >= 1][0]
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
F["d_clone_s"], F["d_sha"] = one(r"clone 好了（([\d.]+) 秒；提交 (\S+)）", dm)
F["d_main"] = one(r"主路径走通（([\d.]+) 秒）", dm)
F["d_run"] = one(r"第1 遍=([\d.]+)", dm)
F["d_from"] = one(r"从开始到结束 ([\d.]+) 秒", dm)
F["d_result"] = one(r"(RESULT: PASS on DS-Bot \S+ × \d+（repo \S+)", dm)
# ---- 被测检出的路径有没有进输出（返修修的就是它）
leak = []
for p in sorted(M.rglob("*")):
    rel = str(p.relative_to(M))
    if p.is_file() and p.suffix in (".txt", ".out") and (rel.startswith(("rerun-accept-2/clean-install-walk/", "rerun-accept-2/demo/")) or rel in ("rerun-accept-2/summary.txt", "rerun-accept-2/run.out", "rerun-accept-2/accept.driver", "rerun-accept-2/driver.out", "rerun-2-driver.out")):
        if F["checkout"] in p.read_text(encoding="utf-8", errors="replace"):
            leak.append(str(p.relative_to(M)))
F["leak_files"] = leak
F["png2"] = sum(1 for p in (M / "rerun-accept-2").rglob("*.png"))
F["files"] = sum(1 for p in M.rglob("*") if p.is_file())
F["png"] = sum(1 for p in M.rglob("*.png"))
# ---- 第二遍（e1de334c）的数：只读几处，README 里单列一段
pd = [l.strip() for l in rd("rerun-2-prev-driver.out").splitlines() if l.strip()]
F["prev"] = {
    "head": one(r"被测提交 ([0-9a-f]{8})", pd[0]),
    "driver": pd,
    "mut_total": one(r"^# 合计 (\d+) 项：KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)", rd("mutations/on-e1de334c-mut-r38b.txt"), int),
    "pytest": one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", re.sub(r"\(\d:\d\d:\d\d\)", "", rd("mutations/on-e1de334c-pytest.txt")) + "\n").strip(),
    "mc": one(r"(pass=\d+ fail=\d+)", rd("mutations/on-e1de334c-model-check.txt")),
    "soak_units": one(r"汇总：(\d+) 个单元里 (\d+) 个通过；引擎启动 (\d+) 次；轮转 (\d+) 次；总耗时 ([\d.]+) 秒", rd("rerun-soak-2-prev/soak.out")),
    "soak_result": one(r"^(SOAK RESULT: .*)$", rd("rerun-soak-2-prev/soak.out")),
    "acc_same": one(r"和期望一致的步骤：(\d+)；不一致的步骤：(\d+)", rd("rerun-accept-2-prev/summary.txt"), int),
    "acc_08": one(r"^(08-fresh-boot-fi\s+rc=\S+（期望 \S+）\S+\s+用时 \d+ 秒.*)$", rd("rerun-accept-2-prev/summary.txt")),
    "acc_evid": one(r"^(evidence: A3=FAIL.*)$", rd("rerun-accept-2-prev/out/08-fresh-boot-fi.txt")),
    "rejudge_old": one(r"旧判据（e1de334c）：\n(A3=[^\n]+)", rd("mutations/on-e1de334c-a3-rejudge.txt")),
    "rejudge_new": one(r"修好的判据（fa85326b）：\n(A3=[^\n]+)", rd("mutations/on-e1de334c-a3-rejudge.txt")),
}
assert F["prev"]["head"] == "e1de334c" and F["prev"]["acc_same"] == [11, 1], F["prev"]
Path("/tmp/r38-run/m26b-facts.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(F, ensure_ascii=False, indent=1))
