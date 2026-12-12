import io
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
old = '    _n = NL + "## 只读审查（合并后，审这个日志提交）" + NL + NL + SEVENTH + NL + "## 没做的" + NL' + chr(10)
assert s.count(old) == 1, s.count(old)
new = old + '    EIGHTH = "**第八次复核（新派的 review-r38c，在 1fc01747 上；上一位审查者第八次审到一半会话结束了、没有写结论；结论在 reviews/recheck-8.md）：不通过；必改 1 条，不阻塞 3 条。** 必改的那条：1fc01747 的提交说明里写了改六处文档，实际只写出了这一页的 README——docs-r38n.py 被 patch-docs-n3.py 改 if/else 那几行时缩进掉了 4 格，非重算的那一支在 m27 之后被截断，脚本只写了 1 个文件、打印的也是「已写 1 个文件」。它预检过：缩进改回来再跑是「已写 7 个文件」，六处的文字可以用（H-213 是 8 格、分类 29 + 27 + 75 + 75 + 7 = 213）。不阻塞的 3 条：m26 的文件表没提这一批入库的脚本；ACCEPTANCE 那一句「作者做的」说了两遍、H-213 里「整个 93 个」是旧数；这次的漏和 H-213 是同一类。三条都处置了。它核过没问题的：PR 正文的文件数和检出实数一致；「## 截图」计数句、空行、三条说明各在一行（用改过的生成脚本重跑，产物和入库的逐字节相同）；第七次复核那一段抽 10 处都对；入库的 recheck-7.md 和审查者的文件逐字节相同；新增 289 行没有凭证；坏表没有；两个证据目录的 SHA256SUMS 列全（sha256sum -c rc=0）；文档守卫 34 passed。它没核的：那六处是不是还留在主工作区没提交（任务书不让它碰主工作区；作者核过：不在）。另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来是 63、实数 65（差的那 2 个是 exit4-gui.log 被 .gitignore 挡着没入库的两个 .log 的位置——见下面「没做的」）。"' + chr(10) + '    _n = _n + NL + EIGHTH + NL' + chr(10)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
