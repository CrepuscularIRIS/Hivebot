import io
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
old = 'A("%d 张，都在 run/ 下：清单的 shots/ %d 张，干净安装走查的 %d 张，演示的 %d 张。%s" % (F["npng"], cnt("shots"), cnt("clean-install-walk"), cnt("demo"), SHOTS))\n'
assert s.count(old) == 1, s.count(old)
new = ('A("%d 张，都在 run/ 下：清单的 shots/ %d 张，干净安装走查的 %d 张，演示的 %d 张。" % (F["npng"], cnt("shots"), cnt("clean-install-walk"), cnt("demo")))\n'
       'A("")\n'
       'for _l in SHOTS.split(chr(10)):     # 说明是一行一条；第一条要另起一行，不能接在计数句后面\n'
       '    A(_l)\n')
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
