import io
p = "/tmp/r38-run/docs-r38n.py"
s = io.open(p, encoding="utf-8").read()
old = "另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来是 63、实数 65（差的那 2 个是 exit4-gui.log 被 .gitignore 挡着没入库的两个 .log 的位置——见下面「没做的」）。"
assert s.count(old) == 1, s.count(old)
new = "另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来比实数少（上面那一行是定稿时现算的：顶层 4 个 .out、out/ 14 个、shots/ 13 张、走查 10 个输出加 3 张、演示 20 个加 8 张，合计 72；审查者数到的 65 是 af556adb 时的数，那时 demo/ 还没收全）。"
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
