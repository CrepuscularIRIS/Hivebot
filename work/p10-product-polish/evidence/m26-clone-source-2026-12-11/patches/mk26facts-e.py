#!/usr/bin/env python3
"""mk26facts-e：第三次复核之后这一批的数。读 m26 里已入库的文件（mk26e.py --write 之后），在 m26d-facts.json 上加：
r8（第八遍：清单第 2 步不过，只读到 7 步）、r9（第九遍：同一个提交整套重来）、t3（第三次复核的变异、作者的先红后绿、PR 头上的全量），
写到 /tmp/r38-run/m26e-facts.json。用法：python3 mk26facts-e.py <检出>"""
import io, json, re, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve()
M = R / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"
F = json.load(io.open("/tmp/r38-run/m26d-facts.json", encoding="utf-8"))
H8T = "a592d613"


def rd(rel):
    return (M / rel).read_text(encoding="utf-8", errors="replace")


def one(pat, text, conv=str, what=""):
    m = re.search(pat, text, re.M)
    assert m, (what, pat[:50])
    if conv is str:
        return m.group(1) if m.lastindex else m.group(0)
    return conv(*m.groups()) if m.lastindex else conv(m.group(0))


def counts(rel):
    t = rd(rel)
    k = len(re.findall(r"(?m)^KILLED ", t)); s = len(re.findall(r"(?m)^SURVIVED ", t)); p = len(re.findall(r"(?m)^SKIPPED ", t))
    return [k + s + p, k, s, p]


def clean(t):
    return re.sub(r"\(\d:\d\d:\d\d\)", "", t)


