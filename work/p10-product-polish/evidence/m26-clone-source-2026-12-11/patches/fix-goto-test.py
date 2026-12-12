import io
p = "/tmp/bot-wt/r38/scripts/tests/ui_footprint_goto_team_test.py"
s = io.open(p, encoding="utf-8").read()
pairs = [
    ('HERE=/nowhere/ui-probe.mjs; PORT=1; NEED=%d; CLICKS=0; TEAM=0; POLL_AFTER=%d; POLLS=0\n',
     'HERE=/nowhere/ui-probe.mjs; PORT=1; NEED=%d; CLICKS=0; TEAM=0; POLL_AFTER=%d\nCNT=/tmp/ui-footprint-goto-team-polls.$$      # 读标题的次数记在文件里：那一句是在 $(…) 里跑的，变量加了也带不出来\n'),
    ('            *) POLLS=$((POLLS + 1)); if [ "$TEAM" = 1 ] || [ "$POLLS" -ge "$POLL_AFTER" ]; then echo team; else echo no; fi ;;\n',
     '            *) n=$(( $(cat "$CNT" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$CNT"; if [ "$TEAM" = 1 ] || [ "$n" -ge "$POLL_AFTER" ]; then echo team; else echo no; fi ;;\n'),
    ("        code = (FAKE % (need, poll_after)) + goto_team_text() + '\\ngoto_team; echo \"rc=$? clicks=$CLICKS polls=$POLLS\"\\n'\n",
     "        code = (FAKE % (need, poll_after)) + goto_team_text() + '\\ngoto_team; echo \"rc=$? clicks=$CLICKS polls=$(cat \"$CNT\" 2>/dev/null || echo 0)\"; rm -f \"$CNT\"\\n'\n"),
    ('        self.assertEqual(self.run_it(2), "rc=0 clicks=2")', '        self.assertEqual(self.run_it(2), "rc=0 clicks=2 polls=20")'),
    ('        self.assertEqual(self.run_it(99), "rc=1 clicks=3 polls=30")', '        self.assertEqual(self.run_it(99), "rc=1 clicks=3 polls=30")'),
]
for old, new in pairs:
    assert s.count(old) == 1, (s.count(old), old[:50])
    s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
