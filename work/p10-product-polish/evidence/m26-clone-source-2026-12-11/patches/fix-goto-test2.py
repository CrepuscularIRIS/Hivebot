import io
p = "/tmp/bot-wt/r38/scripts/tests/ui_footprint_goto_team_test.py"
s = io.open(p, encoding="utf-8").read()
old = '        self.assertEqual(self.run_it(2), "rc=0 clicks=2 polls=20")'
assert s.count(old) == 1
s = s.replace(old, '        self.assertEqual(self.run_it(2), "rc=0 clicks=2 polls=11")      # 第一轮读满 10 次都是 no；第二轮点完第一次读就是 team')
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
