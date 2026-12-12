#!/usr/bin/env python3
"""第 35 轮验收子代理复跑时指出的三处判据毛病，各钉一条：

- demo-run.sh 把主路径的 FAIL 行转成自己的 FAIL 时用了管道，循环跑在子 shell 里，计数留不到外面：结论行写 FAIL (2)，日志里其实有 3 行 FAIL。
- soak-20.sh 调 health-check 时把 home 传成了 DSH_HOME（它只认 DSBOT_HOME），健康检查退回去读了真实 home（只读）。
- demo-run.sh 写死从公开仓库 clone：要测某个提交时，测到的不一定是手上这一份。
"""
import os
import shutil
import subprocess
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DEMO = ROOT / "scripts/demo/demo-run.sh"
SOAK = ROOT / "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh"


class DemoFailCounter(unittest.TestCase):
    def test_a_loop_fed_by_process_substitution_keeps_its_count(self):
        with tempfile.TemporaryDirectory(prefix="demo-count-test-") as d:
            f = Path(d) / "main-path.txt"
            f.write_text("[19:00:00] x\n[19:00:01]   FAIL a\n  FAIL b\n[19:00:02]   FAIL c\n[19:00:03]   OK d\n", encoding="utf-8")
            script = textwrap.dedent("""
                bad() { N=$((N + 1)); }
                N=0
                while IFS= read -r l; do bad "$l"; done < <(sed -n 's/^.*  FAIL /  FAIL /p' "$1")
                echo "counted=$N"
            """)
            out = subprocess.run(["bash", "-c", script, "t", str(f)], capture_output=True, text=True)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(out.stdout.strip(), "counted=3")

    def test_the_demo_uses_that_form_and_not_a_pipe(self):
        text = DEMO.read_text(encoding="utf-8")
        self.assertIn('done < <(sed -n \'s/^.*  FAIL /  FAIL /p\' "$R/main-path.txt")', text)
        self.assertNotIn('| while IFS= read -r l; do bad ', text)


def cut_between(text, first, stop):
    """从以 first 开头的那一行起，到以 stop 开头的那一行之前。两处都必须只对上一行。"""
    L = text.splitlines()
    a = [i for i, l in enumerate(L) if l.startswith(first)]
    assert len(a) == 1, (first, a)
    b = [i for i in range(a[0], len(L)) if L[i].startswith(stop)]
    assert len(b) == 1, (stop, b)
    return "\n".join(L[a[0]:b[0]])


