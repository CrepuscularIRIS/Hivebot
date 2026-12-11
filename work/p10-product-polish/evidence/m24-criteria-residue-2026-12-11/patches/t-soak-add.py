    def test_the_old_launcher_is_cleared_before_the_engine_is_started_again(self):
        # 第 37 轮复核（存活的变异）：两行对调——先起新引擎、再清旧 launcher——新引擎和没清掉的旧引擎同时在一个 home 上，没有测试变红。
        unit = self.text[self.text.index("async function unit("):self.text.index("async function main(")]
        block = unit[unit.index("if (!stopped) {"):]
        block = block[:block.index("\n    }\n") + len("\n    }\n")]
        kill = block.index("if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }")
        start = block.index("startEngine('没做成那一步之后')")
        self.assertLess(kill, start, "先把旧的 launcher 清掉、等它退出，再起新引擎")
        self.assertLess(block.index("await waitLauncherExit(5000)"), start, "等旧 launcher 退出也要在起新引擎之前")

