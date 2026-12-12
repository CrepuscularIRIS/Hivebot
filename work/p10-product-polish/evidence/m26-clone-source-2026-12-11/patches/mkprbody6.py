#!/usr/bin/env python3
"""第五次复核之后补 PR #70 的正文，并改正它指出的三处（提交表的顺序、「数」的标题里同一句话说了两遍、第八遍和第九遍写的是驱动的起止）。
用法：python3 mkprbody6.py <新提交的 8 位>    （在 mkprbody5.py 跑过之后的 pr-body.md 上改）"""
import io, sys
S3 = sys.argv[1]
p = "/tmp/r38-run/pr-body.md"
s = io.open(p, encoding="utf-8").read()
BT = chr(96)
NL = chr(10)

def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:50])
    s = s.replace(old, new)

lines = s.split(NL)
e7 = [l for l in lines if l.startswith("| " + BT + "e7ef6275" + BT + " |")]
a9 = [l for l in lines if l.startswith("| " + BT + "a92f74d1" + BT + " |")]
assert len(e7) == 1 and len(a9) == 1
lines.remove(e7[0])
lines.insert(lines.index(a9[0]), e7[0])
s = NL.join(lines)
head = [l for l in s.split(NL) if l.startswith("## 数（")]
assert len(head) == 1
rep(head[0], "## 数（第六遍的清单和前几批变异在 d5ed77e4 的干净检出上，第二轮的 18 + 3 项、E01–E06 和全量在 e95721d1 的干净检出上，第七遍在 a92f74d1 的干净检出上，第八遍、第九遍的全量和清单在 a592d613 的干净检出上；作者做的。最后一次整遍跑全量的是 a592d613（455 条）。脚本和测试的最后一个提交是 " + BT + S3 + BT + "，只动文档和文档守卫那一个测试文件，收集到 457 条；整遍在合并之后的主线上跑（m27））")
rep("入库的验收清单（18:53:59–19:13:03）", "入库的验收清单（18:57:37–19:13:03）")
rep("入库的验收清单（14 步，19:13:59–19:39:14）", "入库的验收清单（14 步，19:17:36–19:39:14）")
row = [l for l in s.split(NL) if l.startswith("| " + BT + "62818493" + BT + " |")]
assert len(row) == 1
rep(row[0] + NL, row[0] + NL +
    "| " + BT + S3 + BT + " | 第五次复核的记录和 4 条意见的处置表；文档守卫的范围加一条测试钉住（测试 12 → 13 条）；ACCEPTANCE 的 pytest 行写明 457 是收集到的条数；转义多打的一个反斜杠改掉；幻觉日志 H-209、H-210，共 210 条。产品代码没动 |" + NL)
fourth = [l for l in s.split(NL) if l.startswith("**第四次复核（同一位审查者，在 " + BT + "b33d3703" + BT + " 上")]
assert len(fourth) == 1
rep(fourth[0] + NL, fourth[0] + NL + NL +
    "**第五次复核（同一位审查者，在 " + BT + "62818493" + BT + " 上，只看第四次之后那一个提交和 PR 正文）：通过；必改 0 条、不阻塞 4 条。** 它实跑文档守卫 12 passed，试了四种改法（三种被拦住，范围缩回 docs/product 拦不住）；第四次 5 条都处置了；新写的几段和记录对得上。4 条都处置了：ACCEPTANCE 的 pytest 行把没跑过的数写成全过（改成写明是收集到的条数）、转义多打一个反斜杠、守卫的范围没钉住（加一条测试）、PR 正文三处小错。它没核的：全量、清单、20 单元没有跑。逐条见证据页 README「只读审查」。" + NL)
rep("- 第四次复核之后的那个提交只改文档和文档守卫，全量没有在它上单独跑：合并之后在主线上跑（m27）。",
    "- 第四次、第五次复核之后的两个提交只改文档和文档守卫（收集到 457 条），全量没有在它们上单独跑：合并之后在主线上跑（m27）。")
assert "@@" not in s
io.open(p, "w", encoding="utf-8").write(s)
print("ok", S3, len(s.split(NL)), "行")
