import io
p = "/tmp/r38-run/mk27readme2.py"
s = io.open(p, encoding="utf-8").read()
old = 'F["clone"] = one(r"^(第 11、12 步 clone 自：\\S*)", sm)\nF["pub"] = F["clone"].endswith("https://github.com/CrepuscularIRIS/Hivebot")\n'
assert s.count(old) == 1, s.count(old)
new = ('F["clone"] = one(r"^(第 11、12 步 clone 自：\\S*（[^）]*）)", sm)      # 第三次复核之后 accept.sh 在地址后面加了一句括号里的话，整行照收\n'
       'F["pub"] = re.match(r"^第 11、12 步 clone 自：(\\S+?)（", F["clone"]).group(1) == "https://github.com/CrepuscularIRIS/Hivebot"\n')
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
