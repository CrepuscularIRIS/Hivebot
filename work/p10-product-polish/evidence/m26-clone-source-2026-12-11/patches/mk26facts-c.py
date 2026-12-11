#!/usr/bin/env python3
"""m26 第四批、第五批的数：都从入库的输出文件里读（不手抄）。用法：python3 mk26facts-c.py <检出>
产出 /tmp/r38-run/m26c-facts.json。清单那一段复用 mk26facts-b.py 里的取法（目录名换成 rerun-accept-4/、rerun-accept-5/）。
第四遍（提交 L = b9abbf4e）第 5 步不过；第五遍（提交 N = c246752e）整套重来。"""
import json
import re
import sys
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
TOT = r"^# 合计 (\d+) 项：KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)"
TITLES = {"a": "A 老批·作者 27 项（原样重跑）", "b": "B 老批·只读审查者 21 项（原样重跑）", "c": "C 新批·返修之后的写法"}
STAGES = {4: (("mut", "变异 rc="), ("a3", "开场判据的变异 rc="), ("k", "复核那几处的变异 rc="), ("full", "全量那一段 rc="), ("acc", "清单那一段 rc=")),
          5: (("mut", "变异 rc="), ("a3", "开场判据的变异 rc="), ("k", "复核那几处的变异 rc="), ("full", "全量那一段 rc="), ("acc", "清单那一段 rc="))}
F = {}
for tag, H8, CK in ((4, "b9abbf4e", "/tmp/bot-wt/r38l"), (5, "c246752e", "/tmp/bot-wt/r38n")):
    G = {"checkout": CK}
    p = "rerun-accept-%d/" % tag

    def rd(rel, p=p):
        return (M / rel.replace("rerun-accept-2/", p)).read_text(encoding="utf-8", errors="replace")

    exec(compile(src[A:B], "facts-b-accept", "exec"), {"re": re, "rd": rd, "one": one, "F": G})
    G["acc_same"], G["acc_diff"] = G["acc_same"]
    G["accept_rc"] = one(r"^accept rc=(\d+)", rd("rerun-accept-2/accept.driver"), int)
    G["head"] = one(r"被测提交 ([0-9a-f]{8})", (M / ("rerun-%d-driver.out" % tag)).read_text(encoding="utf-8"))
    assert G["head"] == H8 == G["acc_repo"], (G["head"], H8, G["acc_repo"])
    drv = [l.strip() for l in (M / ("rerun-%d-driver.out" % tag)).read_text(encoding="utf-8").splitlines() if l.strip()]
    G["driver"] = drv

    def stage(prefix):
        hit = [l for l in drv if l.startswith(prefix)]
        assert len(hit) == 1, (prefix, hit)
        return hit[0]

    G["key"] = {k: stage(pfx) for k, pfx in STAGES[tag]}
    if tag == 5:      # 开场判据那一段在驱动里第一次 rc=1（H-202）；取重跑的那一行
        first = [l for l in drv if l.startswith("开场判据的变异 rc=")]
        assert len(first) == 1 and "rc=1" in first[0].split(), first
        G["a3_first"] = first[0]
        d2 = (M / "rerun-5b-driver.out").read_text(encoding="utf-8").splitlines()
        l2 = [l for l in d2 if l.startswith("重跑")]
        assert len(l2) == 1, d2
        G["key"]["a3"] = l2[0]
        G["a3_rerun_note"] = d2[0]
        G["a3_checkout"] = " /tmp/bot-wt/r38k"
    G["rc"] = {k: one(r"rc=(\d+)", v, int) for k, v in G["key"].items()}
    G["t"] = {k: v.split()[-1] for k, v in G["key"].items()}
    G["t0"] = drv[0].split()[2]
    G["end"] = drv[-1]
    m38 = (M / ("mutations/on-%s-mut-r38b.txt" % H8)).read_text(encoding="utf-8")
    G["m38"] = one(TOT, m38, int)
    G["mut_base"] = one(r"^BASELINE rc=0 (\d+ passed, \d+ subtests passed in [\d.]+s)", m38)
    G["abcd"] = {k: one(r"^# " + re.escape(t) + r"：合计 (\d+) 项，KILLED (\d+)，SURVIVED (\d+)，SKIPPED (\d+)", m38, int) for k, t in TITLES.items()}
    G["ma3"] = one(TOT, (M / ("mutations/on-%s-mut-a3.txt" % H8)).read_text(encoding="utf-8"), int)
    G["a3_base"] = one(r"BASELINE rc=0 (\d+ passed)", (M / ("mutations/on-%s-mut-a3.txt" % H8)).read_text(encoding="utf-8"))
    mk = (M / ("mutations/on-%s-mut-r38c.txt" % H8)).read_text(encoding="utf-8")
    G["mk"] = one(TOT, mk, int)
    G["kc"] = [l.split(None, 2) for l in mk.splitlines() if l.startswith(("KILLED", "SURVIVED"))]
    G["k_base"] = one(r"BASELINE rc=0 (\d+ passed[^;\n]*)", mk)
    pt = (M / ("mutations/on-%s-pytest.txt" % H8)).read_text(encoding="utf-8")
    G["pytest_rc"] = one(r"^pytest rc=(\d+)", pt, int)
    G["pytest"] = one(r"^(\d+ passed, \d+ subtests passed in [\d.]+s.*?)\n", re.sub(r"\(\d:\d\d:\d\d\)", "", pt) + "\n", what="pytest").strip()
    G["mc"] = one(r"(pass=\d+ fail=\d+)", (M / ("mutations/on-%s-model-check.txt" % H8)).read_text(encoding="utf-8"))
    o = lambda name: rd("rerun-accept-2/out/" + name)
    G["step02"] = [l.strip() for l in o("02-fresh-boot.txt").splitlines() if re.search(r"A4-marker|boot-check exit|A4\.1|RESULT:", l)]
    G["step05"] = [l.strip() for l in o("05-crash-recovery.txt").splitlines() if re.search(r"C5|C8|RESULT:|new-part|newpart", l)]
    G["row05"] = [r for r in G["rows"] if r[0].startswith("05")]
    leak = []
    for q in sorted(M.rglob("*")):
        rel = str(q.relative_to(M))
        if q.is_file() and q.suffix in (".txt", ".out") and (rel.startswith((p + "clean-install-walk/", p + "demo/")) or rel in (
                p + "summary.txt", p + "run.out", p + "accept.driver", p + "driver.out", "rerun-%d-driver.out" % tag)):
            if CK in q.read_text(encoding="utf-8", errors="replace"):
                leak.append(rel)
    G["leak_files"] = leak
    G["png"] = sum(1 for q in (M / p.rstrip("/")).rglob("*.png"))
    F["r%d" % tag] = G
