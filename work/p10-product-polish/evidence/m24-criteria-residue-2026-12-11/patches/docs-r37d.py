#!/usr/bin/env python3
"""第 37 轮文档补丁 d：K-075（合并前的清单里第 11、12 步克隆的是公开仓库的主干）、H-173、变异数的补充。
只换新插入的文字，不动历史行里的占位符。用法：python3 docs-r37d.py <检出> [--write]"""
import sys
from pathlib import Path

REPO = Path(sys.argv[1]); WRITE = "--write" in sys.argv
BT = chr(96)
out = {}


def rep(t, old, new, n=1):
    assert t.count(old) == n, (t.count(old), old[:50])
    return t.replace(old, new)


def after_line(t, startswith, new_line):
    L = t.split("\n")
    i = [k for k, l in enumerate(L) if l.startswith(startswith)]
    assert len(i) == 1, (startswith, i)
    L.insert(i[0] + 1, new_line)
    return "\n".join(L)


# 1 已知缺陷
p = REPO / "docs/product/KNOWN-ISSUES.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "新增 K-074、当天修掉）", "新增 K-074、当天修掉；写这一轮的证据页时新增 K-075）")
K75 = ("| K-075 | 干净安装实走（`work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh` 第 35 行）写死从公开仓库 clone；验收清单第 12 步用的演示脚本默认也是公开仓库（K-066 加的 `DEMO_CLONE_URL`，清单的驱动没有设）。所以合并前跑的清单里，第 11、12 步测到的是公开仓库当时的主干，不是被测提交（第 37 轮合并前那一遍是 `a16da02c`） "
       "| 合并前的「14 步一致」对第 11、12 步只说明公开仓库的主干没坏，不说明这一轮的改动；要等合并后的回测才落到新代码上 "
       "| 未修：这一轮只在证据页、验收表和更新说明里写明。修法：走查脚本加一个和 `DEMO_CLONE_URL` 一样的开关，清单的驱动把被测的检出传给第 11、12 步 "
       "| `work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/accept/summary.txt`（第 11、12 步的输出里写的是 `repo a16da02`）；`scripts/demo/demo-run.sh` 第 103 行；ACCEPTANCE.md 清单那一行 |").replace("`", BT)
assert [l.count(" | ") for l in K75.split("\n")] == [4], K75.count(" | ")
t = after_line(t, "| K-062 |", K75)
t = rep(t, "（指到本地路径时目录名原来跟着路径走） |", "（指到本地路径时目录名原来跟着路径走）；干净安装实走没有加同样的开关，见 K-075 |")
out[p] = t

# 2 PLAN
p = REPO / "work/p10-product-polish/PLAN.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "第 37 轮 73 条（最大编号是 K-074）：K-069 到 K-073 转已修，新增 K-074（主路径走查的收尾等全机器的引擎，当天修了），随每轮更新） |",
        "第 37 轮 74 条（最大编号是 K-075）：K-069 到 K-073 转已修，新增 K-074（主路径走查的收尾等全机器的引擎，当天修了）和 K-075（合并前的清单里第 11、12 步测的是公开仓库的主干，未修），随每轮更新） |")
t = after_line(t, "- [x] K-069 到 K-073、K-074（第 37 轮）",
               "- [ ] K-075（第 37 轮）：合并前跑的验收清单里，第 11 步（干净安装实走）和第 12 步（演示）克隆的是公开仓库当时的主干，不是被测提交。修法：给走查脚本加一个和演示脚本一样的 clone 地址开关，清单的驱动把被测的检出传给这两步；修完在这一轮的分支上单独重跑这两步。")
out[p] = t

# 3 验收表
p = REPO / "docs/product/ACCEPTANCE.md"; t = p.read_text(encoding="utf-8")
L = t.split("\n")
i = [k for k, l in enumerate(L) if l.startswith("| 入库的验收清单 `m15-wait-window-2026-12-09/scripts/accept.sh`")]
assert len(i) == 1
row = L[i[0]]
assert row.endswith("证据 `m17-xvfb-reap-2026-12-10` |"), row[-60:]
row = row[:-len(" |")] + "第 37 轮合并前（PR #68，`5127bdde`，02:33:56–02:56:49）：14 步一致、0 步不一致（07 这一回 PASS）；其中第 11、12 步克隆的是公开仓库当时的主干（`a16da02c`），不是被测提交（K-075）。证据 `m24-criteria-residue-2026-12-11` |"
L[i[0]] = row.replace("`", BT)
out[p] = "\n".join(L)

