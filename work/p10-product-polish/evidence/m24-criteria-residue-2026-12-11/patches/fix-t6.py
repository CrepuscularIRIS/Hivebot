#!/usr/bin/env python3
"""第 37 轮第二批测试（先红）：
  K-073 余下的三处——R1 等的是左栏就有的「Agent presets」（卡片没画出来也会过）、R2 等的是标题、开关设置窗靠固定秒数；
  K-074——主路径走查的收尾在自己没起过应用时也等全机器的引擎；
  守卫测试的夹具——界面核对现在有两道库守卫，测 xvfb 那一道时要把 page-wait.sh 原样给它。
用法：python3 fix-t6.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
BT = chr(96)


def patch(rel, pairs):
    p = ROOT / rel
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        old, new = old.replace("¤", BT), new.replace("¤", BT)
        n = t.count(old)
        assert n == 1, (rel, n, old[:90])
        t = t.replace(old, new)
    return p, t


out = []

# ---------------- page_wait_test.py ----------------
out.append(patch("scripts/tests/page_wait_test.py", [
    ("import os\nimport subprocess\nimport tempfile\n", "import os\nimport shutil\nimport subprocess\nimport tempfile\n"),
    # 旧的两条静态断言换成「等的是页面内容」
    ("""        self.assertIn('page_wait_text 15 "Agent presets" $P', text)
        self.assertIn('page_wait_text 15 "Installed plugins" $P', text)
""",
     """        # 等的必须是「内容画出来了才有」的那一段：左栏的「Agent presets」设置窗一开就在，等它等于没等（第一版就错在这里）
        self.assertIn('page_wait_text 15 "New task default" $P', text)
        self.assertIn('page_wait_text 15 "record-keeping plugin" $P', text)
        self.assertNotIn('page_wait_text 15 "Agent presets" $P', text, "左栏的文字设置窗一开就在，等它等于没等")
        self.assertNotIn('page_wait_text 15 "Installed plugins" $P', text, "标题比列表先出来：要等的是我们那一行")
"""),
    ("""        self.assertLess(text.index('page_wait_text 15 "Installed plugins" $P'), text.index('R2="$('), "等的那一行要排在读 R2 之前")
        self.assertLess(text.index('page_wait_text 15 "Agent presets" $P'), text.index('R1="$('), "等的那一行要排在读 R1 之前")
