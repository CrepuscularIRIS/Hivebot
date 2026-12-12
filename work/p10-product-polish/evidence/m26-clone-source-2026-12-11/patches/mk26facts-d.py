#!/usr/bin/env python3
"""m26 第六批的数：都从入库的输出文件里读（不手抄）。用法：python3 mk26facts-d.py <检出>
产出 /tmp/r38-run/m26d-facts.json。第六遍（提交 Q2 = d5ed77e4，第二次复核之后）。清单那一段复用 mk26facts-b.py 里的取法（目录名换成 rerun-accept-6/）。"""
import json, re, sys
from pathlib import Path
M = Path(sys.argv[1]) / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11"


def one(pat, text, conv=str, what=""):
    m = re.search(pat, text, re.M)
    assert m, what or pat
    if m.groups() == ():
        return conv(m.group(0))
    return [conv(x) for x in m.groups()] if len(m.groups()) > 1 else conv(m.group(1))


src = Path("/tmp/r38-run/mk26facts-b.py").read_text(encoding="utf-8")
A = src.index("# ---- 入库的验收清单"); B = src.index("# ---- 被测检出的路径有没有进输出")
TOT4 = r"^# 合计 (\d+) 项：KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)"
TOT3 = r"^# 合计 (\d+) 项：KILLED (\d+)，SURVIVED (\d+)$"
H8, CK, p = "d5ed77e4", "/tmp/bot-wt/r38q", "rerun-accept-6"
H8B, CKB = "e95721d1", "/tmp/bot-wt/r38q2"
p += "/"
F = {"head": H8, "checkout": CK, "head2": H8B, "checkout2": CKB}
G = F


def rd(rel):
    return (M / rel.replace("rerun-accept-2/", p)).read_text(encoding="utf-8", errors="replace")


exec(compile(src[A:B], "facts-b-accept", "exec"), {"re": re, "rd": rd, "one": one, "F": G})
G["acc_same"], G["acc_diff"] = G["acc_same"]
G["accept_rc"] = one(r"^accept rc=(\d+)", rd("rerun-accept-2/accept.driver"), int)
drv = [l.strip() for l in (M / "rerun-6-driver.out").read_text(encoding="utf-8").splitlines() if l.strip()]
G["driver"] = drv
drv3 = [l.strip() for l in (M / "rerun-6b-driver.out").read_text(encoding="utf-8").splitlines() if l.strip()]
G["driver2"] = drv3


def stage(prefix, lines=None):
    hit = [l for l in (lines or drv) if l.startswith(prefix)]
    assert len(hit) == 1, (prefix, hit)
    return hit[0]


G["key"] = {"m87": stage("四批 87 项 rc="), "a3": stage("开场判据的变异 rc="), "k9": stage("复核第一轮那 9 处 rc="), "y33": stage("复核者第一轮的 33 项 rc="),
            "redo": stage("跳过的两项重做 rc="), "acc": stage("清单那一段 rc="),
            "m2": stage("复核者第二轮 18 项 rc=", drv3), "m2b": stage("复核者第二轮补做 3 项 rc=", drv3), "e": stage("作者的 E01–E06 rc=", drv3),
            "full": stage("全量那一段 rc=", drv3)}