class SoakEnginesCounted(unittest.TestCase):
    def test_the_engines_line_counts_this_runs_engines_not_the_whole_machine(self):
        # K-070：这一行原来数的是 engine-host.mjs（启动器），引擎本身（host.mjs）退没退并没有看
        # K-078（第 38 轮）：数的又是全机器的引擎，别的 home 的也算进来；现在只数这个试验 home 起的，收之前、收之后各数一次
        text = SOAK.read_text(encoding="utf-8")
        self.assertIn('BEFORE="$(engine_pids "$T/home-fresh")"', text)
        self.assertIn('ENGINES="$(engine_pids "$T/home-fresh")"', text)
        self.assertNotIn('="$(engine_pids)"', text)
        self.assertIn('engines=$(echo $ENGINES | wc -w)', text)
        self.assertIn('收之前数到 $(echo $BEFORE | wc -w) 个', text)
        self.assertNotIn("engines=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l)", text)

    def test_the_cleanup_counts_and_stops_only_the_engines_of_its_own_home(self):
        """「收引擎」那一段原样拿出来跑。假启动器自己一个进程组，命令行像 engine-host.mjs --home <试验 home>，它带的一个「引擎」
        留在它的进程组里；另一个「引擎」是别的 home 的，不在它的进程组里。要数得出收之前 1 个、收之后 0 个，别的 home 的那个不动。"""
        d = os.path.realpath(tempfile.mkdtemp(prefix="soak-reap-test-"))
        home = os.path.join(d, "home-fresh")
        out = os.path.join(d, "out")
        os.makedirs(os.path.join(home, ".ds-bot", "bot"))
        os.makedirs(out)
        for comm in ("MainThread", "node"):      # 拷一份 sleep、改文件名就是改进程名
            shutil.copy("/bin/sleep", os.path.join(d, comm))
        launcher_src = textwrap.dedent('''
            DSH_HOME="$1/.ds-bot" exec -a "/x/node resources/app/src/host.mjs" "$2/MainThread" 300 &
            echo $! > "$3/engine.pid"
            echo $$ > "$3/launcher.pid"
            exec -a "node /x/engine-host.mjs --home $1 " "$2/node" 300
        ''')
        # 套一层马上退出的外壳：假启动器的父进程不能是这个测试自己——被收掉之后没人给它收尸，它在 /proc 里下不去，
        # 「等它退出」的那一段就会白等 40 秒（真的 soak.mjs 跑完就退了，启动器是孤儿，由 init 收尸）。
        wrapper = subprocess.Popen(["bash", "-c", 'setsid bash -c "$1" l "$2" "$3" "$4" >/dev/null 2>&1 &', "w", launcher_src, home, d, out])
        wrapper.wait(timeout=30)
        bystander = subprocess.Popen(["env", "DSH_HOME=" + os.path.join(d, "another-home") + "/.ds-bot", "bash", "-c",
                                      'exec -a "/x/node resources/app/src/host.mjs" "$0" 300', os.path.join(d, "node")], start_new_session=True)
        started = [bystander.pid]

        def comm(pid):
            try:
                with open("/proc/%d/comm" % pid) as f:
                    return f.read().strip()
            except OSError:
                return ""

        def written(name):      # 启动器自己写的进程号（setsid 在有的情形下会先 fork 一次，所以不用 Popen 的那个）
            try:
                with open(os.path.join(out, name)) as f:
                    s = f.read().strip()
                return int(s) if s.isdigit() else None
            except OSError:
                return None

        leader = own = None
        for _ in range(200):     # 等三个替身都被 exec 进 sleep（名字、命令行、环境都就位）
            leader = leader or written("launcher.pid")
            own = own or written("engine.pid")
            if leader and own and leader not in started:
                started += [leader, own]
            if leader and own and comm(own) == "MainThread" and comm(leader) == "node" and comm(bystander.pid) == "node":
                break
            time.sleep(0.05)

        def reap():              # 只清这个测试自己起的进程；自己生的自己收尸
            for p in started:
                try:
                    os.kill(p, 9)
                except OSError:
                    pass
            bystander.wait(timeout=10)

        self.addCleanup(shutil.rmtree, d, True)
        self.addCleanup(reap)
        self.assertTrue(leader and own, "假启动器没有把自己的进程号写出来")
        self.assertEqual((comm(own), comm(leader), comm(bystander.pid)), ("MainThread", "node", "node"))
        script = 'set -u\nT="$1"; OUT="$2"; REPO="$3"\n. "$REPO/scripts/lib/engine-pids.sh"\n' + cut_between(
            SOAK.read_text(encoding="utf-8"), 'echo "== 收引擎 =="', 'echo "== 4/5') + '\nprintf "NOTE=[%s]\\\\n" "$ENG_NOTE"\n'
        r = subprocess.run(["bash", "-c", script, "t", d, out, str(ROOT)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"launcher=\d+ alive=no state\.lock=已清 engines=0（应为 no 已清 0；收之前数到 1 个，应不少于 1）")
        self.assertNotIn("注意", r.stdout)
        self.assertIn("NOTE=[]", r.stdout)                    # 数到了自己起的引擎：结论行后面不带那句话
        self.assertEqual((comm(leader), comm(own)), ("", ""))     # 启动器和它带的引擎都被收掉
        self.assertEqual(comm(bystander.pid), "node")              # 别的 home 的引擎不动

    def test_the_cleanup_says_so_when_it_never_saw_its_own_engine(self):
        """收之前一个都没数到（比如按 home 认引擎的写法坏了）：要出「注意」，不然收后的 engines=0 会被当成「退干净了」。"""
        d = os.path.realpath(tempfile.mkdtemp(prefix="soak-reap-empty-"))
        self.addCleanup(shutil.rmtree, d, True)
        os.makedirs(os.path.join(d, "home-fresh", ".ds-bot", "bot"))
        script = 'set -u\nT="$1"; OUT="$2"; REPO="$3"\n. "$REPO/scripts/lib/engine-pids.sh"\n' + cut_between(
            SOAK.read_text(encoding="utf-8"), 'echo "== 收引擎 =="', 'echo "== 4/5') + '\nprintf "NOTE=[%s]\\\\n" "$ENG_NOTE"\n'
        r = subprocess.run(["bash", "-c", script, "t", d, d, str(ROOT)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"engines=0（应为 no 已清 0；收之前数到 0 个，应不少于 1）")
        self.assertIn("注意：收引擎之前就没数到这一遍的引擎", r.stdout)
        self.assertIn("NOTE=[（注意：收引擎之前没数到这一遍的引擎，engines=0 不能当「退干净了」看）]\n", r.stdout)   # 结论行后面会带上的那句话


    def test_the_result_lines_carry_that_warning(self):
        """只看结论行的人也要看得到：收之前没数到这一遍的引擎时，两行结论的后面都带着那句话（以前只在上面另起一行）"""
        text = SOAK.read_text(encoding="utf-8")
        self.assertIn("ENG_NOTE='（注意：收引擎之前没数到这一遍的引擎，engines=0 不能当「退干净了」看）'", text)
        self.assertIn('echo "SOAK RESULT: PASS$ENG_NOTE"; exit 0', text)
        self.assertIn('echo "SOAK RESULT: FAIL$ENG_NOTE"; exit 1', text)


class SoakHealthCheckHome(unittest.TestCase):
    def test_the_health_check_gets_the_trial_home_and_no_inherited_dsh_home(self):
        text = SOAK.read_text(encoding="utf-8")
        self.assertIn('env -u DSH_HOME DSBOT_TRIAL="$T" DSBOT_HOME="$T/home-fresh" bash "$REPO/scripts/health-check.sh"', text)
        self.assertNotIn('DSH_HOME="$T/home-fresh" bash "$REPO/scripts/health-check.sh"', text)


class DemoCloneSource(unittest.TestCase):
    def test_the_clone_url_can_be_pointed_at_a_checkout(self):
        text = DEMO.read_text(encoding="utf-8")
        self.assertIn('DEMO_CLONE_URL="${DEMO_CLONE_URL:-https://github.com/CrepuscularIRIS/Hivebot}"', text)
        self.assertIn('git clone -q "$2" Hivebot && cd Hivebot', text)   # 目录取固定名字：clone 本地路径时目录名不是 Hivebot（第 35 轮作者自己踩到）
        self.assertIn('CLONE_KIND="$(clone_kind "$DEMO_CLONE_URL")"', text)              # 输出里怎么称呼这个地址：取共用的那一份（scripts/lib/clone-source.sh）
        self.assertIn('mark "D1 取仓库：git clone（$CLONE_KIND；各遍共用）"', text)    # 以前这一行原样写地址（第 38 轮只读审查指出）
        self.assertNotIn('git clone（$DEMO_CLONE_URL', text)
        self.assertNotIn('§', text)
        self.assertNotIn("git clone -q https://github.com/CrepuscularIRIS/Hivebot", text)


if __name__ == "__main__":
    unittest.main()