""",
     """        self.assertLess(text.index('page_wait_text 15 "record-keeping plugin" $P'), text.index('R2="$('), "等的那一行要排在读 R2 之前")
        self.assertLess(text.index('page_wait_text 15 "New task default" $P'), text.index('R1="$('), "等的那一行要排在读 R1 之前")

    def test_r1_does_not_pass_before_the_cards_are_drawn(self):
        # R1 判的是「预设页的文字里没有插件的预设」：卡片还没画出来的时候，文字里当然没有——那不算数。
        # 带 「Set as new task default」的卡片至少要有一张。
        text = FOOT.read_text(encoding="utf-8")
        lines = text.split("\\n")
        start = [i for i, l in enumerate(lines) if l.startswith('R1CARDS="$(printf')]
        self.assertEqual(len(start), 1, "R1 读出来之后要把卡片数取出来")
        i = start[0]
        j = next(k for k in range(i, len(lines)) if lines[k] == "esac")
        block = "\\n".join(lines[i:j + 1])
        self.assertIn('"setDefaultCards":', block)
        good = '{"page":true,"hasWorkerPreset":false,"hasRouterPreset":false,"hasSuperagent":false,"setDefaultCards":3}'
        early = '{"page":true,"hasWorkerPreset":false,"hasRouterPreset":false,"hasSuperagent":false,"setDefaultCards":0}'
        ours = '{"page":true,"hasWorkerPreset":true,"hasRouterPreset":false,"hasSuperagent":true,"setDefaultCards":4}'
        for name, r1, want in (("卡片画出来了、没有插件的", good, "R1 OK"), ("卡片还没画出来", early, "R1 FAIL: 预设页的卡片还没有画出来"), ("有插件的预设", ours, "R1 FAIL")):
            cmd = subprocess.run(["bash", "-c", 'FAIL=0; R1="$1"; echo "$2"; echo "FAIL=$FAIL"', "t", r1, block],
                                 capture_output=True, text=True, timeout=30)
            self.assertEqual(cmd.returncode, 0, cmd.stderr)
            got = cmd.stdout.splitlines()
            self.assertTrue(got[0].startswith(want), (name, got, cmd.stderr))
            self.assertEqual(got[1], "FAIL=0" if want == "R1 OK" else "FAIL=1", (name, got))

    def test_opening_and_closing_the_settings_window_waits_instead_of_counting_seconds(self):
        # 原来是：点左下角、sleep 1.5、点 Settings、sleep 3；关的时候 sleep 1。机器慢的时候设置窗还没开就去点下一项了。
        text = FOOT.read_text(encoding="utf-8")
        self.assertNotIn("sleep 1.5; $P click button 'Settings' >/dev/null; sleep 3", text)
        body = text[text.index("open_settings() {"):text.index("goto_team() {")]
        self.assertIn("for i in $(seq 1 30); do $P click button 'Settings' >/dev/null 2>&1 && break; sleep 0.5; done", body, "点 Settings 要点到为止")
        self.assertIn("page_wait_eval 15", body, "设置窗的左栏画出来才算打开")
        self.assertIn("'Team'", body, "等的是左栏的 Team 那一项")
        close = text[text.index("close_settings() {"):text.index("# 打开设置窗的 Team 页")]
        self.assertIn("page_wait_eval 15", close, "关设置窗要等到它真的关了")
        self.assertNotIn("sleep 1; }", close, "关设置窗不再靠固定秒数")

    def test_the_footprint_check_refuses_to_start_without_the_wait_functions(self):
        # 行为：page-wait.sh 在、里面是空的 → 什么都还没起就退出 2，话里点名 page_wait 的函数， stderr 上说
        import xvfb_reap_test as xr
        xr.need_reap_allowed()
        tmp = Path(tempfile.mkdtemp(prefix="page-wait-guard-"))
        try:
            bad = tmp / "badrepo/scripts/lib"
            bad.mkdir(parents=True)
            (bad / "xvfb.sh").write_text((ROOT / "scripts/lib/xvfb.sh").read_text(encoding="utf-8"), encoding="utf-8")
            (bad / "page-wait.sh").write_text("# 文件在，但是空的\\n", encoding="utf-8")
            disp = xr.unique_display()
            env = {"PATH": os.environ["PATH"], "HIVEBOT_REPO": str(tmp / "badrepo"), "ACCEPT_APPIMAGE": __file__,
                   "ACCEPT_SQUASHFS_ROOT": str(ROOT), "ACCEPT_DIR": str(tmp / "acc")}
            r = subprocess.run(["bash", str(FOOT), str(tmp), str(tmp), str(tmp / "shots"), "File & shell"],
                               env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 2, (r.returncode, r.stdout[-300:], r.stderr[-300:]))
            self.assertIn("page-wait", r.stderr, r.stderr[-300:])
            self.assertIn("page_wait_text", r.stderr, r.stderr[-300:])
            self.assertIn("page_wait_eval", r.stderr, r.stderr[-300:])
            self.assertEqual(xr.xvfb_pids(disp), [], "说什么都没起，却起了东西")
            self.assertFalse((tmp / "acc").exists())
        finally:
            xr.kill_xvfb(disp)
            shutil.rmtree(tmp, ignore_errors=True)
"""),
    # 文档串
    ("""  · 界面三处核对（R1、R2）读之前先等，不再等固定秒数。