G["rc"] = {k: one(r"rc=(\d+)", v, int) for k, v in G["key"].items()}
G["t"] = {k: v.split()[-1] for k, v in G["key"].items()}
G["t0"] = drv[0].split()[2]
G["end"] = drv[-1]                      # 清单那一段结束时（d5ed77e4）
G["end2"] = drv3[-1]                    # 第二段结束时（e95721d1）
G["t02"] = drv3[0].split()[2]
mu = lambda n, h=H8: (M / ("mutations/on-%s-%s.txt" % (h, n))).read_text(encoding="utf-8")
mub = lambda n: mu(n, H8B)
G["m87"] = one(TOT4, mu("mut-r38b"), int)
G["m87_base"] = one(r"^BASELINE rc=0 (\d+ passed, \d+ subtests passed in [\d.]+s)", mu("mut-r38b"))
TITLES = {"a": "A 老批·作者 27 项（原样重跑）", "b": "B 老批·只读审查者 21 项（原样重跑）", "c": "C 新批·返修之后的写法"}
G["abcd"] = {k: one(r"^# " + re.escape(t) + r"：合计 (\d+) 项，KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)", mu("mut-r38b"), int) for k, t in TITLES.items()}
G["ma3"] = one(TOT4, mu("mut-a3"), int)
G["a3_base"] = one(r"BASELINE rc=0 (\d+ passed)", mu("mut-a3"))
G["mk9"] = one(TOT4, mu("mut-r38c"), int)
G["k9_base"] = one(r"BASELINE rc=0 (\d+ passed[^;\n]*)", mu("mut-r38c"))
G["y33"] = one(TOT4, mu("mut-mine"), int)
G["y33_skipped"] = [l.split()[1] for l in mu("mut-mine").splitlines() if l.startswith("SKIPPED")]
G["redo"] = one(TOT4, mu("mut-mine-redo"), int)
G["redo_base"] = one(r"BASELINE rc=0 (\d+ passed[^;\n]*)", mu("mut-mine-redo"))
m2, m2b, e = mub("mut2"), mub("mut2b"), mub("mut-r38e")
G["m2"] = one(TOT3, m2, int)
G["m2_survived"] = [l.split()[1] for l in m2.splitlines() if l.startswith("SURVIVED")]
G["m2_skipped"] = [l.split()[1] for l in m2.splitlines() if l.startswith("SKIPPED")]
m2b0 = mu("mut2-before-the-pin")
G["m2_before"] = one(TOT3, m2b0, int)
G["m2_before_survived"] = [l.split()[1] for l in m2b0.splitlines() if l.startswith("SURVIVED")]
G["m2b"] = one(TOT3, m2b, int)
G["m2b_rows"] = [l.split(None, 2)[:2] for l in m2b.splitlines() if l.startswith(("KILLED", "SURVIVED"))]
G["e"] = one(TOT4, e, int)
G["e_base"] = one(r"BASELINE rc=0 (\d+ passed)", e)
pt = mub("pytest")
G["pytest_rc"] = one(r"^pytest rc=(\d+)", pt, int)
G["pytest"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", re.sub(r"\(\d:\d\d:\d\d\)", "", pt) + "\n", what="pytest").strip()
G["mc"] = one(r"(pass=\d+ fail=\d+)", mub("model-check"))
assert G["pytest"].startswith("447 passed"), G["pytest"]
pt0 = mu("pytest")
G["pytest_d5"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", re.sub(r"\(\d:\d\d:\d\d\)", "", pt0) + "\n").strip()
assert G["pytest_d5"].startswith("447 passed"), G["pytest_d5"]
o = lambda name: rd("rerun-accept-2/out/" + name)
G["step02"] = [l.strip() for l in o("02-fresh-boot.txt").splitlines() if re.search(r"A4-marker|boot-check exit|A4\.1|RESULT:", l)]
G["step02b"] = [l.strip() for l in o("02b-settle.txt").splitlines() if "安顿" in l]
G["step05"] = [l.strip() for l in o("05-crash-recovery.txt").splitlines() if re.search(r"C8|RESULT:", l)]
for tag in ("2", "4"):
    G["settle%s" % tag] = [l.strip() for l in (M / ("rerun-accept-%s/out/02b-settle.txt" % tag)).read_text(encoding="utf-8").splitlines() if "安顿" in l]
leak = []
for q in sorted(M.rglob("*")):
    rel = str(q.relative_to(M))
    if q.is_file() and q.suffix in (".txt", ".out") and (rel.startswith((p + "clean-install-walk/", p + "demo/")) or rel in (
            p + "summary.txt", p + "run.out", p + "accept.driver", p + "driver.out", "rerun-6-driver.out", "rerun-6b-driver.out")):
        if CK in q.read_text(encoding="utf-8", errors="replace") or (rel == "rerun-6b-driver.out" and CKB in q.read_text(encoding="utf-8")):
            leak.append(rel)
G["leak_files"] = leak
G["png"] = sum(1 for q in (M / p.rstrip("/")).rglob("*.png"))
G["chk"] = re.findall(r"^第 1[12]-\S+ 步克隆到的提交：(\S+)；被测的提交：(\S+)；(\S+)$", rd("rerun-accept-2/summary.txt"), re.M)
# ---- 该对的
assert G["pytest"].startswith("447 passed") and G["pytest_rc"] == 0, (G["pytest"], G["pytest_rc"])
assert G["accept_rc"] == 1 and (G["acc_same"], G["acc_diff"]) == (13, 1) and [r[0] for r in G["rows"] if r[2] != "一致"] == ["07-ui-footprint"], (G["accept_rc"], G["acc_same"], G["rows"])
G["step07"] = [l.strip() for l in o("07-ui-footprint.txt").splitlines() if re.search(r"^R[123]|RESULT", l)]
assert all(v == 0 for k, v in G["rc"].items() if k not in ("m2b", "acc")), G["rc"]      # mut2b.py 自己不按存活置退出码；清单那一段 accept 自己是 rc=1
assert G["m87"] == [87, 70, 0, 17] and G["ma3"] == [4, 4, 0, 0] and G["mk9"] == [9, 9, 0, 0], (G["m87"], G["ma3"], G["mk9"])
assert G["y33"] == [33, 31, 0, 2] and G["y33_skipped"] == ["Y24", "Y33"] and G["redo"] == [2, 2, 0, 0] and G["e"] == [6, 6, 0, 0], (G["y33"], G["redo"], G["e"])
assert G["m2"] == [18, 16, 0] and G["m2_skipped"] == ["M08", "M17"], (G["m2"], G["m2_skipped"])
assert G["m2_before"] == [18, 15, 1] and G["m2_before_survived"] == ["M15"], (G["m2_before"], G["m2_before_survived"])      # 钉住之前：M15 活着（H-204）
assert G["m2b"][0] == 3 and [r[0] for r in G["m2b_rows"] if r[1] == "M08"] == ["KILLED"] and [r[0] for r in G["m2b_rows"] if r[1] == "M17"] == ["KILLED"] and [r[0] for r in G["m2b_rows"] if r[1] == "M19"] == ["SURVIVED"], G["m2b_rows"]
assert G["leak_files"] == [], G["leak_files"]
assert any("A4.1 OK: W1=done" in l for l in G["step02"]), G["step02"]
assert len(G["chk"]) == 2 and all(a == b == H8 and v == "一致" for a, b, v in G["chk"]), G["chk"]
assert "431" not in G["pytest"]
# ---- 第七遍（最终提交 a92f74d1：全量、清单整遍）
H8C, CK3, p7 = "a92f74d1", "/tmp/bot-wt/r38q2", "rerun-accept-7/"
R7 = {}


def rd7(rel):
    return (M / rel.replace("rerun-accept-2/", p7)).read_text(encoding="utf-8", errors="replace")


exec(compile(src[A:B], "facts-b-accept-7", "exec"), {"re": re, "rd": rd7, "one": one, "F": R7})
R7["acc_same"], R7["acc_diff"] = R7["acc_same"]
R7["head"] = H8C
R7["accept_rc"] = one(r"^accept rc=(\d+)", rd7("rerun-accept-2/accept.driver"), int)
drv7 = [l.strip() for l in (M / "rerun-7-driver.out").read_text(encoding="utf-8").splitlines() if l.strip()]
R7["driver"] = drv7
R7["t0"] = drv7[0].split()[2]
R7["t_full"] = [l for l in drv7 if l.startswith("全量那一段 rc=")][0].split()[-1]
R7["t_acc"] = [l for l in drv7 if l.startswith("清单那一段 rc=")][0].split()[-1]
R7["end"] = drv7[-1]
pt7 = mu("pytest", H8C)
R7["pytest_rc"] = one(r"^pytest rc=(\d+)", pt7, int)
R7["pytest"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", re.sub(r"\(\d:\d\d:\d\d\)", "", pt7) + "\n", what="pytest7").strip()
R7["mc"] = one(r"(pass=\d+ fail=\d+)", mu("model-check", H8C))
o7 = lambda name: rd7("rerun-accept-2/out/" + name)
R7["step02"] = [l.strip() for l in o7("02-fresh-boot.txt").splitlines() if re.search(r"A4-marker|boot-check exit|A4\.1|RESULT:", l)]
R7["step02b"] = [l.strip() for l in o7("02b-settle.txt").splitlines() if "安顿" in l]
R7["step05"] = [l.strip() for l in o7("05-crash-recovery.txt").splitlines() if re.search(r"C8|RESULT:", l)]
R7["step07"] = [l.strip() for l in o7("07-ui-footprint.txt").splitlines() if re.search(r"^R[123]|RESULT", l)]
R7["chk"] = re.findall(r"^第 1[12]-\S+ 步克隆到的提交：(\S+)；被测的提交：(\S+)；(\S+)$", rd7("rerun-accept-2/summary.txt"), re.M)
leak7 = []
for q in sorted(M.rglob("*")):
    rel = str(q.relative_to(M))
    if q.is_file() and q.suffix in (".txt", ".out") and (rel.startswith((p7 + "clean-install-walk/", p7 + "demo/")) or rel in (
            p7 + "summary.txt", p7 + "run.out", p7 + "accept.driver", p7 + "driver.out", "rerun-7-driver.out")):
        if CK3 in q.read_text(encoding="utf-8", errors="replace"):
            leak7.append(rel)
R7["leak_files"] = leak7
R7["png"] = sum(1 for q in (M / p7.rstrip("/")).rglob("*.png"))
assert R7["pytest"].startswith("450 passed") and R7["pytest_rc"] == 0 and R7["mc"] == "pass=15 fail=0", (R7["pytest"], R7["mc"])
assert R7["accept_rc"] == 0 and (R7["acc_same"], R7["acc_diff"]) == (14, 0) and all(r[2] == "一致" for r in R7["rows"]), (R7["accept_rc"], R7["acc_same"], R7["rows"])
assert len(R7["chk"]) == 2 and all(a == b == H8C and v == "一致" for a, b, v in R7["chk"]), R7["chk"]
assert R7["leak_files"] == [] and any("R3 OK" in l for l in R7["step07"]) and any("A4.1 OK: W1=done" in l for l in R7["step02"]), (R7["leak_files"], R7["step07"], R7["step02"])
F["r7"] = R7
# 第 7 步在第六遍那个 home 上单独重跑：改之前 3 遍都不过、改之后 3 遍都过
F["s07"] = {"before": [one(r"^RESULT: (\w+)", (M / ("step07-rerun/before-fix-%d.txt" % i)).read_text(encoding="utf-8")) for i in (1, 2, 3)],
            "after": [one(r"^RESULT: (\w+)", (M / ("step07-rerun/after-fix-%d.txt" % i)).read_text(encoding="utf-8")) for i in (1, 2, 3)]}
assert F["s07"] == {"before": ["FAIL"] * 3, "after": ["PASS"] * 3}, F["s07"]
Path("/tmp/r38-run/m26d-facts.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf-8")
show = {k: v for k, v in G.items() if k != "rows"}
show["rows"] = len(G["rows"])
print(json.dumps(show, ensure_ascii=False, indent=1))
