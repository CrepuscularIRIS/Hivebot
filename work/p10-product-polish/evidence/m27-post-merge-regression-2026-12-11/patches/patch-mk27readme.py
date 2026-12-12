#!/usr/bin/env python3
"""在 mk27readme.py 上打补丁，生成 mk27readme2.py（原件不动）：
1. 「## 文件」里 run/ 那一行的个数改成现算的（原来写死 14 个、13 张、3 张）；
2. 加「只读审查（合并前的最后一次）」一节：第六次复核的结论和那一条不阻塞的处置（K-084）；
3. 「没做的」加一条 K-084；「文件」表加 reviews/ 一行。
用法：python3 patch-mk27readme.py"""
import io
s = io.open("/tmp/r38-run/mk27readme.py", encoding="utf-8").read()

def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60])
    s = s.replace(old, new)

rep('A("| run/ | summary.txt、run.out、driver.out；out/（清单每一步的输出，14 个）、shots/（13 张）、clean-install-walk/（走查每一步的输出和 3 张截图）、demo/（演示每一步的输出和截图） |")\n',
    'cntf = lambda sub: sum(1 for p in (M / "run" / sub).rglob("*") if p.is_file())\n'
    'A("| run/ | summary.txt、run.out、driver.out；out/（清单每一步的输出，%d 个）、shots/（%d 张）、clean-install-walk/（走查每一步的输出 %d 个、%d 张截图）、demo/（演示每一步的输出和截图：文件 %d 个、其中截图 %d 张） |" % (cntf("out"), cnt("shots"), cntf("clean-install-walk/steps"), cnt("clean-install-walk"), cntf("demo"), cnt("demo")))\n'
    'A("| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-4-out 不在这里——这是 m27 自己收的那一份；recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |".replace("recheck-4-out 不在这里——这是 m27 自己收的那一份；", ""))\n')
rep('A("- %s（%s）。" % (F["mc"], q("model_check rc=" + F["mc_rc"])))\nA("")\n',
    'A("- %s（%s）。" % (F["mc"], q("model_check rc=" + F["mc_rc"])))\nA("")\n'
    'A("## 只读审查（合并前的最后一次）")\nA("")\n'
    'A("**第六次复核（同一位审查者，在 %s 上，只看第五次之后那一个提交和 PR 正文，20:21–20:26；结论在 reviews/recheck-6.md）：通过；必改 0 条，不阻塞 1 条，可以合并。** 第五次的 4 条都改到位：ACCEPTANCE 的 pytest 行写明 457 是收集到的条数（它实跑文档守卫 13 passed）；幻觉日志第 277 行是一个反斜杠；范围测试对着「缩回 docs/product」的改法变红，和作者的 red-17a 一致；PR 正文的提交表顺序、「数」的标题、第八遍和第九遍的起止都对。它顺手核过的：证据页和 LOG 里第五次那几段、H-209 和 H-210（幻觉日志 210 行，分类 29 + 27 + 74 + 73 + 7）、RELEASE-NOTES、KNOWN-ISSUES 第四节；%s 新增 655 行没有凭证、占位、坏表。它没核的：全量、清单、20 单元没有跑（全量就是这一页「主工作区」那一段，清单就是这一页的主体，都是作者跑的）。" % (q("dc7f6906"), q("62818493..dc7f6906")))\nA("")\n'
    'A("不阻塞的 1 条：新加的范围测试只钉住「两个路径在名单里」，没钉住「它们真的被查」——让真正查表的那条测试跳过 docs/product 以外的文档（它的 B1），或让 problems() 对这两个文件不读表（B3），13 条照样全过。记成 K-084（%s），没有再改：两种活法都要有人专门去改查表的那一段才会发生，合并前不再动。以后要钉得更死：在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来，再把逐文档的断言改成一个个文档比。" % q("docs/product/KNOWN-ISSUES.md"))\nA("")\n')
rep('A("- 合并后的回测是作者做的。")\n',
    'A("- 合并后的回测是作者做的；合并前最后一次复核（第六次）那一条不阻塞的记成 K-084，没有再改（见上面「只读审查」）。")\n')
s = s.replace('"""m27（PR #70 合并后的回测）的 README：数都从入库的输出文件里读，不手抄；产品没变的说法用 git diff 核。',
              '"""m27（PR #70 合并后的回测）的 README：数都从入库的输出文件里读，不手抄；产品没变的说法用 git diff 核。\n（mk27readme2.py = mk27readme.py + patch-mk27readme.py 的补丁：run/ 那一行现算、加第六次复核一节、K-084。）', 1)
s = s.replace('产物：/tmp/r38-run/m27-README.md、/tmp/r38-run/m27-facts.json")', '产物：/tmp/r38-run/m27-README.md、/tmp/r38-run/m27-facts.json")', 1)
compile(s, "mk27readme2.py", "exec")
io.open("/tmp/r38-run/mk27readme2.py", "w", encoding="utf-8").write(s)
print("ok", s.count(chr(10)), "行")