""",
     """  · 界面三处核对（R1、R2）读之前先等，不再等固定秒数；等的是页面内容（预设卡片、我们那一行插件），不是设置窗一开就在的左栏文字；
  · R1 判「没有插件的预设」之前，带「Set as new task default」的卡片至少要有一张（卡片没画出来时文字里当然没有插件）；
  · 开、关设置窗都是等到为止，不再数秒；
"""),
]))

# ---------------- xvfb_reap_test.py ----------------
out.append(patch("scripts/tests/xvfb_reap_test.py", [
    ("""    (bad / 'xvfb.sh').write_text('# 文件在，但是空的\\n', encoding='utf-8')
    disp = unique_display()
""",
     """    (bad / 'xvfb.sh').write_text('# 文件在，但是空的\\n', encoding='utf-8')
    # 界面核对有两道库守卫（第 37 轮加了 page-wait.sh）：这里被测的只有 xvfb.sh，别的库原样给它，否则先撞上另一道守卫
    if rel == FOOT:
        shutil.copy(REPO / 'scripts/lib/page-wait.sh', bad / 'page-wait.sh')
    disp = unique_display()
"""),
]))

# ---------------- verdict_library_test.py ----------------
out.append(patch("scripts/tests/verdict_library_test.py", [
    ("""def _under_a_harness_whose_command_line_mentions_the_app(script):""",
     '''def test_the_walk_cleanup_does_not_wait_for_an_engine_that_is_not_its_own(tmp_path):
    # 第 37 轮（K-074）：全量测试和 20 单元同时跑。主路径走查不带参数、被拒之后，收尾等的是全机器当前用户的引擎——
    # 20 单元的引擎还在跑，它白等 40 秒、报「没退干净」。这个脚本自己没起过应用时，收尾不等任何引擎，也不动别人的。
    import os, shutil, signal, subprocess, time
    exe = tmp_path / 'node'
    shutil.copy('/bin/sleep', exe)
    decoy = subprocess.Popen(['bash', '-c', 'exec -a "$1" "$0" 30', str(exe), '/usr/bin/node resources/app/src/host.mjs'])
    try:
        lib = REPO / 'scripts/lib/engine-pids.sh'
        for _ in range(50):   # 替身要在 engine_pids 里出现，否则这条测试什么都没测
            seen = subprocess.run(['bash', '-c', '. "$1"; engine_pids', 't', str(lib)], capture_output=True, text=True).stdout.split()
            if str(decoy.pid) in seen:
                break
            time.sleep(0.2)
        assert str(decoy.pid) in seen, '替身没有被 engine_pids 认出来'
        t0 = time.monotonic()
        p = subprocess.run(['bash', str(REPO / MP)], cwd=REPO, capture_output=True, text=True, timeout=60, env=guard_env(None))
        took = time.monotonic() - t0
        out = p.stdout + p.stderr
        assert p.returncode != 0 and 'RESULT: PASS' not in out, out[-300:]
        assert took < 10, (round(took, 1), out[-300:])
        assert '没退干净' not in out, out[-300:]
        assert decoy.poll() is None, '走查的收尾动了一个不是它的引擎'
    finally:
        decoy.kill()
        decoy.wait()


def test_the_walk_cleanup_only_waits_for_what_it_started():
    # 写法：收尾里等进程的那一段，要在这个脚本起过应用（APP_UP = 1）时才走
    text = (REPO / MP).read_text(encoding='utf-8')
    body = text[text.index('cleanup() {'):text.index('. "$REPO/scripts/lib/verdict.sh"')]
    self_wait = body.index('wait_gone ||')
    guard = body.index('if [ "$APP_UP" = 1 ]; then')
    assert 0 <= guard < self_wait, body
    assert body.count('wait_gone ||') == 1, body


def _under_a_harness_whose_command_line_mentions_the_app(script):'''),
]))

for p, t in out:
    assert "¤" not in t, p
print("ok", [str(p.relative_to(ROOT)) for p, _ in out])
if WRITE:
    for p, t in out:
        p.write_text(t, encoding="utf-8")
    print("written")