# 4 更新说明（占位符只换新插入、新改动的两行）
p = REPO / "docs-public/RELEASE-NOTES.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "这一轮新增九条（H-164 到 H-172，共 172 条）", "这一轮新增十条（H-164 到 H-173，共 173 条）")
L = t.split("\n")
k = [n for n, l in enumerate(L) if l.startswith("- **作者的更正**：AI 幻觉日志这一轮新增十条")]
assert len(k) == 1
L[k[0]] = L[k[0]] + "还有一条是写证据页时才发现的：以前把合并前清单的「14 步一致」都当成「在被测提交上跑的」，其实第 11、12 步克隆的是公开仓库当时的主干（H-173、K-075）。"
j = [n for n, l in enumerate(L) if l.startswith("- **证据**：`work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/`")]
assert len(j) == 1
L.insert(j[0], "- **合并前跑的入库清单有一处要说明**：在 `5127bdde` 上 14 步都和期望一致，但第 11 步（干净安装实走）和第 12 步（演示）是从公开仓库 clone 的，测到的是公开仓库当时的主干，不是这一次的提交（K-075，没修）；合并后的回测才落到新代码上。")
out[p] = "\n".join(l.replace("`", BT) if ("`" in l and n in (j[0], k[0])) else l for n, l in enumerate(L))

# 5 日志
p = REPO / "work/LOG.md"; t = p.read_text(encoding="utf-8")
t = rep(t, "`d24b0f4b` 上 9 项，", "`d24b0f4b` 上 9 项（另有第一批 18 项在 `d24b0f4b` 上的那一遍：17 项变红、1 项锚点过期跳过；刷新锚点之后在 `5127bdde` 上 18 项全红），")
t = rep(t, "12 演示 PASS。结束时 app=0 engines=0 Xvfb :96=0。",
        "12 演示 PASS。结束时 app=0 engines=0 Xvfb :96=0。**第 11、12 步的输出里写的是 `repo a16da02`**：这两步克隆的是公开仓库当时的主干，不是被测提交（K-075，没修）——合并前的清单对这两步只说明公开仓库的主干没坏，合并后的回测才落到新代码上。")
out[p] = t

# 6 幻觉日志
p = REPO / "docs/product/AI-HALLUCINATION-LOG.md"; t = p.read_text(encoding="utf-8"); orig = t
t = rep(t, "第 37 轮九条", "第 37 轮十条")
t = rep(t, "| 事实记错 | 把没核实的推断、记忆或别处的说法当成事实写进文档 | 23 |", "| 事实记错 | 把没核实的推断、记忆或别处的说法当成事实写进文档 | 24 |")
H173 = ("| H-173 | 第 37 轮 | 事实记错 | 合并前跑的验收清单，记录里写成「在某提交上 14 步一致」（验收表清单那一行里的几次、几份证据页），14 步都算作在被测提交上跑的 "
        "| 第 11 步（干净安装实走）和第 12 步（演示）是从公开仓库 clone 的，测到的是公开仓库当时的主干；走查脚本连开关都没有（K-066 只给演示脚本加了） "
        "| 写这一轮的证据页、读清单输出里的 `repo` 字段时才发现 "
        "| 没有造成错误的结论（那两步没查出过问题），但记录比事实说得满；新记 K-075，在验收表、更新说明和证据页里写明 "
        "| 读清单的结论时逐步看它测的到底是哪份代码；凡是 clone 出来再跑的步骤，单独看 clone 的来源 |").replace("`", BT)
t = after_line(t, "| H-172 |", H173)
assert t.count(chr(164)) == orig.count(chr(164))
out[p] = t

for p, t in out.items():
    if p.name != "AI-HALLUCINATION-LOG.md":
        assert chr(164) not in t, p
    if WRITE:
        p.write_text(t, encoding="utf-8")
    print(p.name, "ok", len(t.encode("utf-8")))