def run_facts(pre, ck, drvname, ptname, mcname):
    """一遍清单的数：pre 是 rerun-accept-N/ 这个前缀。"""
    X = {"head": H8T, "checkout": ck}
    summ = rd(pre + "summary.txt")
    rows = []
    for m in re.finditer(r"(?m)^(\S+)\s+rc=(\d+)（期望 (\d+)）(一致|不一致)\s+用时 (\d+) 秒[ \t]*(.*)$", summ):
        rows.append([m.group(1), m.group(2), m.group(4), int(m.group(5)), m.group(6).strip()])
    X["rows"] = rows
    mm = re.search(r"和期望一致的步骤：(\d+)；不一致的步骤：(\d+)", summ)
    assert mm, summ[-200:]
    X["acc_same"], X["acc_diff"] = [int(mm.group(1))], [int(mm.group(2))]
    X["accept_rc"] = one(r"^accept rc=(\d+)", rd(pre + "accept.driver"), int)
    drv = [l.strip() for l in rd(drvname).splitlines() if l.strip()]
    X["driver"] = drv
    X["t0"] = drv[0].split()[2]
    X["t_full"] = [l for l in drv if l.startswith("全量那一段 rc=")][0].split()[-1]
    X["t_acc"] = [l for l in drv if l.startswith("清单那一段 rc=")][0].split()[-1]
    X["end"] = drv[-1]
    pt = rd(ptname)
    X["pytest_rc"] = one(r"^pytest rc=(\d+)", pt, int)
    X["pytest"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", clean(pt) + "\n").strip()
    X["mc"] = one(r"(pass=\d+ fail=\d+)", rd(mcname))
    o = lambda name: rd(pre + "out/" + name)
    X["step02"] = [l.strip() for l in o("02-fresh-boot.txt").splitlines() if re.search(r"A4 |A4\.1|RESULT:|^  \{|no-marker-call", l)]
    X["step02b"] = [l.strip() for l in o("02b-settle.txt").splitlines() if "安顿" in l] if (M / (pre + "out/02b-settle.txt")).exists() else []
    X["step07"] = [l.strip() for l in o("07-ui-footprint.txt").splitlines() if re.search(r"^R[123]|RESULT", l)] if (M / (pre + "out/07-ui-footprint.txt")).exists() else []
    X["chk"] = re.findall(r"^第 1[12]-\S+ 步克隆到的提交：(\S+)；被测的提交：(\S+)；(\S+)$", summ, re.M)
    leak = []
    for q in sorted((M / pre.rstrip("/")).rglob("*")):
        rel = str(q.relative_to(M))
        # out/ 里各步的 provision 输出本来就一行行写着「plugin: installed dsh-superagent from <被测检出>/app/superagent」，不算泄漏；
        # 只查汇总、驱动的输出和走查、演示两个子树（和 mk26facts-d.py 一样）
        if not rel.startswith((pre + "clean-install-walk/", pre + "demo/")):
            continue
        if q.is_file() and q.suffix in (".txt", ".out") and ck in q.read_text(encoding="utf-8", errors="replace"):
            leak.append(rel)
    for rel in (pre + "summary.txt", pre + "run.out", pre + "accept.driver", pre + "driver.out", drvname):
        q = M / rel
        if q.is_file() and ck in q.read_text(encoding="utf-8", errors="replace"):
            leak.append(rel)
    X["leak_files"] = leak
    X["png"] = sum(1 for q in (M / pre.rstrip("/")).rglob("*.png"))
    return X


# ---- 第八遍：清单第 2 步不过（A4-worker：180 秒里标记没写；Chief 没派出 W1），02b 到 07 没有跑
R8 = run_facts("rerun-accept-8/", "/tmp/bot-wt/r38q2", "rerun-8-driver.out", "mutations/on-%s-pytest.txt" % H8T, "mutations/on-%s-model-check.txt" % H8T)
assert R8["pytest"].startswith("455 passed") and R8["pytest_rc"] == 0 and R8["mc"] == "pass=15 fail=0", (R8["pytest"], R8["mc"])
assert R8["accept_rc"] == 1 and R8["acc_same"] == [6] and R8["acc_diff"] == [1] and len(R8["rows"]) == 7 and [r[0] for r in R8["rows"] if r[2] != "一致"] == ["02-fresh-boot"], (R8["accept_rc"], R8["acc_same"], [r[0] for r in R8["rows"]])
assert any("A4 FAIL: marker not written in 180s" in l for l in R8["step02"]) and any("no-such-work" in l for l in R8["step02"]) and any("no-marker-call" in l for l in R8["step02"]), R8["step02"]
assert len(R8["chk"]) == 2 and all(a == b == H8T and v == "一致" for a, b, v in R8["chk"]) and R8["leak_files"] == [], (R8["chk"], R8["leak_files"])   # 第 2 步不过，但 08–12 照跑，第 11、12 步的克隆核对照做
F["r8"] = R8
# ---- 第九遍：同一个提交整套重来
R9 = run_facts("rerun-accept-9/", "/tmp/bot-wt/r38q2", "rerun-9-driver.out", "mutations/on-%s-pytest-2.txt" % H8T, "mutations/on-%s-model-check-2.txt" % H8T)
assert R9["pytest"].startswith("455 passed") and R9["pytest_rc"] == 0 and R9["mc"] == "pass=15 fail=0", (R9["pytest"], R9["mc"])
assert R9["accept_rc"] == 0 and R9["acc_same"] == [14] and R9["acc_diff"] == [0] and len(R9["rows"]) == 14 and all(r[2] == "一致" for r in R9["rows"]), (R9["accept_rc"], R9["acc_same"], [r[:3] for r in R9["rows"]])
assert len(R9["chk"]) == 2 and all(a == b == H8T and v == "一致" for a, b, v in R9["chk"]), R9["chk"]
assert R9["leak_files"] == [] and any(l.startswith("R3 OK") for l in R9["step07"]) and any("A4.1 OK: W1=done" in l for l in R9["step02"]), (R9["leak_files"], R9["step07"], R9["step02"])
F["r9"] = R9
# ---- 第三次复核的变异、作者的先红后绿、PR 头上的全量
F["t3"] = {
    "rv_mut2_on_head": counts("reviews/recheck-3-out/mut2-on-e7ef6275.txt"),
    "rv_mut2b_on_head": counts("reviews/recheck-3-out/mut2b-on-e7ef6275.txt"),
    "rv_mut3_on_head": counts("reviews/recheck-3-out/mut3-on-e7ef6275.txt"),
    "rv_mut3b_on_head": counts("reviews/recheck-3-out/mut3b-on-e7ef6275.txt"),
    "rv_mut3_skipped": re.findall(r"(?m)^SKIPPED (\S+)", rd("reviews/recheck-3-out/mut3-on-e7ef6275.txt")),
    "rv_mut3_survived": re.findall(r"(?m)^SURVIVED (\S+)", rd("reviews/recheck-3-out/mut3-on-e7ef6275.txt")),
    "rv_mut3b_survived": re.findall(r"(?m)^SURVIVED (\S+)", rd("reviews/recheck-3-out/mut3b-on-e7ef6275.txt")),
    "m3_on_t": counts("mutations/on-%s-mut3.txt" % H8T),
    "m3_on_t_skipped": re.findall(r"(?m)^SKIPPED (\S+)", rd("mutations/on-%s-mut3.txt" % H8T)),
    "m3b_on_t": counts("mutations/on-%s-mut3b.txt" % H8T),
    "m3b_on_t_survived": re.findall(r"(?m)^SURVIVED (\S+)", rd("mutations/on-%s-mut3b.txt" % H8T)),
    "m3_redo": one(r"^# 合计 (\d+) 项：KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)", rd("mutations/on-%s-mut3-redo.txt" % H8T), lambda a, b, c, d: [int(a), int(b), int(c), int(d)]),
    "red15": one(r"^(\d+ failed, \d+ passed.*?) in [\d.]+s", rd("tdd/red-15-goto-team-pin-first-version.txt")),
    "green15": one(r"^(\d+ passed.*?) in [\d.]+s", rd("tdd/green-15-goto-team-pin.txt")),
    "guard_t": one(r"^(\d+ passed.*?) in [\d.]+s", rd("tdd/guard-after-t.txt")),
    "pytest_head": one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", clean(rd("mutations/on-e7ef6275-pytest.txt")) + "\n").strip(),
    "mc_head": one(r"(pass=\d+ fail=\d+)", rd("mutations/on-e7ef6275-model-check.txt")),
}
T3 = F["t3"]
assert T3["rv_mut2_on_head"][:3] == [18, 16, 0] and T3["rv_mut3_on_head"][2] == 1 and T3["rv_mut3_survived"] == ["G07"] and sorted(T3["rv_mut3b_survived"]) == ["G09", "G10"], T3
assert T3["m3_on_t"][2] == 0 and sorted(T3["m3_on_t_skipped"]) == ["G01", "G02", "G05", "W04"] and T3["m3b_on_t_survived"] == [] and T3["m3_redo"] == [3, 3, 0, 0], T3
assert T3["red15"].startswith("1 failed, 7 passed") and T3["green15"].startswith("69 passed") and T3["guard_t"].startswith("40 passed") and T3["pytest_head"].startswith("450 passed") and T3["mc_head"] == "pass=15 fail=0", T3
io.open("/tmp/r38-run/m26e-facts.json", "w", encoding="utf-8").write(json.dumps(F, ensure_ascii=False, indent=1))
print("ok r8", R8["accept_rc"], R8["acc_same"], len(R8["rows"]), "png", R8["png"], "| r9", R9["accept_rc"], R9["acc_same"], len(R9["rows"]), R9["pytest"][:40], "png", R9["png"], "|", T3["m3_on_t"], T3["m3b_on_t"], T3["m3_redo"])