R4, R5 = F["r4"], F["r5"]
assert R4["pytest"].startswith("431 passed") and R5["pytest"].startswith("442 passed") and R4["pytest_rc"] == R5["pytest_rc"] == 0, (R4["pytest"], R5["pytest"])
assert R4["accept_rc"] == 1 and (R4["acc_same"], R4["acc_diff"]) == (13, 1), (R4["accept_rc"], R4["acc_same"], R4["acc_diff"])
assert R5["accept_rc"] == 0 and (R5["acc_same"], R5["acc_diff"]) == (14, 0) and all(r[2] == "一致" for r in R5["rows"]), (R5["accept_rc"], R5["acc_same"])
for G in (R4, R5):
    assert all(v == 0 for v in G["rc"].values()), G["rc"]
    assert G["m38"][2] == 0 and G["abcd"]["c"][2] == G["abcd"]["c"][3] == 0 and G["ma3"][2] == G["ma3"][3] == 0, G["m38"]
    assert G["mk"][0] == G["mk"][1] == 9 and [x[1] for x in G["kc"]] == ["K%02d" % n for n in range(1, 10)], G["kc"]
    assert G["leak_files"] == [], G["leak_files"]
    assert any("A4.1 OK: W1=done" in l for l in G["step02"]) if G is R5 else True, G["step02"]
rv = (M / "reviews/recheck-1-mut-mine.txt").read_text(encoding="utf-8")
F["rv33"] = one(TOT, rv, int)
F["rv33_survived"] = [l.split()[1] for l in rv.splitlines() if l.startswith("SURVIVED")]
mine = (M / "reviews/recheck-1-mut-mine-on-c246752e.txt").read_text(encoding="utf-8")
F["rv33_on_N"] = one(TOT, mine, int)
F["rv33_on_N_skipped"] = [l.split()[1] for l in mine.splitlines() if l.startswith("SKIPPED")]
F["rv_redo"] = one(TOT, (M / "reviews/recheck-1-mut-mine-redo-on-c246752e.txt").read_text(encoding="utf-8"), int)
assert F["rv33_on_N"] == [33, 31, 0, 2] and F["rv33_on_N_skipped"] == ["Y24", "Y33"] and F["rv_redo"] == [2, 2, 0, 0], (F["rv33_on_N"], F["rv33_on_N_skipped"], F["rv_redo"])
assert not (set(F["rv33_survived"]) & set(F["rv33_on_N_skipped"])), (F["rv33_survived"], F["rv33_on_N_skipped"])      # 它存活的那 6 项都在变红的 31 项里
F["rv87"] = one(TOT, (M / "reviews/recheck-1-mut-r38b-mine.txt").read_text(encoding="utf-8"), int)
Path("/tmp/r38-run/m26c-facts.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf-8")
show = {k: v for k, v in F.items() if not isinstance(v, dict)}
for tag in ("r4", "r5"):
    G = F[tag]
    show[tag] = {k: v for k, v in G.items() if k not in ("rows", "driver")}
    show[tag]["rows"] = len(G["rows"])
print(json.dumps(show, ensure_ascii=False, indent=1))
