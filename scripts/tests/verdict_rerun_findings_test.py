#!/usr/bin/env python3
"""第 35 轮验收子代理复跑时指出的三处判据毛病，各钉一条：

- demo-run.sh 把主路径的 FAIL 行转成自己的 FAIL 时用了管道，循环跑在子 shell 里，计数留不到外面：结论行写 FAIL (2)，日志里其实有 3 行 FAIL。
- soak-20.sh 调 health-check 时把 home 传成了 DSH_HOME（它只认 DSBOT_HOME），健康检查退回去读了真实 home（只读）。
- demo-run.sh 写死从公开仓库 clone：要测某个提交时，测到的不一定是手上这一份。
"""
import subprocess
import tempfile
import textwrap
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


class SoakEnginesCounted(unittest.TestCase):
    def test_the_engines_line_counts_engines_not_launchers(self):
        # K-070：这一行原来数的是 engine-host.mjs（启动器），引擎本身（host.mjs）退没退并没有看
        text = SOAK.read_text(encoding="utf-8")
        self.assertIn('ENGINES="$(engine_pids)"', text)
        self.assertIn('engines=$(echo $ENGINES | wc -w)', text)
        self.assertNotIn("engines=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l)", text)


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
        self.assertIn('git clone（$DEMO_CLONE_URL；各遍共用）', text)
        self.assertNotIn('§', text)
        self.assertNotIn("git clone -q https://github.com/CrepuscularIRIS/Hivebot", text)


if __name__ == "__main__":
    unittest.main()
