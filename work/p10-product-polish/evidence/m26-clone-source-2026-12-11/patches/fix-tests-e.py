from pathlib import Path
R = Path('/tmp/bot-wt/r38/scripts/tests')

def rep(path, pairs):
    p = R / path
    t = p.read_text(encoding='utf-8')
    for old, new in pairs:
        assert t.count(old) == 1, (path, t.count(old), old[:60])
        t = t.replace(old, new)
    p.write_text(t, encoding='utf-8')
    print('ok', path)

# 引擎自己那边的 DSH_HOME 用符号链接的写法：两边都要过 readlink 才对得上
rep('engine_pids_test.py', [
    ('''        os.makedirs(home_b)
        mine = self.start("MainThread", "/x/node " + PATTERN, env="DSH_HOME=" + home_a + "/.ds-bot")''',
     '''        os.makedirs(home_b)
        link = os.path.join(self.tmp, "link")
        os.symlink(home_a, link)
        mine = self.start("MainThread", "/x/node " + PATTERN, env="DSH_HOME=" + link + "/.ds-bot")   # 引擎自己记的 home 是符号链接的写法'''),
    ('''        self.wait_until_listed(mine, theirs, bare, lookalike)
        link = os.path.join(self.tmp, "link")
        os.symlink(home_a, link)
''', '''        self.wait_until_listed(mine, theirs, bare, lookalike)
'''),
])

# 收之前一个都没数到时要出「注意」
rep('verdict_rerun_findings_test.py', [
    ('''        self.assertEqual(comm(bystander.pid), "node")              # 别的 home 的引擎不动
''', '''        self.assertEqual(comm(bystander.pid), "node")              # 别的 home 的引擎不动

    def test_the_cleanup_says_so_when_it_never_saw_its_own_engine(self):
        """收之前一个都没数到（比如按 home 认引擎的写法坏了）：要出「注意」，不然收后的 engines=0 会被当成「退干净了」。"""
        d = os.path.realpath(tempfile.mkdtemp(prefix="soak-reap-empty-"))
        self.addCleanup(shutil.rmtree, d, True)
        os.makedirs(os.path.join(d, "home-fresh", ".ds-bot", "bot"))
        script = 'set -u\\nT="$1"; OUT="$2"; REPO="$3"\\n. "$REPO/scripts/lib/engine-pids.sh"\\n' + cut_between(
            SOAK.read_text(encoding="utf-8"), 'echo "== 收引擎 =="', 'echo "== 4/5')
        r = subprocess.run(["bash", "-c", script, "t", d, d, str(ROOT)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"engines=0（应为 no 已清 0；收之前数到 0 个，应不少于 1）")
        self.assertIn("注意：收引擎之前就没数到这一遍的引擎", r.stdout)
'''),
])
print('done')
