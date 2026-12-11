"""第 37 轮收尾的文档补丁（PR #68 合并之后）。数从 m25-readings.json 读（mk25readme.py 从输出文件里读出来的）。
用法：python3 docs-r37log.py <检出> [--write]"""
import json, sys
from pathlib import Path

BT = chr(96)
REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
F = json.loads(Path("/tmp/r37-run/m25-facts.json").read_text(encoding="utf-8"))
R = json.loads(Path("/tmp/r37-run/m25-readings.json").read_text(encoding="utf-8"))
M, E = F["merge_sha"], "m25-post-merge-regression-2026-12-11"


def code(s):
    return BT + s + BT


def patch(rel, pairs):
    p = REPO / rel; t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert t.count(old) == 1, (rel, t.count(old), old[:60])
        t = t.replace(old, new)
    if WRITE:
        p.write_text(t, encoding="utf-8")
    print(rel, "ok")


assert R["ok_n"] == 14 and R["nbad"] == 0, R["ok_n"]
steps = "；".join("%s %s %s（%d 秒）" % (r["id"], r["name"], r["res"], r["sec"]) for r in R["rows"])
allpass = R["ok_n"] == 14
p1 = ("**合并与合并后（06:36–06:47，作者）。** origin/main 原是 " + code("a16da02c") + "；" + code("gh pr merge 68 --merge") +
      " → " + code(M) + "（本地 06:41:33；树 == PR 头 " + code(F["pre_sha"]) + " 的树；12 个提交，460 个文件 +15290 −69；" +
      code("git diff --stat a16da02c..%s -- app/ scripts/dsbot-provision scripts/fresh-boot.sh" % M) + " 为空）。合并前最后的提交 " +
      code(F["pre_sha"]) + " 的干净检出上全量 %s、model_check %s（%s）。" % (R["pre_p"], R["pre_m"], code(E + "/pre-merge/")) +
      code("python3 /tmp/r32-run/ff-main.py %s --apply" % M) + "：work/LOG.md、PLAN.md 三方合并干净，另一个会话没提交的 15 行原样（备份 " +
      code(F["ff_backup"]) + "）；主工作区 pytest %s（带着那 3 个没提交的文件）、model_check %s。" % (R["main_p"], R["main_m"]))
p2 = ("**合并后回测（%s–%s，main %s 的干净检出 /tmp/bot-wt/r37m2，作者；%s，负载 %s → %s）：%d 步一致、%d 步不一致，accept rc=%d。** 逐步读数：%s。结束时 %s。%s证据 %s。" % (
      R["t0"], R["t1"], code(M), code("accept-run.sh"), R["l0"], R["l1"], R["ok_n"], R["nbad"], R["accept_rc"], steps, R["end_short"],
      F["k075_log"], code(E + "/")))
# work/LOG.md：接在第 37 轮那一段的后面
p = REPO / "work/LOG.md"; t = p.read_text(encoding="utf-8")
last = t.rstrip("\n").split("\n")[-1]
assert last.startswith("**再看（06:23–06:33"), last[:40]
assert "合并后回测（" not in t.split("## 2026-12-11 第 37 轮")[-1], "已经补过了"
t = t.rstrip("\n") + "\n\n" + p1 + "\n\n" + p2 + "\n\n" + F["log_wrap"] + "\n"
if WRITE:
    p.write_text(t, encoding="utf-8")
print("LOG.md ok")

patch("docs/product/ACCEPTANCE.md", [(
    "不是被测提交（K-075）。证据 " + code("m24-criteria-residue-2026-12-11") + " |",
    "不是被测提交（K-075）。证据 " + code("m24-criteria-residue-2026-12-11") + "。合并之后从 main（" + code(M) + "）的干净检出又跑了一遍（%s–%s）：%d 步一致、%d 步不一致；结束时 app=0 engines=0、Xvfb " % (
        R["t0"], R["t1"], R["ok_n"], R["nbad"]) + code(":96") + " 0 个；第 11、12 步这一次克隆到的就是合并提交；证据 " + code(E) + " |")])
patch("work/p10-product-polish/PLAN.md", [(
    "修完在这一轮的分支上单独重跑这两步。",
    "修完在这一轮的分支上单独重跑这两步。合并之后从 main 的干净检出跑的那一遍（" + code(E) + "）这两步克隆到的就是合并提交，新代码在那一遍里测到了；合并前的清单仍然测不到被测提交，这一条没修。")])
patch("docs-public/RELEASE-NOTES.md", [(
    "合并后的回测见下一节（如果有）。",
    "合并后的回测（main " + code(M) + "，作者）：入库的验收清单 14 步全部和期望一致（%s–%s；第 11、12 步这一次克隆到的就是合并提交），主工作区全量 %s；证据 %s。" % (
        R["t0"], R["t1"], R["main_p"], code(E)))])
patch("work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/README.md", [(
    "- 合并后的回测：本页先于它写；做了之后补记在这里和 " + code("work/LOG.md") + "。",
    "- 合并后的回测：本页先于它写。PR #68 合并之后（main " + code(M) + "，%s–%s）又跑了一遍入库的验收清单：%d 步一致、%d 步不一致；证据和说明在 " % (
        R["t0"], R["t1"], R["ok_n"], R["nbad"]) + code(E + "/") + "，读数也记在 " + code("work/LOG.md") + "。")])
if not WRITE:
    print("（这是干跑，没有写）")
