import io
NL = chr(10)
# ---- mk27readme2.py：run/ 那一行把 shots/ 下的文本也数进去（第九次复核必改 2 / 不阻塞 3）
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
old = 'clean-install-walk/（走查每一步的输出 %d 个、%d 张截图）、demo/（演示每一步的输出和截图：文件 %d 个、其中截图 %d 张） |" % (cntf("out"), cnt("shots"), cntf("clean-install-walk/steps"), cnt("clean-install-walk"), cntf("demo"), cnt("demo")))'
assert s.count(old) == 1, ("run row", s.count(old))
new = 'clean-install-walk/（走查每一步的输出 %d 个、%d 张截图）、demo/（演示每一步的输出和截图：文件 %d 个、其中截图 %d 张）；另有 shots/ 下的文本输出 %d 个 |" % (cntf("out"), cnt("shots"), cntf("clean-install-walk/steps"), cnt("clean-install-walk"), cntf("demo"), cnt("demo"), cntf("shots") - cnt("shots")))'
s = s.replace(old, new)
old = '"| reviews/ | recheck-6.md、recheck6-prompt.md、recheck-6-out/scope-mut.txt（第六次复核：结论、任务书、它试的三种绕法的记录）；recheck-7.md（第七次复核，审这个日志提交的结论） |"'
if s.count(old) == 1:
    s = s.replace(old, '"| reviews/ | recheck-6.md、recheck6-prompt.md、recheck-6-out/scope-mut.txt（第六次复核：结论、任务书、它试的三种绕法的记录）；recheck-7.md（第七次复核，审这个日志提交的结论）；recheck-8.md（第八次复核，另一位审查者，审 1fc01747） |"')
else:
    print("reviews row not in generator (docs-r38n edits it) — skip")
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok mk27readme2")
# ---- docs-r38n.py 的三处
p = "/tmp/r38-run/docs-r38n.py"
t = io.open(p, encoding="utf-8").read()
# 不阻塞 3b：m26 文件表里的补丁文件名写成实际的名字
old = "docs-r38n.py、patch-docs-n5 到 n16.py、msg-log2.txt、msg-log3.txt 等 |"
assert t.count(old) == 1, ("n5..n16", t.count(old))
t = t.replace(old, "docs-r38n.py、patch-docs-n5.py 到 patch-docs-n25.py（逐个改它的补丁）、patch-n14.py 到 patch-n27.py、msg-log2.txt、msg-log3.txt、msg-log4.txt 等 |")
# 不阻塞 1：ACCEPTANCE 那一句「作者做的」只说一遍
old = '"）是作者做的；记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "A1")'
assert t.count(old) == 1, ("A1", t.count(old))
t = t.replace(old, '"）；记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "A1")')
# 不阻塞 2：LOG 那一段段尾多的 **（「（这段记在 H-213 里）。**」→ 那一段开头有 **…**，结尾不该再有）
old = "文档守卫 34 passed。（这段记在 H-213 里）。**"
assert t.count(old) == 1, ("log tail", t.count(old))
t = t.replace(old, "文档守卫 34 passed。（这段记在 H-213 里。）")
io.open(p, "w", encoding="utf-8").write(t)
compile(t, p, "exec")
print("ok docs-r38n")
