#!/usr/bin/env python3
"""engine_pids（scripts/lib/engine-pids.sh）：认得出两种 node 起的引擎，不把命令行里碰巧带着这几个字的别的进程算进来。

背景（2026-12-10 第 35 轮，K-063）：验收子代理复跑演示脚本时发现，「应用和引擎都退干净了」那一半检查是空的——
三份判据脚本里的 engine_pids 只认进程名是 node 的，而 DS-Bot 0.4.7 自带的 node（v24）在 Linux 上把主线程叫 MainThread。
"""
import os
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LIB = ROOT / "scripts/lib/engine-pids.sh"
# 三份判据脚本：都要从同一个库取 engine_pids，自己不再留一份只认 node 的
USERS = (
    "scripts/demo/demo-run.sh",
    "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh",
    "work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh",
    "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh",
)
PATTERN = "resources/app/src/host.mjs"


def run_bash(script, **kw):
    return subprocess.run(["bash", "-c", script], capture_output=True, text=True, **kw)


class EnginePids(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="engine-pids-test-")
        self.pids = []

    def tearDown(self):
        for p in self.pids:  # 只清这个测试自己起的进程
            try:
                os.kill(p, 9)
            except OSError:
                pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def start(self, comm, argv0):
        """起一个进程名是 comm、命令行第 0 项是 argv0 的替身（拷一份 sleep，改文件名就是改进程名）。"""
        exe = os.path.join(self.tmp, comm)
        if not os.path.exists(exe):
            shutil.copy("/bin/sleep", exe)
        p = subprocess.Popen(["bash", "-c", 'exec -a "$1" "$0" 30', exe, argv0], cwd=self.tmp)
        self.pids.append(p.pid)
        return p.pid

    def test_it_lists_engines_started_by_both_runtimes_and_skips_other_processes(self):
        bundled = self.start("MainThread", "/x/node " + PATTERN)      # DS-Bot 自带的 node（v24）
        system = self.start("node", "/usr/bin/node " + PATTERN)       # 系统 node
        decoy = self.start("MainThread", "/x/something-else --trace")  # 名字像、命令行不像
        decoy2 = self.start("grep", "/usr/bin/node " + PATTERN + " --inspect")  # 命令行像、名字不像：不能多认一个名字
        decoy3 = self.start("MainThread", "/x/resources/app/src/hostXmjs --inspect")  # 命令行像、只差一个字符（点变成了 X）：要按字面匹配那个点
        os.makedirs(os.path.join(self.tmp, "wl"), exist_ok=True)
        script = textwrap.dedent("""
            . "$1"
            for _ in $(seq 1 50); do [ "$(pgrep -f 'exec -a' | wc -l)" -ge 3 ] && break; sleep 0.1; done
            engine_pids
        """)
        out = run_bash(script.replace("$1", str(LIB)), cwd=os.path.join(self.tmp, "wl"))
        self.assertEqual(out.returncode, 0, out.stderr)
        got = out.stdout.split()
        self.assertIn(str(bundled), got)
        self.assertIn(str(system), got)
        self.assertNotIn(str(decoy), got)
        self.assertNotIn(str(decoy2), got)
        self.assertNotIn(str(decoy3), got)
        # 机器上别的引擎（比如同时在跑的 20 单元判据起的那个）也会被列出来——engine_pids 本来就是「这台机器上所有的引擎」。
        # 所以只管自己起的两个在、名字像的那个不在。原来写的是「正好两个」：2026-12-10 第 36 轮全量测试和 20 单元重跑同时进行，这一条红了
        self.assertTrue(all(pid != str(decoy) for pid in got), got)

    def test_the_three_verdict_scripts_take_the_function_from_the_library(self):
        for rel in USERS:
            text = (ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(script=rel):
                self.assertIn('scripts/lib/engine-pids.sh', text)
                self.assertIn("declare -F engine_pids", text)  # 取不到库就退出 2，不悄悄退回宽条件
                self.assertNotRegex(text, r"[=\"']+\s*node\s*[]\"']+")   # 旧的只认 node 的那一份不能再留着（带引号的写法也不行）

    def test_the_library_refuses_to_be_run_directly(self):
        out = subprocess.run(["bash", str(LIB)], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0)   # 被点进去只定义函数，不做事
        self.assertEqual(out.stdout, "")


if __name__ == "__main__":
    unittest.main()
